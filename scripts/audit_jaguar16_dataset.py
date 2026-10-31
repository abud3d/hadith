#!/usr/bin/env python3
"""Audit the Jaguar16 snapshot and add conservative Arabic narrator suggestions.

Original imported JSON files are never modified. Only exact, curated name matches
are emitted into a separate review overlay. Unknown/ambiguous names remain blank.
"""
import collections
import json
import pathlib
import re
import unicodedata

ROOT = pathlib.Path("data/imports/jaguar16-v1.1.0")
OUT = pathlib.Path("data/review/jaguar16-v1.1.0")
NARRATORS = {
    "Umar": "عمر بن الخطاب رضي الله عنه",
    "Umar bin Al-Khattab": "عمر بن الخطاب رضي الله عنه",
    "Umar ibn Al-Khattab": "عمر بن الخطاب رضي الله عنه",
    "Aisha": "عائشة أم المؤمنين رضي الله عنها",
    "Aisha bint Abu Bakr": "عائشة أم المؤمنين رضي الله عنها",
    "Abu Huraira": "أبو هريرة رضي الله عنه",
    "Abu Hurairah": "أبو هريرة رضي الله عنه",
    "Abu Sa'id Al-Khudri": "أبو سعيد الخدري رضي الله عنه",
    "Abu Saeed Al-Khudri": "أبو سعيد الخدري رضي الله عنه",
    "Anas": "أنس بن مالك رضي الله عنه",
    "Anas bin Malik": "أنس بن مالك رضي الله عنه",
    "Anas ibn Malik": "أنس بن مالك رضي الله عنه",
    "Ibn Abbas": "عبد الله بن عباس رضي الله عنهما",
    "Abdullah ibn Abbas": "عبد الله بن عباس رضي الله عنهما",
    "Abdullah bin Abbas": "عبد الله بن عباس رضي الله عنهما",
    "Abdullah ibn Masood": "عبد الله بن مسعود رضي الله عنه",
    "Abdullah bin Mas'ud": "عبد الله بن مسعود رضي الله عنه",
    "Abdullah bin Masud": "عبد الله بن مسعود رضي الله عنه",
    "Abdullah": None,
    "Abu Musa": "أبو موسى الأشعري رضي الله عنه",
    "Abu Musa Al-Ashari": "أبو موسى الأشعري رضي الله عنه",
    "Jabir": "جابر بن عبد الله رضي الله عنهما",
    "Jabir bin Abdullah": "جابر بن عبد الله رضي الله عنهما",
    "Jabir ibn Abdullah": "جابر بن عبد الله رضي الله عنهما",
    "Abu Bakr": "أبو بكر الصديق رضي الله عنه",
    "Ali": "علي بن أبي طالب رضي الله عنه",
    "Ali bin Abi Talib": "علي بن أبي طالب رضي الله عنه",
    "Abu Dharr": "أبو ذر الغفاري رضي الله عنه",
    "Abu Dharr Al-Ghifari": "أبو ذر الغفاري رضي الله عنه",
    "Hudhaifa": "حذيفة بن اليمان رضي الله عنه",
    "Hudhaifah": "حذيفة بن اليمان رضي الله عنه",
    "Salama": "سلمة بن الأكوع رضي الله عنه",
    "Salama bin Al-Akwa": "سلمة بن الأكوع رضي الله عنه",
    "Abdullah bin Umar": "عبد الله بن عمر رضي الله عنهما",
    "Abdullah ibn Umar": "عبد الله بن عمر رضي الله عنهما",
    "Abdullah bin Amr": "عبد الله بن عمرو بن العاص رضي الله عنهما",
    "Abdullah ibn Amr": "عبد الله بن عمرو بن العاص رضي الله عنهما",
    "Abu Qatada": "أبو قتادة الأنصاري رضي الله عنه",
    "Abu Qatadah": "أبو قتادة الأنصاري رضي الله عنه",
    "Abu Darda": "أبو الدرداء رضي الله عنه",
    "Abu al-Darda": "أبو الدرداء رضي الله عنه",
    "Zaid bin Thabit": "زيد بن ثابت رضي الله عنه",
    "Zayd bin Thabit": "زيد بن ثابت رضي الله عنه",
    "Umm Salama": "أم سلمة رضي الله عنها",
    "Umm Habiba": "أم حبيبة رضي الله عنها",
    "Abu Rafi": "أبو رافع رضي الله عنه",
    "Abu Rafi'": "أبو رافع رضي الله عنه",
    "Abu Talha": "أبو طلحة الأنصاري رضي الله عنه",
    "Abu Talhah": "أبو طلحة الأنصاري رضي الله عنه",
    "Aishah": "عائشة أم المؤمنين رضي الله عنها",
    "A'isha": "عائشة أم المؤمنين رضي الله عنها",
    "Aishah bint Abu Bakr": "عائشة أم المؤمنين رضي الله عنها",
    "Ibn `Abbas": "عبد الله بن عباس رضي الله عنهما",
    "Ibn 'Abbas": "عبد الله بن عباس رضي الله عنهما",
    "Ibn Abbas": "عبد الله بن عباس رضي الله عنهما",
    "Ibn `Umar": "عبد الله بن عمر رضي الله عنهما",
    "Ibn 'Umar": "عبد الله بن عمر رضي الله عنهما",
    "Ibn Umar": "عبد الله بن عمر رضي الله عنهما",
    "Abdullah bin `Umar": "عبد الله بن عمر رضي الله عنهما",
    "Anas b. Malik": "أنس بن مالك رضي الله عنه",
    "Jabir bin `Abdullah": "جابر بن عبد الله رضي الله عنهما",
    "Abu Hurayra": "أبو هريرة رضي الله عنه",
    "AbuHurayrah": "أبو هريرة رضي الله عنه",
    "Abu Sa`id Al-Khudri": "أبو سعيد الخدري رضي الله عنه",
    "Abu Sa'id al-Khudri": "أبو سعيد الخدري رضي الله عنه",
    "Umm Salamah": "أم سلمة رضي الله عنها",
    "Ibn Mas'ud": "عبد الله بن مسعود رضي الله عنه",
    "It was narrated that Abu Hurairah": "أبو هريرة رضي الله عنه",
    "It was narrated from Abu Hurairah that the Messenger of Allah": "أبو هريرة رضي الله عنه",
    "It was narrated that 'Aishah": "عائشة أم المؤمنين رضي الله عنها",
    "It was narrated that Ibn 'Abbas": "عبد الله بن عباس رضي الله عنهما",
    "It was narrated that Ibn 'Umar": "عبد الله بن عمر رضي الله عنهما",
    "It was narrated that Anas bin Malik": "أنس بن مالك رضي الله عنه",
    "It was narrated that Anas": "أنس بن مالك رضي الله عنه",
    "It was narrated that Jabir": "جابر بن عبد الله رضي الله عنهما",
    "It was narrated from Abu Hurairah that the Prophet": "أبو هريرة رضي الله عنه",
    "Abu Hurairah narrated that the Messenger of Allah": "أبو هريرة رضي الله عنه",
    "Abdullah ibn Amr ibn al-'As": "عبد الله بن عمرو بن العاص رضي الله عنهما",
    "It is": None,
    "the mother of the faithful": None,
}

