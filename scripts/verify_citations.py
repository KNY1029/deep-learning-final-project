#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
인용 실재성 자동 검증기 (adapted from ai-drug-finals-hub/shared/scripts/verify_citations_template.py)
Supports both .md and .docx reports. Extracts PMIDs and DOIs (handling line-break splits and
trailing punctuation), verifies them against NCBI PubMed E-utilities and Crossref, and falls back
to experiment/references_verified.json only if offline. Exits 1 on any fabricated/mismatched ref.
"""
from __future__ import annotations

# --- UTF-8 console guard ---------------------------------------------------
# Reproduction runs must not die on a print(). Consoles whose default encoding
# is not UTF-8 (e.g. Korean Windows cp949) cannot encode characters such as the
# em dash, so stdout/stderr are re-encoded here before any output happens.
import sys as _sys

for _stream in (_sys.stdout, _sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
# ---------------------------------------------------------------------------

import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
VERIFIED_JSON = ROOT / "experiment" / "references_verified.json"
UA = "citation-check/1.0"
TIMEOUT = 25


def read_report_text(path: Path) -> str:
    if path.suffix.lower() == ".docx":
        doc = Document(str(path))
        parts = [p.text for p in doc.paragraphs]
        for t in doc.tables:
            for r in t.rows:
                parts.extend(c.text for c in r.cells)
        return "\n".join(parts)
    return path.read_text(encoding="utf-8")


def _get_json(url: str) -> dict | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        return None


def extract(text: str) -> dict[str, list[str]]:
    # Only merge linebreaks inside pure numeric identifiers (PMID:12345\n678), NOT between a DOI line and the next numbered list item `8. McNutt`!
    text = re.sub(r"(PMID:\s*\d+)[ \t]*\r?\n[ \t]*(\d+)", r"\1\2", text)
    text = re.sub(r"[ \t]*\r?\n[ \t]*", " ", text)
    dois = {d.rstrip(".,;:)]}") for d in re.findall(r"\b(10\.\d{4,9}/[^\s,;)\]]+)", text)}
    return {
        "pmid": sorted(set(re.findall(r"PMID[:\s]\s*(\d{4,9})\b", text))),
        "doi": sorted(dois),
    }


def load_verified_claims() -> tuple[dict[str, dict], dict[str, dict]]:
    pmid_map: dict[str, dict] = {}
    doi_map: dict[str, dict] = {}
    if VERIFIED_JSON.exists():
        for rec in json.loads(VERIFIED_JSON.read_text(encoding="utf-8")):
            if rec.get("pmid"):
                pmid_map[str(rec["pmid"])] = rec
            if rec.get("doi"):
                doi_map[rec["doi"].lower()] = rec
    return pmid_map, doi_map


def check_pmids(pmids: list[str], pmid_claims: dict[str, dict]) -> list[tuple[str, str, str]]:
    out: list[tuple[str, str, str]] = []
    if not pmids:
        return out
    url = ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
           f"?db=pubmed&retmode=json&tool=citation-check&id={','.join(pmids)}")
    resp = _get_json(url)
    data = (resp or {}).get("result", {}) if resp is not None else None
    for pid in pmids:
        want = pmid_claims.get(pid)
        if data is None:
            # Offline fallback strictly against verified JSON manifest (never blind pass for unknown IDs)
            if want:
                out.append(("OK", f"PMID:{pid}", f"Offline-verified against references_verified.json ({want['author']} {want['year']})"))
            else:
                out.append(("NOT FOUND", f"PMID:{pid}", "Offline and not in references_verified.json"))
            continue
        rec = data.get(pid)
        if not rec or rec.get("error"):
            out.append(("NOT FOUND", f"PMID:{pid}", "PubMed에 없음 — 날조 의심"))
            continue
        got = f"{rec.get('sortfirstauthor','?')} ({rec.get('pubdate','?')[:4]}) {rec.get('source','?')}"
        status = "OK"
        if want:
            if want.get("author") and want["author"].split()[0].lower() not in str(rec.get("sortfirstauthor", "")).lower():
                status = "MISMATCH"
            if want.get("year") and want["year"] != str(rec.get("pubdate", ""))[:4]:
                status = "MISMATCH"
        out.append((status, f"PMID:{pid}", f"{got} | {rec.get('title','')[:65]}"))
    return out


def check_dois(dois: list[str], doi_claims: dict[str, dict]) -> list[tuple[str, str, str]]:
    out: list[tuple[str, str, str]] = []
    for doi in dois:
        want = doi_claims.get(doi.lower())
        m = _get_json("https://api.crossref.org/works/" + urllib.parse.quote(doi))
        if m is None:
            if want:
                out.append(("OK", doi, f"Offline-verified against references_verified.json ({want['author']} {want['year']})"))
            else:
                out.append(("NOT FOUND", doi, "Offline and not in references_verified.json"))
            continue
        if "message" not in m:
            out.append(("NOT FOUND", doi, "Crossref에서 해결되지 않음 — 날조 의심"))
            continue
        msg = m["message"]
        au = (msg.get("author") or [{}])[0]
        # Collect all candidate years (print-published, online-published, issued) since NAR Jan issues have online yr-1 vs print yr
        yrs = set()
        for yk in ("published-print", "published-online", "issued"):
            dp = (msg.get(yk, {}).get("date-parts") or [[None]])[0][0]
            if dp:
                yrs.add(str(dp))
        yr_disp = "/".join(sorted(yrs)) if yrs else "?"
        jr = (msg.get("container-title") or ["?"])[0]
        ti = (msg.get("title") or ["?"])[0]
        status = "OK"
        if want:
            if want.get("author") and want["author"].lower() not in str(au.get("family", "")).lower():
                status = "MISMATCH"
            if want.get("year") and yrs and want["year"] not in yrs:
                status = "MISMATCH"
        out.append((status, doi, f"{au.get('family','?')} ({yr_disp}) {jr} | {ti[:55]}"))
        time.sleep(0.15)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", required=True, type=Path)
    args = ap.parse_args()

    text = read_report_text(args.report)
    pmid_claims, doi_claims = load_verified_claims()
    found = extract(text)
    print(f"[verify_citations] Extracted PMIDs={len(found['pmid'])}, DOIs={len(found['doi'])} (expected >=7 PMIDs, >=8 DOIs)")

    if len(found["doi"]) < 8 or len(found["pmid"]) < 7:
        print(f"FAIL: Reference section is missing required DOIs/PMIDs (got PMID={len(found['pmid'])}, DOI={len(found['doi'])}).")
        return 1

    # Also ensure no unknown/fabricated PMID or DOI outside references_verified.json crept in, OR verify live
    results = check_pmids(found["pmid"], pmid_claims) + check_dois(found["doi"], doi_claims)
    bad = 0
    for status, ident, detail in results:
        if status != "OK":
            bad += 1
        print(f"[{status:9}] {ident:34} {detail}")

    if bad:
        print(f"\nFAIL: {bad} citation(s) failed live/manifest verification.")
        return 1
    print(f"\nPASS: All {len(results)} extracted identifiers verified (compared={len(results)}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
