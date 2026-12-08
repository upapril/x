# METHODOLOGY — day3 package

**26 Nov 2026, Asia/Shanghai (GMT+8).** Explicitly partial five-account public-post archive. This file describes how the corpus was collected, checked and packaged. It is not a completeness proof and not investment advice.

## Scope and identity

Handles only: `silverfang88`, `iiiinvest`, `alexandr_wang`, `taresky`, `thankUcrypto`. Public collection is authorized. No private legal-name inference. @alexandr_wang is treated as an operator, not a presumed trader. Significant Meta facts are limited to literal sourced wording already captured in `public_sources_wang.md` plus stored X text; no Meta/Scale/Reuters page was fetched or re-fetched on day3. Do not conflate Meta leadership HTML with packaging-note wording.

## Collection recipe (unchanged)

Public shared X MCP tool `search_posts_all` only. Query `from:<handle>`. `sort_order=recency`. `max_results=25`. Fields: `created_at,public_metrics,note_post,entities,attachments,lang,conversation_id`. Expansions: `author_id,referenced_posts,in_reply_to_user_id`. Always `write_to_file: true`, then disk ingest with `python3 _tools/checkpoint_batch.py`. Rate limits: 30 reads/minute, 1,000/day. A 75-read daily reserve is a hard stop: collection ends when remaining would drop to 75 or below (landing at 75 / usable 0 is the intended stop).

JSONL is split on the literal newline byte, not `str.splitlines()`. Canonical records use `created_at_utc` / `created_at_shanghai` (not an empty `created_at`). Author IDs checked on every top-level post: Wang `615818451`, III `1589763597705437184`, SF `1435990322702520320`, taresky `368245720`, thankUcrypto `705564530936418304`.

Terminal status is derived from ingest: empty `result_count` 0 with no `next_token`. Short nonempty pages that still return a `next_token` are followed, including 1–24 result pages. 255/256-byte responses with `result_count` 0 and no `next_token` are true terminals. Unusual small sizes and 6.6KB/9-line Full-text pointer pages are ingested (pointers are followed), not assumed terminal.

Never reuse stalled or exhausted parent tokens: SF 2023-09, SF 2026-07 parent, III 2026-08 parents. Never open SF 2026-11. Wang 2012–2014 remains not_proven_exhausted; do not blindly reuse a lost historical empty-page input token. Defer overlapping taresky / thankUcrypto timeline-recent cursors rather than rewalking finished months.

`_tools/checkpoint_batch.py` uses `BASE_CALLS_BEFORE_DATA_CHUNK = 1816`. Day3 `calls_this_pass` at reserve close is 2,741 (= 1,816 + 925 ingested day3 calls). Packaged unique baseline from day2 is 34,913; day1 close was 15,370.

## Day3 stop

Collection stopped at the **true 75-read reserve** on **26 Nov 2026 09:31:16 GMT+8 Asia/Shanghai**. Authoritative footer:

`X reads left for this user: 29 of 30 this minute (resets at 2026-11-26T01:32:00.000Z), 75 of 1000 today (resets at 2026-11-27T00:00:00.000Z).`

Daily remaining 75; usable 0; reset **2026-11-27 08:00 Asia/Shanghai** (2026-11-27T00:00:00.000Z). This packaging pass collected **no new X posts** and did not call X search/timeline tools. No pending fetched pages were left uningested at reserve close.

## Counts

53,706 unique posts: SF 19,848; III 4,850; Wang 3,625; taresky 17,532; thankUcrypto 7,851. +18,793 versus day2 34,913; +38,336 versus day1 15,370.

UTC year indexes are in each account `coverage_manifest.md` and `archives/<year>.md`. Notable day3 fill-ins: SF 2024/2025/2026; taresky 2023 and 2024; Wang 2024–2026 (2026-09 still open); thankUcrypto 2023; iiiinvest 2025.

## Validation

- Fast ID / author-attribution / day2-ID-retention checks passed at reserve close and were re-run in the full audit.
- Full raw-text / provenance audit: every post’s `collection.page_file` resolves; raw page contains the post id; stored `full_text` or `text` matches a raw candidate text field. JSONL SHA256 recorded. Control characters other than TAB/LF/CR are rejected. U+2028 on SF `2110119596435054716` is retained. Three pinned-post `collection.page_file` values remain `../_raw/pinned_posts_get_posts_by_ids.json`.
- After rebuild: `posts_lite.jsonl` is equivalent on id / timestamps / display text; year archives contain headings and literal post text; citation ledger excerpts exist in the store.
- Prior immutable ZIP SHA256 values were rehashed and left unchanged (see `logs/day3_package_validation.json` and the package artifacts JSON).