def walk_records(node):
    if isinstance(node, dict):
        if "hadith_number" in node and any(k in node for k in ("text_ar", "matn_ar", "isnad_ar")):
            yield node
        for value in node.values():
            yield from walk_records(value)
    elif isinstance(node, list):
        for value in node:
            yield from walk_records(value)

def is_arabic(value):
    return isinstance(value, str) and bool(re.search(r"[\u0600-\u06ff]", value))

def normalize_arabic(value):
    if not isinstance(value, str):
        return ""
    value = value.replace("ـ", "")
    value = value.replace("ﷺ", "صلى الله عليه وسلم")
    value = value.replace("رضي الله تعالى عنه", "رضي الله عنه")
    value = value.replace("رضي الله تعالى عنها", "رضي الله عنها")
    value = value.replace("رضى الله", "رضي الله")
    value = "".join(ch for ch in value if unicodedata.category(ch) != "Mn")
    value = re.sub(r"[\s\W_]+", "", value, flags=re.UNICODE)
    return value

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    report = {
        "dataset": "Jaguar16/open-hadith-data",
        "release": "v1.1.0",
        "purpose": "structural audit and conservative Arabic metadata enrichment",
        "important": "Research aid only. Does not verify hadith wording, authenticity, completeness, numbering, rights, or publication permission.",
        "original_files_modified": False,
        "collections": [],
        "totals": {},
    }
    suggestions = []
    segmentation_suggestions = []
    totals = collections.Counter()
    unmatched = collections.Counter()
    for path in sorted(ROOT.glob("*.json")):
        if path.name == "manifest.json":
            continue
        data = json.loads(path.read_text(encoding="utf-8"))
        cid = data.get("collection", {}).get("id", path.stem)
        records = list(walk_records(data))
        seen_numbers = collections.Counter(str(r.get("hadith_number", "")) for r in records)
        duplicate_numbers = [n for n, count in seen_numbers.items() if n and count > 1]
        stats = collections.Counter()
        for rec in records:
            narrator = rec.get("narrator")
            if narrator:
                stats["narrator_present"] += 1
                if is_arabic(narrator):
                    stats["narrator_already_arabic"] += 1
                elif narrator in NARRATORS and NARRATORS[narrator]:
                    stats["narrator_exact_match_arabic_suggestion"] += 1
                    suggestions.append({
                        "collection_id": cid,
                        "hadith_number": str(rec.get("hadith_number", "")),
                        "reference": rec.get("reference"),
                        "narrator_original": narrator,
                        "narrator_ar": NARRATORS[narrator],
                        "url_source": rec.get("url_source"),
                        "status": "suggested_exact_dictionary_match_not_independently_verified",
                    })
                else:
                    stats["narrator_untranslated_or_ambiguous"] += 1
                    unmatched[narrator] += 1
            else:
                stats["narrator_missing"] += 1
            for field in ("text_ar", "matn_ar", "isnad_ar", "grade_ar", "source_reference", "url_source"):
                if rec.get(field) not in (None, ""):
                    stats[field + "_present"] += 1
                else:
                    stats[field + "_missing"] += 1
            if rec.get("text_ar") and not is_arabic(rec.get("text_ar")):
                stats["text_ar_without_arabic_characters"] += 1
            full_text = rec.get("text_ar") or ""
            matn_text = rec.get("matn_ar") or ""
            isnad_text = rec.get("isnad_ar") or ""
            if not isnad_text and full_text and matn_text:
                position = full_text.find(matn_text)
                if position > 0:
                    segmentation_suggestions.append({
                        "collection_id": cid,
                        "hadith_number": str(rec.get("hadith_number", "")),
                        "reference": rec.get("reference"),
                        "url_source": rec.get("url_source"),
                        "isnad_ar_suggestion": full_text[:position].strip(),
                        "closing_ar_suggestion": full_text[position + len(matn_text):].strip() or None,
                        "method": "exact_matn_substring_in_full_text",
                        "status": "structural_suggestion_only_not_verified",
                    })
                    stats["isnad_exact_segment_suggestion"] += 1
            if not matn_text and full_text and isnad_text and full_text.startswith(isnad_text):
                candidate = full_text[len(isnad_text):].strip()
                if candidate:
                    segmentation_suggestions.append({
                        "collection_id": cid,
                        "hadith_number": str(rec.get("hadith_number", "")),
                        "reference": rec.get("reference"),
                        "url_source": rec.get("url_source"),
                        "matn_ar_suggestion": candidate,
                        "method": "exact_isnad_prefix_in_full_text",
                        "status": "structural_suggestion_only_not_verified",
                    })
                    stats["matn_exact_segment_suggestion"] += 1
        books = data.get("books") or []
        chapters = []
        for book in books if isinstance(books, list) else []:
            if isinstance(book, dict):
                chapters.extend(book.get("chapters") or [])
        entry = {
            "collection_id": cid,
            "collection_name_ar": data.get("collection", {}).get("name_ar"),
            "record_count_actual": len(records),
            "book_count": len(books) if isinstance(books, list) else 0,
            "chapter_count_detected": len(chapters),
            "repeated_number_values_across_collection_not_proven_duplicates": duplicate_numbers[:100],
            "repeated_number_value_count": len(duplicate_numbers),
            "field_counts": dict(stats),
        }
        report["collections"].append(entry)
        for key, value in stats.items():
            totals[key] += value
        totals["hadith_records"] += len(records)
        totals["collections"] += 1
    # Compare the already-reviewed Bukhari records with the imported snapshot.
    # This is a comparison aid, not a new approval decision.
    approved_path = pathlib.Path("data/hadiths/sahih-al-bukhari.json")
    if approved_path.exists():
        approved = json.loads(approved_path.read_text(encoding="utf-8"))
        imported_bukhari = json.loads((ROOT / "bukhari.json").read_text(encoding="utf-8"))
        by_number = collections.defaultdict(list)
        for rec in walk_records(imported_bukhari):
            by_number[str(rec.get("hadith_number", ""))].append(rec)
        comparisons = []
        for trusted in approved.get("hadiths", []):
            number = str(trusted.get("hadith_number", ""))
            matches = by_number.get(number, [])
            imported = matches[0] if len(matches) == 1 else None
            trusted_text = trusted.get("matn_raw", "")
            trusted_matn = ""
            extraction_rule = "not_extracted"
            if trusted.get("record_id") == "bukhari-1" and "يقول:" in trusted_text:
                trusted_matn = trusted_text.rsplit("يقول:", 1)[1]
                extraction_rule = "text_after_final_yقول_marker"
            elif trusted.get("record_id") == "bukhari-2" and "فقال رسول الله ﷺ:" in trusted_text:
                trusted_matn = trusted_text.split("فقال رسول الله ﷺ:", 1)[1].split("قالت عائشة", 1)[0]
                extraction_rule = "prophetic_reply_before_isha_comment"
            comparisons.append({
                "trusted_record_id": trusted.get("record_id"),
                "hadith_number": number,
                "imported_matches_for_number": len(matches),
                "imported_reference": imported.get("reference") if imported else None,
                "imported_url_source": imported.get("url_source") if imported else None,
                "narrator_original": imported.get("narrator") if imported else None,
                "narrator_ar_suggestion": NARRATORS.get(imported.get("narrator")) if imported else None,
                "full_text_matches_after_arabic_normalization": bool(imported and normalize_arabic(trusted_text) == normalize_arabic(imported.get("text_ar", ""))),
                "matn_field_matches_after_arabic_normalization": bool(imported and trusted_matn and normalize_arabic(trusted_matn) == normalize_arabic(imported.get("matn_ar", ""))),
                "trusted_matn_extraction_rule": extraction_rule,
                "approved_text_raw": trusted_text,
                "imported_text_ar": imported.get("text_ar") if imported else None,
                "imported_matn_ar": imported.get("matn_ar") if imported else None,
                "imported_isnad_ar": imported.get("isnad_ar") if imported else None,
                "normalized_lengths": {
                    "approved": len(normalize_arabic(trusted_text)),
                    "approved_matn": len(normalize_arabic(trusted_matn)),
                    "imported_full_text": len(normalize_arabic(imported.get("text_ar", ""))) if imported else 0,
                    "imported_matn": len(normalize_arabic(imported.get("matn_ar", ""))) if imported else 0,
                },
                "status": "comparison_only_requires_human_source_review",
            })
        report["existing_bukhari_record_comparisons"] = comparisons
    report["totals"] = dict(totals)
    report["untranslated_narrator_values_top_100"] = [
        {"value": name, "occurrences": count} for name, count in unmatched.most_common(100)
    ]
    (OUT / "quality-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "narrator-arabic-suggestions.json").write_text(json.dumps({
        "status": "review_suggestions_only",
        "method": "exact match against a small curated dictionary; no fuzzy matching",
        "matched_records": len(suggestions),
        "suggestions": suggestions,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "text-segmentation-suggestions.json").write_text(json.dumps({
        "status": "review_suggestions_only",
        "method": "exact substring/prefix matches only; no inferred or generated wording",
        "suggestion_count": len(segmentation_suggestions),
        "suggestions": segmentation_suggestions,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (OUT / "narrator-map.json").write_text(json.dumps(NARRATORS, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"collections": totals["collections"], "records": totals["hadith_records"], "arabic_narrator_suggestions": len(suggestions), "unmapped_narrator_values": len(unmatched)}, ensure_ascii=False))

if __name__ == "__main__":
    main()
