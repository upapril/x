#!/usr/bin/env python3
"""Day12 ID/attribution/dedup and day-1/2/3/4/5/6/7/8/9/10/11 packaged-ID retention audit.

Does not modify prior ZIPs or earlier validation files.
Writes logs/day12_package_validation.json.
"""
from __future__ import annotations

import hashlib
import json
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path("/workspace/x-research")
HANDLES = [
    "alexandr_wang",
    "iiiinvest",
    "silverfang88",
    "taresky",
    "thankUcrypto",
]
AUTHOR_IDS = {
    "alexandr_wang": "615818451",
    "iiiinvest": "1589763597705437184",
    "silverfang88": "1435990322702520320",
    "taresky": "368245720",
    "thankUcrypto": "705564530936418304",
}
EXPECTED = {
    "silverfang88": 19967,
    "iiiinvest": 4917,
    "alexandr_wang": 3780,
    "taresky": 33367,
    "thankUcrypto": 8242,
}
EXPECTED_TOTAL = 70273
DAY3_COUNTS = {
    "silverfang88": 19848,
    "iiiinvest": 4850,
    "alexandr_wang": 3625,
    "taresky": 17532,
    "thankUcrypto": 7851,
}
SH = timezone(timedelta(hours=8))

PRIOR_ZIPS = {
    Path("/workspace/x-research-firstpass.zip"): "455936b9cb14f9e9f5f899510342c03dea127ad3b868e60da825cf9f868ec976",
    Path("/workspace/x-research-expanded.zip"): "d601957063b3610067d2dafd6cab0a6effb63e771bd642df57233b5e44fee6c7",
    Path("/workspace/x-research-latest.zip"): "1ab3fc4aaee8667c42d833543a85f86f54ff9dabe165f6305d56769aed4d8e58",
    Path("/workspace/x-research-day1-final.zip"): "537597c2d1c295f18773fb2099d751338f78a354be982b65a26aaf7367efea37",
    Path("/workspace/x-research-day2-final.zip"): "7b4523860662a9744cc4d52df7642fee4728d6af0fa059a4a108a8fa71302e0b",
    Path("/workspace/x-research-day2-final-part01.zip"): "7c9c77173aa0acaddf16c715f5048c2e55b8f52685ceeb39b63a87f63febd1e3",
    Path("/workspace/x-research-day2-final-part02.zip"): "61c135dd16dae48692414d5435f9fe59568c3d96d327e5a9c5531de2599410b2",
    Path("/workspace/x-research-day3-final.zip"): "e37536576af4c59f0340c90c3e8eab97e76fa612aa7b023e51af230f0c9c98a7",
    Path("/workspace/x-research-day3-final-part01.zip"): "8a4cb4752c827dde6343abfb066a2488a4061369702a47393c44edd47dc2d571",
    Path("/workspace/x-research-day3-final-part02.zip"): "f21e6dc6b1db4fc33d7f2a2bd9a4dc99a74a121d1a5743d63874eaedec082d12",
    Path("/workspace/x-research-day4-final.zip"): "0052f3e0995f08b461237dac4f6f4659e1c06653ece07805ca9d5b4dbc544d34",
    Path("/workspace/x-research-day4-final-part01.zip"): "b64f9424c7dfacb33e4e1dec2e73c1c4274292bd9bd27903812baf1b35acca0c",
    Path("/workspace/x-research-day4-final-part02.zip"): "350ec6a432033d59a6974226dc1b150db66a2a93bee976b97f00bffa416b3a02",
    Path("/workspace/x-research-day4-final-part03.zip"): "9e027cf12acac11ed901b95fac4b387ad492abb7ba9182436138cd0416c33c26",
    Path("/workspace/x-research-day5-final.zip"): "e2fe2e3b10b537fb3dd40c792709120e6ad6c24827affb20f628482492068b79",
    Path("/workspace/x-research-day5-final-part01.zip"): "9e502330ce137713ecbb7f7f2f7df7b73e374812dc07ed56a109758edd5c50f6",
    Path("/workspace/x-research-day5-final-part02.zip"): "47e01168331127835e15439fef8b3234a268b3f5eb5d29cd64adfe6619825c62",
    Path("/workspace/x-research-day5-final-part03.zip"): "5208b6d71c368d05ffabe4fe2f41c23a2e0c6de8946ab85bfe96b2267384bee7",
    Path("/workspace/x-research-day6-final.zip"): "9ec52025ef2f539543bf14a21925d88ba33db3b0bf2d02f4392755c4ffe9645a",
    Path("/workspace/x-research-day6-final-part01.zip"): "3188c2aa27aa041b212c4b8632a045f28992faf3777efffa8f2e3bb0834d0330",
    Path("/workspace/x-research-day6-final-part02.zip"): "2a20ce9a21cee8a23844ba4c4605bb395126b361d16c8472d6199467465d62bc",
    Path("/workspace/x-research-day6-final-part03.zip"): "72ffe4df4b8d252254f474a473bfe7d4f3b6f620b9abfb448a13c97ea23847b5",
    Path("/workspace/x-research-day7-final.zip"): "f15aed6c3abe2f3f28e0c485f1063b2c21a2517f2778702ca412e2cc771b02e7",
    Path("/workspace/x-research-day7-final-part01.zip"): "9e07d988ac29c9e5abbc3daa47418b7ca80066b81178919503bd8d50c7f80fb7",
    Path("/workspace/x-research-day7-final-part02.zip"): "0d9cc1379d46a792ec56e022216b76b17799c6c29d3b152c20302e54f2a411ed",
    Path("/workspace/x-research-day7-final-part03.zip"): "554669a32ad2889b4a4fe5908d52826ffadc2b428190cfd86125610fa98cf878",
    Path("/workspace/x-research-day8-final.zip"): "4436fbb8ff6ef0ce84c2fcee518c445cacf5b1201f0498acaf02db30deeb6c80",
    Path("/workspace/x-research-day8-final-part01.zip"): "7300ec3076557189f09cbfa3e83f254995d815c213e32e7dbcc8db35b6cfefea",
    Path("/workspace/x-research-day8-final-part02.zip"): "c97944db857071e14d1efc2487b9d254e4a6912adb596b9b3116e04809c6d3ae",
    Path("/workspace/x-research-day8-final-part03.zip"): "a59d59e427b981a8643e9ecc9b2c375ddcaa6a818458b7307b78efd2d10c9a9a",
    Path("/workspace/x-research-day9-final.zip"): "3bd930f10272534d139d2894b8c3a2432260fae70ad507b4def73432c81a6c08",
    Path("/workspace/x-research-day9-final-part01.zip"): "0380e60fdf992357cae1eab1fc23cee55d83173049d3e5c243f06805e726211c",
    Path("/workspace/x-research-day9-final-part02.zip"): "e1c3e4691fdeb24d636d9c55d55d137e03e2c98d3acf3bd3f98cd0ac79082b0f",
    Path("/workspace/x-research-day9-final-part03.zip"): "043b691086088f401ab66ca68b2561f22823da71be2b53c2757507930f0b4f78",
    Path("/workspace/x-research-day10-final.zip"): "a11d83e4ec1400d20978c928451da2344abd1e86095bec83cd4fdeb4ed39e997",
    Path("/workspace/x-research-day10-final-part01.zip"): "9ca9d65065873fe80df1b40a2fcb4f0800ad8c669b891a37da09c29a52769ae5",
    Path("/workspace/x-research-day10-final-part02.zip"): "fb0713d85ad90e1ba946d85e2d96ae441abd0503d9ee0cf529f16ca31ff4c599",
    Path("/workspace/x-research-day10-final-part03.zip"): "920a2e335a73f414f0dbb2e93ab11a5bb60dde31470e052c8d064acb879a6177",
    Path("/workspace/x-research-day11-final.zip"): "1e0b2c5de9bca37768abc78a3fc3dac3766a26f27307f3523c7d6c5ccbbab6e4",
    Path("/workspace/x-research-day11-final-part01.zip"): "62806c29e5598cd693a87cc88b2777bc869ac7732d17e08a664053242dae4ccf",
    Path("/workspace/x-research-day11-final-part02.zip"): "fe37d7ce90e0e53143895bc4d1cb85eff8bf8f191998d8dadcd0cfb0b4db3aa1",
    Path("/workspace/x-research-day11-final-part03.zip"): "a5d129123e603c063ffd3e2f6c4ea4d011057ebca8fe046d2ddb3d4a5a7ca935",
}

