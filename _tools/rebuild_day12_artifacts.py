#!/usr/bin/env python3
"""Rebuild day12 archives, lite JSONL, coverage manifests, and collection_summary.

Uses literal '\\n' JSONL splits (not str.splitlines). Does not write day2
remaining-job or day2 validation files. Does not modify prior ZIP paths.
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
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
SH = timezone(timedelta(hours=8))
PROFILE_COUNTS = {
    "alexandr_wang": 3762,
    "iiiinvest": 4858,
    "silverfang88": 19982,
    "taresky": 34003,
    "thankUcrypto": 8097,
}


def now_shanghai() -> str:
    return datetime.now(SH).isoformat()


def load_jsonl(path: Path) -> list[dict]:
    raw = path.read_bytes()
    parts = raw.split(b"\n")
    if parts and parts[-1] == b"":
        parts = parts[:-1]
    return [json.loads(x) for x in parts]


def post_text(p: dict) -> str:
    return p.get("full_text") or p.get("text") or ""


def _fence(text: str) -> str:
    if text is None:
        text = ""
    longest = 0
    run = 0
    for ch in text:
        if ch == "`":
            run += 1
            if run > longest:
                longest = run
        else:
            run = 0
    n = max(3, longest + 1)
    ticks = "`" * n
    return f"{ticks}\n{text}\n{ticks}"


def write_year_archive(handle: str, year: str, posts: list[dict]) -> Path:
    dest = ROOT / handle / "archives" / f"{year}.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# @{handle} — {year} (UTC year)",
        "",
        f"{len(posts)} captured posts in this UTC year. Text is the stored `full_text` or `text`. This file is a reading copy, not an audited performance record.",
        "",
    ]
    for p in posts:
        pid = p.get("id")
        when = p.get("created_at_shanghai") or p.get("created_at_utc")
        url = p.get("canonical_url") or f"https://x.com/{handle}/status/{pid}"
        text = post_text(p)
        lines.append(f"## {pid}")
        lines.append("")
        lines.append(f"- time: {when}")
        lines.append(f"- url: {url}")
        lines.append(f"- type: {p.get('post_type')}")
        lines.append(f"- lang: {p.get('lang')}")
        lines.append("")
        lines.append(_fence(text))
        lines.append("")
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return dest


def write_chrono_index(handle: str, posts: list[dict]) -> Path:
    dest = ROOT / handle / "chronological_archive.md"
    lines = [
        f"# @{handle} chronological index",
        "",
        f"{len(posts)} captured posts, newest first by `created_at_utc`. Full text lives in `archives/<year>.md`.",
        "",
    ]
    for p in posts:
        pid = p.get("id")
        when = p.get("created_at_shanghai") or p.get("created_at_utc")
        url = p.get("canonical_url") or f"https://x.com/{handle}/status/{pid}"
        snippet = post_text(p).replace("\n", " ")[:160]
        lines.append(
            f"- `{pid}` | {when} | {p.get('post_type')} | {url} | {snippet}"
        )
    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return dest


def write_lite(handle: str, posts: list[dict]) -> Path:
    dest = ROOT / handle / "normalized" / "posts_lite.jsonl"
    keys = [
        "id",
        "created_at_utc",
        "created_at_shanghai",
        "post_type",
        "lang",
        "canonical_url",
        "conversation_id",
        "public_metrics",
        "text",
    ]
    lines = []
    for p in posts:
        row = {k: p.get(k) for k in keys}
        row["text"] = post_text(p)
        lines.append(json.dumps(row, ensure_ascii=True, separators=(",", ":")))
    dest.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return dest


def rebuild() -> dict:
    jobs = json.loads((ROOT / "logs" / "remaining_jobs_day12.json").read_text(encoding="utf-8"))
    packaged_at = now_shanghai()
    footer = jobs.get("authoritative_last_collection_footer")
    accounts_out = {}
    types_all = Counter()
    all_posts = {}
    year_tables = {}

    for handle in HANDLES:
        posts = load_jsonl(ROOT / handle / "normalized" / "posts.jsonl")
        posts.sort(key=lambda p: (p.get("created_at_utc") or "", p.get("id") or ""), reverse=True)
        all_posts[handle] = posts
        years = defaultdict(list)
        types = Counter()
        for p in posts:
            y = (p.get("created_at_utc") or "")[:4] or "unknown"
            years[y].append(p)
            types[p.get("post_type") or "unknown"] += 1
        types_all.update(types)
        year_tables[handle] = {y: len(years[y]) for y in sorted(years)}

        # drop stale year files then rewrite
        arch = ROOT / handle / "archives"
        arch.mkdir(parents=True, exist_ok=True)
        for old in arch.glob("*.md"):
            old.unlink()
        for y in sorted(years):
            write_year_archive(handle, y, years[y])
        write_chrono_index(handle, posts)
        write_lite(handle, posts)

        h_jobs = [j for j in jobs.get("all_jobs_snapshot", []) if j.get("handle") == handle]
        status_counts = Counter(j.get("status") for j in h_jobs)
        open_or_blocked = [
            j
            for j in (
                jobs.get("open_windows", [])
                + jobs.get("pending_windows", [])
                + jobs.get("do_not_start_overlapping_pending", [])
                + jobs.get("pagination_stalled_or_unproven", [])
                + jobs.get("deferred_overlapping_timeline_cursors", [])
                + jobs.get("next_priority_open_jobs", [])
            )
            if j.get("handle") == handle
        ]
        # unique by handle+label
        seen = set()
        uniq_ob = []
        for j in open_or_blocked:
            key = (j.get("handle"), j.get("label"), j.get("status"), j.get("next_token"))
            if key in seen:
                continue
            seen.add(key)
            uniq_ob.append(j)
        open_or_blocked = uniq_ob
        pending_labels = [
            j.get("label")
            for j in jobs.get("pending_windows", [])
            if j.get("handle") == handle
        ]
        cal = jobs.get("calendar_windows_with_no_job_yet", {}).get(handle) or []
        earliest = posts[-1] if posts else {}
        latest = posts[0] if posts else {}

        notes = [
            "Explicitly partial. Day12 finished five-handle forward increment day12-inc-2026-12-08T0415-to-2026-12-08T1008 on 2026-12-08 evening Asia/Shanghai (not a 75-read reserve stop; last footer daily 982 / usable 907).",
            "Profile lookup lifetime counts are not missing-count proofs. Profiles were not refreshed on day3 or day4.",
            "Archives and this manifest were rebuilt from canonical normalized/posts.jsonl at day12 packaging. Day-3 through day-11 findings in analysis.md are retained; day-12 addenda cover only newly collected material.",
        ]
        if handle == "alexandr_wang":
            notes.append(
                "2026-09 was exhausted on day4 (p30 +662, of which 126 were new). Incremental day4-inc-2026-11-25T0035to2359 was exhausted with 0 new Wang posts. 2012-2014 remains not_proven_exhausted. 17 pre-creation placeholders are excluded, not missing posts. No Meta or Scale leadership page was fetched on day4."
            )
        elif handle == "silverfang88":
            notes.append(
                "Never reuse stalled parents 2023-09 or 2026-07. Never open the blocked pending 2026-11 window. Incremental day4-inc-2026-11-25T0035to2359 was exhausted (+9 posts). Other previously walked monthly jobs remain exhausted."
            )
        elif handle == "iiiinvest":
            notes.append(
                "Never reuse stalled 2026-08 parent tokens. Incremental day4-inc-2026-11-25T0035to2359 was exhausted (+3 posts). Previously walked monthly jobs remain exhausted."
            )
        elif handle == "taresky":
            notes.append(
                "All walked 2011-09 through 2015 windows and 2016-01 through 2022-11 (plus already-exhausted 2022-12, 2021-01, 2016-12) remain exhausted. Day6–day12 increments are exhausted (day12 p2 +1). No remaining unattempted calendar windows. The earliest stored post is 2012-01-31. The timeline-recent cursor is exhausted (128 pages, API recent-window terminal at ~2025-12-20)."
            )
        elif handle == "thankUcrypto":
            notes.append(
                "thankUcrypto has 0 remaining unattempted calendar windows. Walked 2016-03 through 2022-11 (and already-exhausted 2018-12, 2022-12, 2016-12, 2016-11) are closed. Do not invent 2016-02, 2016-01, 2015 months, or 2019-01. The timeline-recent cursor is exhausted (31 pages, true terminal empty page / no next_token; +0 new uniques beyond day1 page1). Incremental day4-inc-2026-11-25T0035to2359 was exhausted (+31 posts)."
            )

        manifest = {
            "handle": handle,
            "user_id": AUTHOR_IDS[handle],
            "packaged_at_shanghai": packaged_at,
            "claim_all_tweets": False,
            "unique_posts_stored": len(posts),
            "profile_post_count_at_first_lookup": PROFILE_COUNTS[handle],
            "profile_not_refetched_day2": True,
            "profile_not_refetched_day3": True,
            "profile_not_refetched_day4": True,
            "profile_not_refetched_day5": True,
            "profile_not_refetched_day6": True,
            "profile_not_refetched_day7": True,
            "profile_not_refetched_day8": True,
            "profile_not_refetched_day11": True,
            "profile_not_refetched_day12": True,
            "post_count_is_not_a_missing_count_proof": True,
            "span_utc": [earliest.get("created_at_utc"), latest.get("created_at_utc")],
            "span_shanghai": [
                earliest.get("created_at_shanghai"),
                latest.get("created_at_shanghai"),
            ],
            "years_utc": year_tables[handle],
            "types": dict(types),
            "earliest": {
                "id": earliest.get("id"),
                "created_at_utc": earliest.get("created_at_utc"),
                "created_at_shanghai": earliest.get("created_at_shanghai"),
            },
            "latest": {
                "id": latest.get("id"),
                "created_at_utc": latest.get("created_at_utc"),
                "created_at_shanghai": latest.get("created_at_shanghai"),
            },
            "expand_job_status_counts": dict(status_counts),
            "windows": h_jobs,
            "open_or_blocked_windows": open_or_blocked,
            "pending_window_labels": pending_labels,
            "calendar_windows_with_no_job_yet": cal,
            "coverage_notes": notes,
            "stopping_reason": "day12_increment_finished",
            "last_collection_footer": footer,
            "day3_added_vs_day2": {"silverfang88": 6986, "iiiinvest": 138, "alexandr_wang": 1704, "taresky": 8981, "thankUcrypto": 984}[handle],
            "day4_added_vs_day3": {"silverfang88": 9, "iiiinvest": 3, "alexandr_wang": 126, "taresky": 15712, "thankUcrypto": 210}[handle],
            "day5_added_vs_day4": {"silverfang88": 0, "iiiinvest": 0, "alexandr_wang": 0, "taresky": 32, "thankUcrypto": 0}[handle],
            "day6_added_vs_day5": {"silverfang88": 36, "iiiinvest": 47, "alexandr_wang": 11, "taresky": 25, "thankUcrypto": 116}[handle],
            "day7_added_vs_day6": {"silverfang88": 52, "iiiinvest": 15, "alexandr_wang": 13, "taresky": 35, "thankUcrypto": 28}[handle],
            "day8_added_vs_day7": {"silverfang88": 1, "iiiinvest": 0, "alexandr_wang": 0, "taresky": 0, "thankUcrypto": 0}[handle],
            "day12_added_vs_day11": len(posts) - {"silverfang88": 19964, "iiiinvest": 4917, "alexandr_wang": 3780, "taresky": 33366, "thankUcrypto": 8240}[handle],
            "day11_added_vs_day10": {"silverfang88": 4, "iiiinvest": 1, "alexandr_wang": 4, "taresky": 7, "thankUcrypto": 3}[handle],
            "day10_added_vs_day9": {"silverfang88": 0, "iiiinvest": 0, "alexandr_wang": 0, "taresky": 15, "thankUcrypto": 0}[handle],
            "day9_added_vs_day8": {"silverfang88": 14, "iiiinvest": 1, "alexandr_wang": 1, "taresky": 8, "thankUcrypto": 32}[handle],
        }
        (ROOT / handle / "coverage_manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        md = [
            f"# @{handle} coverage — day12 forward-increment close",
            "",
            f"Written {packaged_at} (Asia/Shanghai). **Explicitly partial.** {len(posts):,} unique posts. Profile lookup lifetime count {PROFILE_COUNTS[handle]:,} is not a missing-count proof. Profile not refreshed on day3–day12.",
            "",
            f"Stored span: {earliest.get('created_at_shanghai')} → {latest.get('created_at_shanghai')}.",
            "",
            f"Types: {dict(types)}.",
            "",
            "## UTC year indexes",
            "",
            "| UTC year | Captured posts | Archive |",
            "|---|---:|---|",
        ]
        for y in sorted(year_tables[handle]):
            md.append(f"| {y} | {year_tables[handle][y]} | [full text](archives/{y}.md) |")
        md += [
            "",
            "## Exact open / blocked / deferred / stalled windows",
            "",
            "| Window | Status | start_time UTC | end_time UTC | Next token |",
            "|---|---|---|---|---|",
        ]
        for j in open_or_blocked:
            tok = j.get("next_token")
            tok_s = f"`{tok}`" if tok else "`None`"
            md.append(
                f"| {j.get('label')} | {j.get('status')} | `{j.get('start_time')}` | `{j.get('end_time')}` | {tok_s} |"
            )
        if not open_or_blocked:
            md.append("| _(none for this handle)_ | | | | |")
        if pending_labels:
            md.append("")
            md.append("Pending labels: " + ", ".join(pending_labels) + ".")
        if cal:
            md.append("")
            md.append(f"Calendar windows with no job yet: {len(cal)} (see JSON).")
        md.append("")
        md.append("## Notes")
        md.append("")
        for n in notes:
            md.append(f"- {n}")
        md.append("")
        md.append("Machine-readable companion: `coverage_manifest.json`. Remaining-job authority: `../logs/remaining_jobs_day12.json`.")
        md.append("")
        (ROOT / handle / "coverage_manifest.md").write_text("\n".join(md) + "\n", encoding="utf-8")

        accounts_out[handle] = {
            "unique_posts": len(posts),
            "years_utc": year_tables[handle],
            "types": dict(types),
            "span_shanghai": [
                earliest.get("created_at_shanghai"),
                latest.get("created_at_shanghai"),
            ],
            "profile_post_count_at_first_lookup": PROFILE_COUNTS[handle],
        }
        print(f"rebuilt {handle}: {len(posts)} posts, years={year_tables[handle]}")

    summary = {
        "packaged_at_shanghai": packaged_at,
        "pass": "day12-final-five-handles",
        "claim_complete_retrieval": False,
        "unique_total": sum(accounts_out[h]["unique_posts"] for h in HANDLES),
        "added_day3": 18793,
        "added_day4": 16060,
        "added_day5": 32,
        "added_day6": 235,
        "added_day7": 143,
        "added_day8": 1,
        "added_day9": 56,
        "added_day10": 15,
        "added_day11": 19,
        "added_day12": sum(accounts_out[h]["unique_posts"] for h in HANDLES) - 70267,
        "added_since_day1": sum(accounts_out[h]["unique_posts"] for h in HANDLES) - 15370,
        "day3_calls_ingested": 925,
        "day4_calls_ingested": 923,
        "day5_calls_ingested": 7,
        "day6_calls_ingested": 18,
        "day7_calls_ingested": 14,
        "day8_calls_ingested": 6,
        "day9_calls_ingested": 11,
        "day10_calls_ingested": 157,
        "day11_calls_ingested": 10,
        "day12_calls_ingested": 8,
        "day12_unique_total": 70273,
        "day11_unique_total": 70267,
        "day10_unique_total": 70248,
        "day9_unique_total": 70233,
        "day8_unique_total": 70177,
        "day7_unique_total": 70176,
        "day6_unique_total": 70033,
        "day5_unique_total": 69798,
        "day4_unique_total": 69766,
        "day2_unique_total": 34913,
        "day1_unique_total": 15370,
        "last_collection_footer": footer,
        "daily_remaining": 982,
        "reserve": 75,
        "usable_to_reserve": 907,
        "stopping_reason": "Day-12 finished five-handle forward increment day12-inc-2026-12-08T0415-to-2026-12-08T1008 on 2026-12-08 evening Asia/Shanghai; not a 75-read reserve stop. Last footer daily 982 / usable 907. Explicitly partial: blocked SF 2026-11 parent (coverage verified, do not reopen) and stalled parents remain. Wang 2012-2014 stays exhausted. Deferred timeline-recent cursors remain exhausted.",
        "daily_reset_shanghai": "2026-12-09 08:00 Asia/Shanghai",
        "remaining_jobs": "logs/remaining_jobs_day12.json",
        "day12_footer": "X reads left for this user: 27 of 30 this minute (resets at 2026-12-08T10:10:00.000Z), 982 of 1000 today (resets at 2026-12-09T00:00:00.000Z).",
        "day11_footer": "X reads left for this user: 22 of 30 this minute (resets at 2026-12-08T04:17:00.000Z), 990 of 1000 today (resets at 2026-12-09T00:00:00.000Z).",
        "day10_footer": "X reads left for this user: 25 of 30 this minute (resets at 2026-12-07T13:53:00.000Z), 830 of 1000 today (resets at 2026-12-08T00:00:00.000Z).",
        "day9_footer": "X reads left for this user: 26 of 30 this minute (resets at 2026-12-07T13:10:00.000Z), 989 of 1000 today (resets at 2026-12-08T00:00:00.000Z).",
        "day8_footer": "X reads left for this user: 29 of 30 this minute (resets at 2026-12-06T13:28:00.000Z), 980 of 1000 today (resets at 2026-12-07T00:00:00.000Z).",
        "day7_footer": "X reads left for this user: 29 of 30 this minute (resets at 2026-12-06T13:00:00.000Z), 986 of 1000 today (resets at 2026-12-07T00:00:00.000Z).",
        "day6_footer": "X reads left for this user: 29 of 30 this minute (resets at 2026-12-02T06:53:00.000Z), 982 of 1000 today (resets at 2026-12-03T00:00:00.000Z).",
        "day5_footer": "X reads left for this user: 25 of 30 this minute (resets at 2026-12-01T14:10:00.000Z), 993 of 1000 today (resets at 2026-12-02T00:00:00.000Z).",
        "day4_footer": "X reads left for this user: 28 of 30 this minute (resets at 2026-11-27T02:52:00.000Z), 75 of 1000 today (resets at 2026-11-28T00:00:00.000Z).",
        "day3_footer": "X reads left for this user: 29 of 30 this minute (resets at 2026-11-26T01:32:00.000Z), 75 of 1000 today (resets at 2026-11-27T00:00:00.000Z).",
        "day2_footer": "X reads left for this user: 22 of 30 this minute (resets at 2026-11-25T01:37:00.000Z), 75 of 1000 today (resets at 2026-11-26T00:00:00.000Z).",
        "day1_footer": "X reads left for this user: 23 of 30 this minute (resets at 2026-11-24T12:33:00.000Z), 61 of 1000 today (resets at 2026-11-25T00:00:00.000Z).",
        "accounts": accounts_out,
        "types": dict(types_all),
        "open_work_after_reset": {
            "open_dated": jobs.get("next_priority_open_jobs"),
            "deferred_timeline_recent": jobs.get("deferred_overlapping_timeline_cursors"),
            "unstarted_incremental": jobs.get("incremental_snapshot"),
            "blocked": jobs.get("do_not_start_overlapping_pending"),
            "stalled_or_unproven": jobs.get("pagination_stalled_or_unproven"),
            "job_counts": {
                "open_dated": 0,
                "deferred_timeline_recent": 0,
                "actionable_pending": 0,
                "blocked_sf_2026_11": 1,
                "exhausted": 610,
                "pagination_stalled": 3,
                "not_proven_exhausted": 0,
                "no_job_calendar_windows": 0,
                "excluded_precreation_wang_placeholders": 17,
            },
        },
    }
    (ROOT / "collection_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print("wrote collection_summary.json total", summary["unique_total"])
    return {"accounts": accounts_out, "total": summary["unique_total"], "packaged_at": packaged_at}


if __name__ == "__main__":
    rebuild()
