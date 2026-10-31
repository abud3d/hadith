#!/usr/bin/env python3
"""Import Arabic-only JSON collections from Jaguar16/open-hadith-data v1.1.0.

The upstream archive is treated as an unreviewed research snapshot. English
translations and transliterations are excluded. This script does not approve
hadith authenticity or source rights for final publication.
"""
import argparse, datetime, hashlib, json, pathlib, zipfile

EXPECTED = {
    "bukhari", "muslim", "nasai", "abudawud", "tirmidhi", "ibnmajah",
    "malik", "ahmad", "darimi", "adab", "riyadussalihin", "bulugh",
    "shamail", "mishkat", "nawawi40", "qudsi40", "shahwaliullah40", "hisn"
}
DROP_KEYS = {
    "translation", "transliteration", "context_transliteration",
    "text_en", "matn_en", "isnad_en", "closing_en", "grade_en",
    "name_en", "author_en", "in_book_reference_en", "isnad_en"
}

def strip_english(value):
    if isinstance(value, list):
        return [strip_english(x) for x in value]
    if isinstance(value, dict):
        out = {}
        for key, child in value.items():
            if key in DROP_KEYS or key.endswith("_en"):
                continue
            out[key] = strip_english(child)
        return out
    return value

def walk_hadiths(value):
    if isinstance(value, dict):
        if "hadith_number" in value and any(k in value for k in ("text_ar", "matn_ar", "isnad_ar")):
            yield value
        for child in value.values():
            yield from walk_hadiths(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk_hadiths(child)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    archive = pathlib.Path(args.zip)
    out = pathlib.Path(args.out)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    found = {}
    with zipfile.ZipFile(archive) as zf:
        for info in zf.infolist():
            if not info.filename.lower().endswith(".json"):
                continue
            try:
                raw = json.loads(zf.read(info).decode("utf-8-sig"))
            except Exception:
                continue
            if not isinstance(raw, dict) or not isinstance(raw.get("collection"), dict):
                continue
            coll = raw["collection"]
            cid = coll.get("id")
            if cid in EXPECTED and any(k in raw for k in ("books", "hadiths", "duas")):
                found[cid] = (info.filename, raw)
    missing = EXPECTED - set(found)
    if missing:
        raise SystemExit("Import stopped: missing collection JSON files: " + ", ".join(sorted(missing)))
    out.mkdir(parents=True, exist_ok=True)
    manifest = {
        "dataset": "Jaguar16/open-hadith-data",
        "release": "v1.1.0",
        "upstream_repository": "https://github.com/Jaguar16/open-hadith-data",
        "upstream_release": "https://github.com/Jaguar16/open-hadith-data/releases/tag/v1.1.0",
        "upstream_archive": "collections-json.zip",
        "archive_sha256": digest,
        "imported_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "declared_collections": 18,
        "imported_collections": len(found),
        "source_origin_disclosed_by_upstream": "Automatically extracted from https://sunnah.com",
        "license_declaration": {
            "structured_data": "CC0 1.0 as declared by upstream DATA_LICENSE.md",
            "arabic_classical_text": "Public domain as declared by upstream DATA_LICENSE.md",
            "english_translations": "Excluded from this import; upstream says translations may be copyrighted"
        },
        "review_status": "unreviewed_research_import_not_approved_for_publication",
        "warning": "Upstream disclaims completeness and correctness. Collection counts, hadith numbering, text, isnad/matn separation and grades must be checked against named editions and independent references before approval.",
        "collections": []
    }
    for cid in sorted(found):
        source_path, original = found[cid]
        cleaned = strip_english(original)
        hadith_count = sum(1 for _ in walk_hadiths(cleaned))
        dua_count = len(cleaned.get("duas", [])) if isinstance(cleaned.get("duas"), list) else 0
        cleaned["import_provenance"] = {
            "dataset": manifest["dataset"],
            "release": manifest["release"],
            "upstream_file": source_path,
            "upstream_collection_id": cid,
            "review_status": manifest["review_status"],
            "english_fields_removed": True,
            "source_extraction": manifest["source_origin_disclosed_by_upstream"]
        }
        filename = cid + ".json"
        (out / filename).write_text(json.dumps(cleaned, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        manifest["collections"].append({
            "id": cid,
            "file": filename,
            "name_ar": cleaned.get("collection", {}).get("name_ar"),
            "hadith_records_detected": hadith_count,
            "duas_detected": dua_count,
            "upstream_stats": cleaned.get("stats", {})
        })
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"collections": len(found), "hadith_records_detected": sum(x["hadith_records_detected"] for x in manifest["collections"]), "duas_detected": sum(x["duas_detected"] for x in manifest["collections"]), "sha256": digest}, ensure_ascii=False))

if __name__ == "__main__":
    main()