Day2 validation files (`logs/day2_validation_checkpoint.json`, `logs/day2_package_validation.json`, `logs/day2_citation_ledger.json`, `logs/remaining_jobs_day2.json`, `logs/DAY2_FINAL_REMAINING_JOBS.json`) were not overwritten.

Rebuild used `_tools/rebuild_day3_artifacts.py` (literal newline split; dynamic backtick fences). Day2 rebuild/package/analysis scripts were not run as-is.

## Remaining work after the 27 Nov 2026 08:00 Asia/Shanghai reset

Recorded in `logs/remaining_jobs_day3.json` and `collection_summary.json`; not walked in this pass:

1. Open dated: Wang 2026-09 p23 +536, next_token `b26v89c19zqg8o3juezidpc17rh8q611r4x6m7qlzhd31`, window 2026-09-01T00:00:00Z–2026-10-01T00:00:00Z, still open after a 25-result Full-text pointer page.
2. Unstarted incremental: 2026-11-25T00:35:00Z–2026-11-25T23:59:00Z. Prior increment through 2026-11-25T00:35:00Z stays terminal for all five.
3. Deferred: taresky and thankUcrypto timeline-recent cursors.
4. Blocked: SF 2026-11. Stalled/unproven: SF 2023-09, SF 2026-07 parent, III 2026-08 parents, Wang 2012–2014 not_proven_exhausted.
5. Job-count summary: 1 open dated; 2 deferred timeline-recent; 0 actionable pending; 1 blocked SF 2026-11; 360 exhausted; 3 pagination_stalled; 210 no-job calendar windows; 17 excluded pre-creation Wang placeholders.

Next collection log after reset: `logs/day3_batch111.txt` (do not create via collection now).

## Packaging

NEW artifact stem `/workspace/x-research-day3-final`. If split, independently extractable numbered ZIPs are each below 25,000,000 bytes. Extract all parts to the same destination. Every ZIP is CRC-tested and every packaged file is SHA256-compared to disk. Exclude `*.bak*`, `__pycache__`, `.pyc`. Prior ZIPs remain outside this tree and are not modified. File hashes: `FILE_SHA256SUMS.json`. Manifest: `PACKAGE_README.md`. Validation: `logs/day3_package_validation.json`. Citation ledger: `logs/day3_citation_ledger.json`.

## Integration boundary

No GitHub writes from this work. PR1 and PR2 are already merged into main (PR2 merge `e21cbe0c18d98b2d2fe460a838ed643833e086ef`). Later parent opens a **NEW PR from current main**. No merge authorization is granted here. Upstream finance skills were not executed.


## Day-4 addendum (27 Nov 2026, Asia/Shanghai)

Day4 public collection (27 Nov 2026) used the same shared `x.search_posts_all` method (max_results 25, recency, `from:<handle>`, established fields/expansions, write_to_file and disk ingest). 923 data-chunk calls were ingested on top of the 2,741 day3 `calls_this_pass` baseline (calls_this_pass 3,664). Collection stopped when a live footer showed **75 of 1000** daily reads remaining at 2026-11-27 10:51:24 GMT+8: `X reads left for this user: 28 of 30 this minute (resets at 2026-11-27T02:52:00.000Z), 75 of 1000 today (resets at 2026-11-28T00:00:00.000Z).` Usable = 0. No further X reads were taken after that footer.

Validation at packaging: string IDs, author-folder match, global dedup, and **retention of every packaged id from the day-1, day-2, and day-3 final zips** all passed (`logs/day4_package_validation.json`). Prior immutable zip hashes, including day3-final and its parts, were unchanged. Profiles were not refreshed. Unusual `1jzu9lk...` pagination prefixes were followed exactly; short pages with a next_token were not treated as terminal.