PACKAGED_ID_ZIPS = {
    "day1": Path("/workspace/x-research-day1-final.zip"),
    "day2": Path("/workspace/x-research-day2-final.zip"),
    "day3": Path("/workspace/x-research-day3-final.zip"),
    "day4": Path("/workspace/x-research-day4-final.zip"),
    "day5": Path("/workspace/x-research-day5-final.zip"),
    "day6": Path("/workspace/x-research-day6-final.zip"),
    "day7": Path("/workspace/x-research-day7-final.zip"),
    "day8": Path("/workspace/x-research-day8-final.zip"),
    "day9": Path("/workspace/x-research-day9-final.zip"),
    "day10": Path("/workspace/x-research-day10-final.zip"),
    "day11": Path("/workspace/x-research-day11-final.zip"),
}

U2028_ID = "2110119596435054716"  # known inherited SF control char


def now_shanghai() -> str:
    return datetime.now(SH).isoformat()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    raw = path.read_bytes()
    parts = raw.split(b"\n")
    if parts and parts[-1] == b"":
        parts = parts[:-1]
    return [json.loads(x) for x in parts]


def ids_from_zip(zpath: Path) -> dict[str, set[str]]:
    out: dict[str, set[str]] = {}
    with zipfile.ZipFile(zpath) as z:
        for handle in HANDLES:
            name = f"x-research/{handle}/normalized/posts.jsonl"
            raw = z.read(name)
            parts = raw.split(b"\n")
            if parts and parts[-1] == b"":
                parts = parts[:-1]
            ids = set()
            for line in parts:
                p = json.loads(line)
                ids.add(str(p["id"]))
            out[handle] = ids
    return out


