#!/usr/bin/env python3
"""Package a NEW day12 zip and under-25MB parts. Never modify prior ZIPs, including day9-final and earlier."""
from __future__ import annotations

import hashlib
import json
import os
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path("/workspace/x-research")
OUT_STEM = Path("/workspace/x-research-day12-final")
MAX_PART = 25_000_000  # exclusive upper bound
SH = timezone(timedelta(hours=8))

PRIOR = {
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


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def should_exclude(path: Path) -> bool:
    rel = path.relative_to(ROOT).as_posix()
    parts = path.parts
    if "__pycache__" in parts or path.suffix == ".pyc":
        return True
    name = path.name
    if ".bak" in name or name.endswith(".bak"):
        return True
    if path.is_symlink():
        return True
    return False


def iter_files() -> list[Path]:
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for fn in filenames:
            p = Path(dirpath) / fn
            if should_exclude(p):
                continue
            if not p.is_file():
                continue
            out.append(p)
    out.sort(key=lambda p: p.relative_to(ROOT).as_posix())
    return out


def arcname(path: Path) -> str:
    return ("x-research/" + path.relative_to(ROOT).as_posix()).replace("\\", "/")


def write_sums(files: list[Path]) -> Path:
    # hash everything except FILE_SHA256SUMS.json itself
    items = {}
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        if rel == "FILE_SHA256SUMS.json":
            continue
        items[rel] = sha256_file(p)
    dest = ROOT / "FILE_SHA256SUMS.json"
    payload = {
        "written_at_shanghai": datetime.now(SH).isoformat(),
        "pass": "day12-final",
        "file_count": len(items),
        "files": items,
    }
    dest.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return dest


def add_to_zip(zf: zipfile.ZipFile, path: Path) -> None:
    zf.write(path, arcname=arcname(path), compress_type=zipfile.ZIP_DEFLATED)


def build_zip(dest: Path, files: list[Path]) -> dict:
    if dest.exists():
        raise SystemExit(f"refusing to overwrite existing {dest}")
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED, allowZip64=True) as zf:
        for p in files:
            add_to_zip(zf, p)
        bad = zf.testzip()
        if bad:
            raise SystemExit(f"CRC failure in {dest}: {bad}")
    # compare packaged hashes to disk for CRC already done; also name set
    with zipfile.ZipFile(dest) as zf:
        names = set(zf.namelist())
        expected = {arcname(p) for p in files}
        if names != expected:
            missing = expected - names
            extra = names - expected
            raise SystemExit(f"zip membership mismatch missing={list(missing)[:5]} extra={list(extra)[:5]}")
    return {"path": str(dest), "size_bytes": dest.stat().st_size, "sha256": sha256_file(dest), "file_count": len(files)}


def measure_zip(files: list[Path], dest: Path) -> int:
    if dest.exists():
        dest.unlink()
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED, allowZip64=True) as zf:
        for p in files:
            add_to_zip(zf, p)
    return dest.stat().st_size


def split_parts(files: list[Path]) -> list[dict]:
    """Independently extractable parts, each zip strictly under MAX_PART bytes."""
    parts_meta = []
    idx = 1
    i = 0
    n = len(files)
    while i < n:
        dest = Path(f"{OUT_STEM}-part{idx:02d}.zip")
        if dest.exists():
            raise SystemExit(f"refusing to overwrite existing {dest}")
        tmp = dest.with_suffix(dest.suffix + ".tmp")
        lo, hi = i + 1, n
        best = None
        while lo <= hi:
            mid = (lo + hi) // 2
            size = measure_zip(files[i:mid], tmp)
            if size < MAX_PART:
                best = mid
                lo = mid + 1
            else:
                hi = mid - 1
        if best is None:
            raise SystemExit(f"single file will not fit under 25MB even compressed: {files[i]}")
        if tmp.exists():
            tmp.unlink()
        meta = build_zip(tmp, files[i:best])
        tmp.rename(dest)
        meta["path"] = str(dest)
        meta["sha256"] = sha256_file(dest)
        meta["size_bytes"] = dest.stat().st_size
        if meta["size_bytes"] >= MAX_PART:
            dest.unlink()
            raise SystemExit(f"part {dest} is {meta['size_bytes']} >= {MAX_PART}")
        parts_meta.append(meta)
        print("part", idx, dest, "files", best - i, meta["size_bytes"], meta["sha256"])
        i = best
        idx += 1
    return parts_meta


def confirm_prior() -> dict:
    out = {}
    for path, expected in PRIOR.items():
        if not path.is_file():
            raise SystemExit(f"missing prior zip {path}")
        got = sha256_file(path)
        out[str(path)] = {"sha256": got, "expected": expected, "unchanged": got == expected, "size_bytes": path.stat().st_size}
        if got != expected:
            raise SystemExit(f"prior zip hash changed: {path}")
    return out


def main():
    full_path = Path(str(OUT_STEM) + ".zip")
    artifacts_path = Path(str(OUT_STEM) + ".artifacts.json")
    if full_path.exists() or artifacts_path.exists():
        raise SystemExit(f"refusing to overwrite {full_path} or {artifacts_path}")

    prior_before = confirm_prior()
    files = iter_files()
    sums = write_sums(files)
    # include sums file now
    files = iter_files()
    if sums not in files:
        files.append(sums)
        files.sort(key=lambda p: p.relative_to(ROOT).as_posix())

    full_meta = build_zip(full_path, files)
    print("full", full_meta)
    parts = []
    if full_meta["size_bytes"] >= MAX_PART:
        parts = split_parts(files)

    prior_after = confirm_prior()
    artifacts = {
        "written_at_shanghai": datetime.now(SH).isoformat(),
        "pass": "day12-final",
        "unique_total": 70273,
        "counts": {
            "silverfang88": 19967,
            "iiiinvest": 4917,
            "alexandr_wang": 3780,
            "taresky": 33367,
            "thankUcrypto": 8242,
        },
        "day11_calls_ingested": 10,
        "day12_calls_ingested": 8,
        "new_since_day11": 6,
        "new_since_day10": 25,
        "new_since_day9": 40,
        "new_since_day8": 96,
        "new_since_day7": 97,
        "new_since_day6": 240,
        "new_since_day5": 475,
        "new_since_day4": 507,
        "new_since_day3": 16567,
        "full_zip": full_meta,
        "parts": parts,
        "part_limit_bytes": MAX_PART,
        "file_count": len(files),
        "file_sha256sums": "x-research/FILE_SHA256SUMS.json",
        "validation": "x-research/logs/day12_package_validation.json",
        "remaining_jobs": "x-research/logs/remaining_jobs_day12.json",
        "prior_zips_unchanged_before": prior_before,
        "prior_zips_unchanged_after": prior_after,
        "excluded": ["*.bak*", "__pycache__", ".pyc", "symlinks"],
        "collection_stopped": {
            "reason": "day12_increment_finished",
            "daily_remaining": 982,
            "usable_to_reserve": 907,
            "reset_shanghai": "2026-12-09 08:00 Asia/Shanghai",
            "footer": "X reads left for this user: 27 of 30 this minute (resets at 2026-12-08T10:10:00.000Z), 982 of 1000 today (resets at 2026-12-09T00:00:00.000Z).",
        },
    }
    artifacts_path.write_text(json.dumps(artifacts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("artifacts", artifacts_path)

    # remaining_jobs_day9.json is frozen into the zip before this step
    # (packaging_status already set). SHA256 of the zips lives in artifacts.

    # Hash-bearing checkpoint is the external artifacts JSON only.
    print("done")


if __name__ == "__main__":
    main()
