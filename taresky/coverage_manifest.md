# @taresky coverage — day10 deferred-cursor close

Written 2026-12-07T21:55:14.047484+08:00 (Asia/Shanghai). **Explicitly partial.** 33,359 unique posts. Profile lookup lifetime count 34,003 is not a missing-count proof. Profile not refreshed on day3–day10.

Stored span: 2012-01-31 15:10:24 GMT+8 → 2026-12-07 17:22:03 GMT+8.

Types: {'reply': 18193, 'original': 11446, 'quote': 2788, 'repost': 932}.

## UTC year indexes

| UTC year | Captured posts | Archive |
|---|---:|---|
| 2012 | 570 | [full text](archives/2012.md) |
| 2013 | 310 | [full text](archives/2013.md) |
| 2014 | 1074 | [full text](archives/2014.md) |
| 2015 | 957 | [full text](archives/2015.md) |
| 2016 | 1413 | [full text](archives/2016.md) |
| 2017 | 1805 | [full text](archives/2017.md) |
| 2018 | 1146 | [full text](archives/2018.md) |
| 2019 | 1823 | [full text](archives/2019.md) |
| 2020 | 2010 | [full text](archives/2020.md) |
| 2021 | 1688 | [full text](archives/2021.md) |
| 2022 | 3279 | [full text](archives/2022.md) |
| 2023 | 5117 | [full text](archives/2023.md) |
| 2024 | 5168 | [full text](archives/2024.md) |
| 2025 | 3794 | [full text](archives/2025.md) |
| 2026 | 3205 | [full text](archives/2026.md) |

## Exact open / blocked / deferred / stalled windows

| Window | Status | start_time UTC | end_time UTC | Next token |
|---|---|---|---|---|
| _(none for this handle)_ | | | | |

## Notes

- Explicitly partial. Day10 exhausted both deferred timeline-recent cursors (taresky p128 + thankUcrypto p31) on 2026-12-07 evening Asia/Shanghai (not a 75-read reserve stop; last footer daily 830 / usable 755).
- Profile lookup lifetime counts are not missing-count proofs. Profiles were not refreshed on day3 or day4.
- Archives and this manifest were rebuilt from canonical normalized/posts.jsonl at day10 packaging. Day-3 through day-9 findings in analysis.md are retained; day-10 addenda cover only newly collected material.
- All walked 2011-09 through 2015 windows and 2016-01 through 2022-11 (plus already-exhausted 2022-12, 2021-01, 2016-12) remain exhausted. Day6–day9 increments are exhausted (day9 p2 +8). No remaining unattempted calendar windows. The earliest stored post is 2012-01-31. The timeline-recent cursor is exhausted (128 pages, API recent-window terminal at ~2025-12-20).

Machine-readable companion: `coverage_manifest.json`. Remaining-job authority: `../logs/remaining_jobs_day10.json`.