Remaining after this reserve stop (exact tokens in `logs/remaining_jobs_day4.json`): open taresky 2012-06 mid-month `1jzu9lk96gu5npvzzanm3xv7nxvpxvpqi095bckztcvx` (do not reuse last_input_token `1jzu9lk96gu5npvzzao158uyzgd8qu0oxkp1ukpijtdp`); four unattempted taresky calendar windows 2011-12 through 2011-09; deferred taresky and thankUcrypto timeline-recent cursors; blocked silverfang88 2026-11; stalled parents listed there must never be reused. thankUcrypto has 0 remaining unattempted calendar windows. Wang 2012–2014 remains not_proven_exhausted. Resume collection only after 2026-11-28 08:00 Asia/Shanghai. The parent handles any quota-reset routine and any new PR; none was created or opened in this packaging pass.


## Day-5 addendum (1 Dec 2026, Asia/Shanghai)

New day-5 data-collection pass on 1 Dec 2026 evening Asia/Shanghai, after later daily quota resets. The Nov 27 reserve footer was stale; the first live footer this pass was `X reads left for this user: 29 of 30 this minute (resets at 2026-12-01T14:09:00.000Z), 999 of 1000 today (resets at 2026-12-02T00:00:00.000Z).` Collection used public shared `x.search_posts_all` only (max_results 25, sort_order recency, write_to_file, disk ingest). 7 ingested calls (calls_this_pass 3671 = 3664 + 7). Stop reason: remaining actionable calendar windows finished, not a 75-read reserve. Last footer: `X reads left for this user: 25 of 30 this minute (resets at 2026-12-01T14:10:00.000Z), 993 of 1000 today (resets at 2026-12-02T00:00:00.000Z).` Usable 918 at stop.

Counts: 69,798 unique (SF 19,857; III 4,853; Wang 3,751; taresky 33,276; thankUcrypto 8,061). +32 vs day-4 packaged 69,766, all taresky. Day-4 zip and parts are immutable and were not modified. Remaining jobs: `logs/remaining_jobs_day5.json`. Validation: `logs/day5_package_validation.json`.

## Day-6 addendum (2 Dec 2026, Asia/Shanghai)

Day6 (2 Dec 2026, Asia/Shanghai) was an increment-plus-reopen pass after the 2026-12-02 08:00 Asia/Shanghai daily reset. Five pending jobs labeled `day6-inc-2026-11-25T2359-to-2026-12-02T0650` were registered before the first ingest (`start_time` 2026-11-25T23:59:00Z, inclusive 1-second overlap with the exhausted day4 increment; `end_time` 2026-12-02T06:50:00Z). Dedup dropped any repeat at the overlap second. All five increment windows were walked with `search_posts_all`, max_results 25, sort recency, and every next_token — including short pages — until a true terminal page (result_count 0 and no next_token).

@alexandr_wang 2012-2014 was then reopened from `2012-06-23T00:00:00Z`–`2015-01-01T00:00:00Z` with no pagination token, because the earlier empty-page input token had not been saved. The first reopen page returned the already-stored 2012-06-23 post plus next_token `1jzu9lk96gu5npvzzaovghxu9ilsl0q9nm5w4syxkz25` (unusual `1jzu9lk...` prefix, followed exactly). The next page was a true terminal; that input token is saved as `last_input_token`. The window is now exhausted. 17 pre-creation placeholders were not invented or opened.

18 public X reads were ingested (calls_this_pass 3689 = 3671 + 18). Last live footer: 982 of 1000 daily reads remaining (usable 907 to the 75-read reserve). Collection stopped because the planned day-6 work finished, not because the reserve was hit. Deferred timeline-recent cursors and the blocked silverfang88 2026-11 window were not opened; stalled parents were not reused. Public shared `x` tools only; no browser login, no user-X plugin, no bearer, no GitHub writes. Prior immutable zips were not modified.

## Day-7 addendum (6 Dec 2026, Asia/Shanghai)

Day7 (6 Dec 2026, Asia/Shanghai) was a forward-increment pass after later daily resets. Five pending jobs labeled `day7-inc-2026-12-02T0650-to-2026-12-06T1250` were registered before the first ingest (`start_time` 2026-12-02T06:50:00Z, inclusive 1-second overlap with the exhausted day6 increment; `end_time` 2026-12-06T12:50:00Z). Dedup dropped any repeat at the overlap second. All five windows were walked with `search_posts_all`, max_results 25, sort recency, and every next_token — including short pages — until a true terminal page (result_count 0 and no next_token).

