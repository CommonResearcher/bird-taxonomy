"""Build data/species-taxonomy.json from eBird public taxonomy CSV and the
official Ornithological Society of Korea (한국조류학회) Korean Bird Checklist.

Official sources:
  - eBird Taxonomy CSV:
    https://api.ebird.org/v2/ref/taxonomy/ebird?fmt=csv&cat=species&locale=ko
  - 한국조류학회 조류종목록위원회, 《한국조류목록 (개정판; 2025)》 (v2.1):
    Official Korean order and family names only; orders and families not listed
    in the official checklist are left with an empty Korean name ("").

Usage:
  curl -sSL "https://api.ebird.org/v2/ref/taxonomy/ebird?fmt=csv&cat=species&locale=ko" -o /tmp/ebird-ko.csv
  python3 scripts/species-taxonomy.py /tmp/ebird-ko.csv
  python3 scripts/species-taxonomy.py /tmp/ebird-ko.csv --osk /path/to/osk-2025.xlsx
"""
import argparse
import csv
import json
import re
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

OSK_CHECKLIST_URL = (
    "http://www.birdsinjeju.com/bbs/data/freebbs/"
    "%E2%98%85%ED%95%9C%EA%B5%AD%EC%A1%B0%EB%A5%98%EB%AA%A9%EB%A1%9D_"
    "%EA%B0%9C%EC%A0%95%ED%8C%90(2025_%EB%B0%B0%ED%8F%AC%EC%9A%A9).xlsx"
)
OSK_SHEET_NAME = "공식목록"

XLSX_MAIN_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
XLSX_REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def read_xlsx_sheet(xlsx_path: Path, sheet_name: str) -> list[dict[str, str]]:
    with zipfile.ZipFile(xlsx_path) as zf:
        rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
        rid_to_target = {
            rel.attrib["Id"]: "xl/" + rel.attrib["Target"].lstrip("/")
            for rel in rels
        }
        wb = ET.fromstring(zf.read("xl/workbook.xml"))
        target = None
        for sheet in wb.findall(f".//{XLSX_MAIN_NS}sheet"):
            if sheet.attrib.get("name") == sheet_name:
                target = rid_to_target[sheet.attrib[f"{XLSX_REL_NS}id"]]
                break
        if not target:
            raise ValueError(f"Sheet {sheet_name!r} not found in {xlsx_path}")

        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            sst = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in sst.findall(f"{XLSX_MAIN_NS}si"):
                shared_strings.append(
                    "".join(t.text or "" for t in si.iter(f"{XLSX_MAIN_NS}t"))
                )

        sheet_root = ET.fromstring(zf.read(target))
        rows: list[dict[str, str]] = []
        for row in sheet_root.findall(f".//{XLSX_MAIN_NS}sheetData/{XLSX_MAIN_NS}row"):
            vals: dict[str, str] = {}
            for cell in row.findall(f"{XLSX_MAIN_NS}c"):
                col = re.match(r"([A-Z]+)", cell.attrib["r"]).group(1)
                cell_type = cell.attrib.get("t")
                val_node = cell.find(f"{XLSX_MAIN_NS}v")
                if cell_type == "s" and val_node is not None:
                    vals[col] = shared_strings[int(val_node.text)].strip()
                elif cell_type == "inlineStr":
                    vals[col] = "".join(
                        t.text or "" for t in cell.iter(f"{XLSX_MAIN_NS}t")
                    ).strip()
                elif val_node is not None and val_node.text is not None:
                    vals[col] = val_node.text.strip()
            if vals:
                rows.append(vals)
        return rows


def load_osk_korean_names(
    osk_path: Path, ebird_family_by_species: dict[str, str]
) -> tuple[dict[str, str], dict[str, str]]:
    """Extract official Korean order and family names from the OSK checklist XLSX.

    Cross-validates each Family header against the eBird family of its member
    species so header typos in the upstream spreadsheet (such as a Rallidae
    section labeled 'Family Heliornithidae' in v2.1) are resolved to the actual
    family of its listed species rather than misattributed.
    """
    rows = read_xlsx_sheet(osk_path, OSK_SHEET_NAME)
    order_ko: dict[str, str] = {}
    blocks: list[tuple[str, str, set[str]]] = []
    cur_header: str | None = None
    cur_ko: str | None = None
    cur_member_fams: set[str] = set()

    for row in rows[1:]:
        kind = row.get("C", "").strip().lower()
        if kind == "order":
            ord_sci = re.sub(
                r"^ORDER\s+", "", row.get("F", "").strip(), flags=re.I
            ).strip().capitalize()
            ord_ko = row.get("E", "").strip()
            if ord_sci and ord_ko:
                order_ko[ord_sci] = ord_ko
        elif kind == "family":
            if cur_header and cur_ko:
                blocks.append((cur_header, cur_ko, cur_member_fams))
            cur_header = re.sub(
                r"^Family\s+", "", row.get("F", "").strip(), flags=re.I
            ).strip()
            cur_ko = row.get("E", "").strip()
            cur_member_fams = set()
        elif kind == "species" and cur_header:
            sci = row.get("F", "").strip().lower()
            ebird_fam = ebird_family_by_species.get(sci)
            if ebird_fam:
                cur_member_fams.add(ebird_fam)

    if cur_header and cur_ko:
        blocks.append((cur_header, cur_ko, cur_member_fams))

    family_ko: dict[str, str] = {}
    for header_sci, ko_name, member_fams in blocks:
        target_sci = header_sci
        if len(member_fams) == 1:
            actual_sci = next(iter(member_fams))
            if actual_sci != header_sci:
                print(
                    f"Resolved OSK header mismatch: {header_sci} -> {actual_sci} ({ko_name})"
                )
                target_sci = actual_sci
        family_ko[target_sci] = ko_name
    return order_ko, family_ko