def main() -> None:
    errors = []
    warnings = []
    accounts = {}
    all_ids_global: dict[str, list[str]] = defaultdict(list)
    current: dict[str, dict[str, dict]] = {}

    for handle in HANDLES:
        path = ROOT / handle / "normalized" / "posts.jsonl"
        rows = load_jsonl(path)
        aid = AUTHOR_IDS[handle]
        ids = [str(p.get("id")) for p in rows]
        by_id = {}
        dups = []
        nonstring = 0
        author_mismatch = []
        for p in rows:
            pid = p.get("id")
            if not isinstance(pid, str):
                nonstring += 1
                pid = str(pid)
            if pid in by_id:
                dups.append(pid)
            else:
                by_id[pid] = p
            all_ids_global[pid].append(handle)
            author = str(p.get("author_id") or "")
            uname = str(p.get("author_username") or "")
            if author != aid or uname.lower() != handle.lower():
                author_mismatch.append(pid)
        if len(rows) != EXPECTED[handle]:
            errors.append(f"count mismatch {handle}: {len(rows)} != {EXPECTED[handle]}")
        if dups:
            errors.append(f"duplicate ids in {handle}: {len(dups)}")
        if nonstring:
            errors.append(f"nonstring ids in {handle}: {nonstring}")
        if author_mismatch:
            errors.append(f"author mismatches in {handle}: {len(author_mismatch)}")
        current[handle] = by_id
        accounts[handle] = {
            "count": len(rows),
            "unique_ids": len(by_id),
            "expected": EXPECTED[handle],
            "day3_packaged": DAY3_COUNTS[handle],
            "new_vs_day3": len(rows) - DAY3_COUNTS[handle],
            "duplicate_ids": len(dups),
            "nonstring_ids": nonstring,
            "author_mismatches": len(author_mismatch),
            "author_mismatch_sample": author_mismatch[:10],
        }

    total = sum(a["count"] for a in accounts.values())
    if total != EXPECTED_TOTAL:
        errors.append(f"unique total {total} != {EXPECTED_TOTAL}")
    cross = {i: hs for i, hs in all_ids_global.items() if len(set(hs)) > 1}
    if cross:
        errors.append(f"cross-account duplicate ids: {len(cross)}")

    # Retention of packaged IDs
    retention = {}
    for label, zpath in PACKAGED_ID_ZIPS.items():
        packaged = ids_from_zip(zpath)
        rec = {}
        for handle in HANDLES:
            missing = sorted(packaged[handle] - set(current[handle].keys()))
            rec[handle] = {
                "packaged_count": len(packaged[handle]),
                "missing_count": len(missing),
                "missing_sample": missing[:20],
            }
            if missing:
                errors.append(f"{label} packaged ids missing from current {handle}: {len(missing)}")
        retention[label] = rec

    # Prior zip hashes
    prior = {}
    for path, expected in PRIOR_ZIPS.items():
        if not path.is_file():
            errors.append(f"missing prior zip {path}")
            continue
        got = sha256_file(path)
        prior[str(path)] = {
            "sha256": got,
            "expected": expected,
            "unchanged": got == expected,
            "size_bytes": path.stat().st_size,
        }
        if got != expected:
            errors.append(f"prior zip hash changed: {path}")

    report = {
        "written_at_shanghai": now_shanghai(),
        "pass_name": "day12-id-attribution-retention-audit",
        "unique_total": total,
        "expected_total": EXPECTED_TOTAL,
        "accounts": accounts,
        "global_cross_account_duplicate_count": len(cross),
        "retention_of_packaged_ids": retention,
        "prior_zip_hashes": prior,
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
    }
    dest = ROOT / "logs" / "day12_package_validation.json"
    dest.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "ok": report["ok"],
        "total": total,
        "errors": errors,
        "retention": {
            lab: {h: rec[h]["missing_count"] for h in HANDLES}
            for lab, rec in retention.items()
        },
        "prior_all_unchanged": all(v.get("unchanged") for v in prior.values()),
    }, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