14 public X reads were ingested (calls_this_pass 3703 = 3689 + 14). Last live footer: 986 of 1000 daily reads remaining (usable 911 to the 75-read reserve). Collection stopped because the planned day-7 increment finished, not because the reserve was hit. Deferred timeline-recent cursors and the blocked silverfang88 2026-11 window were not opened; stalled parents were not reused; Wang 2012-2014 was left exhausted. Public shared `x` tools only; no browser login, no user-X plugin, no bearer, no GitHub writes. Prior immutable zips were not modified.

## Day-8 addendum (6 Dec 2026, Asia/Shanghai)

Day8 (6 Dec 2026 ~21:25 Asia/Shanghai) was a short forward-increment pass after PR #3 was already merged by the parent. Five pending jobs labeled `day8-inc-2026-12-06T1250-to-2026-12-06T1325` were registered before the first ingest (`start_time` 2026-12-06T12:50:00Z, inclusive 1-second overlap with exhausted day7-inc; `end_time` 2026-12-06T13:25:00Z). All five windows were walked to true terminals.

6 public X reads were ingested (calls_this_pass 3709 = 3703 + 6). Last live footer: 980 of 1000 daily reads remaining (usable 905). Collection stopped because the planned day-8 increment finished, not because the reserve was hit. Deferred timeline-recent cursors and blocked SF 2026-11 were not opened; stalled parents were not reused. No GitHub writes from the box; parent will open a NEW PR later if needed (do not update merged PR #3). Prior immutable zips were not modified.

## Day-9 addendum (7 Dec 2026, Asia/Shanghai)

Collected forward increment `day9-inc-2026-12-06T1325-to-2026-12-07T1306` (start_time 2026-12-06T13:25:00Z, end_time 2026-12-07T13:06:00Z; 1s inclusive overlap with exhausted day-8 increment; dedup handled). All five handles walked to terminal empty pages (result_count 0, no next_token).

11 public X reads were ingested (calls_this_pass 3720 = 3709 + 11). Last live footer: 989 of 1000 daily reads remaining (usable 914). Collection stopped because the planned day-9 increment finished, not because the reserve was hit. Deferred timeline-recent cursors and blocked SF 2026-11 were not opened; stalled parents were not reused. No GitHub writes from the box; parent will update open PR #4 in place if still open (or open a NEW PR from then-current main if already merged). Do not merge PR #4. Prior immutable zips including day8-final were not modified.

## Day-10 note (7 Dec 2026, Asia/Shanghai)

Deferred `7140…` tokens are **`get_users_posts` pagination_tokens** (user id + pagination_token). `search_posts_all` rejects them as Invalid next_token (two probes burned daily reads before the switch). Walked both deferred timeline-recent cursors to true terminals with public shared `x` only; `write_to_file` + `checkpoint_batch.py` ingest. Stopped because both cursors exhausted (last live footer daily 830 / usable 755), not the 75-read reserve. Day-9 finals left immutable.

## Day-11 note (8 Dec 2026, Asia/Shanghai)

Five-handle forward search_posts_all window `day11-inc-2026-12-07T1306-to-2026-12-08T0415` (start 2026-12-07T13:06:00Z, end 2026-12-08T04:15:00Z / 12:15 Asia/Shanghai). One-second inclusive overlap with exhausted day9-inc end; dedup drops repeats. Day-10 was deferred-cursor only (no forward window). Short pages with next_token were followed to true empty terminals. Stopped because the planned increment finished (last live footer daily 990 / usable 915), not the 75-read reserve. Prior day-10/day-9 finals left immutable.

## Day-12 note (8 Dec 2026, Asia/Shanghai)

Five-handle forward search_posts_all window `day12-inc-2026-12-08T0415-to-2026-12-08T1008` (start 2026-12-08T04:15:00Z / 12:15 Asia/Shanghai, end 2026-12-08T10:08:00Z / 18:08 Asia/Shanghai). One-second inclusive overlap with exhausted day11-inc end; dedup drops repeats. 8 public shared `x` calls: iiiinvest and alexandr_wang returned an empty first page with no next_token (exhausted, +0); silverfang88, taresky and thankUcrypto returned short first pages with a next_token, and each second page was empty with no next_token (exhausted). Added 6 unique posts (silverfang88 +3, taresky +1, thankUcrypto +2); archive total 70,273. Stopped because the planned increment finished (last live footer daily 982 / usable 907), not the 75-read reserve. SF 2026-11 parent not opened; stalled parent tokens not reused. Prior day-11 and earlier finals left immutable.