def download_osk_checklist() -> Path:
    tmp = tempfile.NamedTemporaryFile(prefix="osk-checklist-", suffix=".xlsx", delete=False)
    tmp.close()
    req = urllib.request.Request(
        OSK_CHECKLIST_URL, headers={"User-Agent": "bird-taxonomy/species-taxonomy.py"}
    )
    with urllib.request.urlopen(req, timeout=60) as resp, open(tmp.name, "wb") as dst:
        dst.write(resp.read())
    return Path(tmp.name)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build data/species-taxonomy.json from eBird CSV and official OSK checklist."
    )
    parser.add_argument("csv_path", type=Path, help="Path to eBird taxonomy CSV")
    parser.add_argument(
        "--osk",
        type=Path,
        default=None,
        help="Optional local path to official OSK Korean Bird Checklist XLSX",
    )
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    species_index = json.loads(
        (root / "data" / "species-index.json").read_text(encoding="utf-8")
    )

    with args.csv_path.open(encoding="utf-8-sig", newline="") as f:
        rows = sorted(csv.DictReader(f), key=lambda r: float(r["TAXON_ORDER"]))

    ebird_family_by_species: dict[str, str] = {}
    for r in rows:
        sci_sp = r["SCIENTIFIC_NAME"].strip().lower()
        sci_fam = r["FAMILY_SCI_NAME"].strip()
        if sci_sp and sci_fam:
            ebird_family_by_species[sci_sp] = sci_fam

    downloaded_osk: Path | None = None
    try:
        if args.osk is not None:
            osk_path = args.osk
        else:
            downloaded_osk = download_osk_checklist()
            osk_path = downloaded_osk
        order_ko, family_ko = load_osk_korean_names(osk_path, ebird_family_by_species)
    finally:
        if downloaded_osk is not None and downloaded_osk.exists():
            downloaded_osk.unlink()

    orders = []
    order_id = {}
    families = []
    family_id = {}
    order = {}
    by_sci = {}

    for idx, r in enumerate(rows):
        code = r["SPECIES_CODE"].strip().lower()
        ord_sci = r["ORDER"].strip()
        sci = r["FAMILY_SCI_NAME"].strip()
        com = r["FAMILY_COM_NAME"].strip()
        if not code or not sci:
            continue
        oid = None
        if ord_sci:
            if ord_sci not in order_id:
                order_id[ord_sci] = len(orders)
                orders.append([order_ko.get(ord_sci, ""), ord_sci])
            oid = order_id[ord_sci]
        if sci not in family_id:
            family_id[sci] = len(families)
            families.append([family_ko.get(sci, ""), com, sci, oid])
        fid = family_id[sci]
        order[code] = [idx, fid]
        by_sci[r["SCIENTIFIC_NAME"].strip().lower()] = [idx, fid]

    # Fallback-match any legacy codes in species-index.json by scientific name.
    extra = 0
    for code, aliases in species_index.items():
        if code not in order and len(aliases) > 1:
            hit = by_sci.get(aliases[1].strip().lower())
            if hit:
                order[code] = hit
                extra += 1

    out = root / "data" / "species-taxonomy.json"
    payload = {"orders": orders, "families": families, "order": order}
    out.write_text(
        json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    official_ord_ko = sum(1 for o in orders if o[0])
    official_fam_ko = sum(1 for f in families if f[0])
    print(
        f"orders={len(orders)} official_ord_ko={official_ord_ko} no_ord_ko={len(orders) - official_ord_ko} "
        f"families={len(families)} official_fam_ko={official_fam_ko} no_fam_ko={len(families) - official_fam_ko} "
        f"species={len(order)} legacy_sci_matched={extra} size={out.stat().st_size}"
    )


if __name__ == "__main__":
    main()
