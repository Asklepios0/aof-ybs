#!/usr/bin/env python3
"""Ders verisini tek kaynaktan üretir.

Kaynak (elle düzenlenen):  dersler/<Ders_Klasoru>/ders_verisi.json
                           public/data/courses.json  (ikon, renk, kod gibi meta alanlar)
Üretilen (elle düzenlemeyin):
    public/data/<ders_id>.json      -> ders_verisi.json'un birebir kopyası
    public/data/courses.json        -> sayaçlar (ünite/soru/kart) güncellenir
    public/data/bundled_data.js     -> index.html'in fetch'siz/çevrimdışı açılması için paket

Ayrıca temel tutarlılık kontrolleri yapar (geçersiz doğru cevap, eksik alan vb.)
ve hata bulursa sıfır olmayan çıkış koduyla biter.

Kullanım:  python3 scripts/build_data.py           # üret
           python3 scripts/build_data.py --check   # yalnızca dosyalar güncel mi kontrol et
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DERSLER = ROOT / "dersler"
DATA = ROOT / "public" / "data"
OPTION_RE = re.compile(r"^([A-E])\)\s")


def dump(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2)


def validate(course_id: str, data: dict) -> list[str]:
    errors = []
    for f in ("course_name", "course_code", "units", "exams", "flashcards"):
        if f not in data:
            errors.append(f"{course_id}: '{f}' alanı eksik")
    for exam in data.get("exams", []):
        for i, q in enumerate(exam.get("questions", []), 1):
            where = f"{course_id} / {exam.get('title')} / soru {i}"
            for f in ("question", "options", "correct_answer", "explanation", "unit"):
                if q.get(f) in (None, "", []):
                    errors.append(f"{where}: '{f}' boş")
            keys = []
            for opt in q.get("options", []):
                m = OPTION_RE.match(opt.strip())
                if not m:
                    errors.append(f"{where}: şık 'A) metin' biçiminde değil: {opt[:30]!r}")
                else:
                    keys.append(m.group(1))
            if len(set(keys)) != len(keys):
                errors.append(f"{where}: tekrarlanan şık harfi")
            if q.get("correct_answer") not in keys:
                errors.append(f"{where}: doğru cevap '{q.get('correct_answer')}' şıklarda yok")
            # Şıklar uygulamada karıştırıldığı için açıklama belirli bir harfe atıf yapmamalı
            if re.search(r"\b[A-E] şıkkı", q.get("explanation", "")):
                errors.append(f"{where}: açıklama şık harfine atıf yapıyor (şıklar karıştırılıyor)")
    return errors


def build() -> dict[Path, str]:
    """Üretilecek dosya yolu -> içerik eşlemesi döndürür."""
    courses = json.loads((DATA / "courses.json").read_text(encoding="utf-8"))
    folders = {p.name.lower(): p for p in DERSLER.iterdir() if (p / "ders_verisi.json").is_file()}

    errors = []
    outputs: dict[Path, str] = {}
    bundled_data = {}

    for meta in courses:
        cid = meta["id"]
        folder = folders.pop(cid, None)
        if folder is None:
            errors.append(f"{cid}: dersler/ altında klasörü bulunamadı")
            continue
        raw = (folder / "ders_verisi.json").read_text(encoding="utf-8")
        data = json.loads(raw)
        errors += validate(cid, data)

        meta["unit_count"] = len(data.get("units", []))
        meta["question_count"] = sum(len(e.get("questions", [])) for e in data.get("exams", []))
        meta["flashcard_count"] = len(data.get("flashcards", []))

        outputs[DATA / meta["file"]] = raw
        bundled_data[cid] = data

    for name in folders:
        errors.append(f"dersler/{folders[name].name}: courses.json'da kaydı yok")

    if errors:
        print("Veri hataları:\n  - " + "\n  - ".join(errors), file=sys.stderr)
        sys.exit(1)

    outputs[DATA / "courses.json"] = dump(courses)
    outputs[DATA / "bundled_data.js"] = (
        "window.BUNDLED_COURSES = " + json.dumps(courses, ensure_ascii=False) + ";\n"
        "window.BUNDLED_DATA = " + json.dumps(bundled_data, ensure_ascii=False) + ";\n"
    )
    return outputs


def main():
    check_only = "--check" in sys.argv
    outputs = build()
    stale = [p for p, content in outputs.items()
             if not p.exists() or p.read_text(encoding="utf-8") != content]

    if check_only:
        if stale:
            print("Güncel olmayan dosyalar (python3 scripts/build_data.py çalıştırın):")
            for p in stale:
                print("  -", p.relative_to(ROOT))
            sys.exit(1)
        print("Tüm üretilen veri dosyaları güncel.")
        return

    for p in stale:
        p.write_text(outputs[p], encoding="utf-8")
        print("güncellendi:", p.relative_to(ROOT))
    if not stale:
        print("Değişiklik yok; tüm dosyalar zaten güncel.")


if __name__ == "__main__":
    main()
