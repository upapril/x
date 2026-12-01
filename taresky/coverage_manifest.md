# @taresky coverage — day4 reserve close

Written 2026-12-01T22:02:05.549418+08:00 (Asia/Shanghai). **Explicitly partial.** 33,244 unique posts. Profile lookup lifetime count 34,003 is not a missing-count proof. Profile not refreshed on day3 or day4.

Stored span: 2012-01-31 15:10:24 GMT+8 → 2026-11-25 08:27:48 GMT+8.

Types: {'repost': 924, 'reply': 18132, 'original': 11414, 'quote': 2774}.

## UTC year indexes

| UTC year | Captured posts | Archive |
|---|---:|---|
| 2012 | 538 | [full text](archives/2012.md) |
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
| 2026 | 3122 | [full text](archives/2026.md) |

## Exact open / blocked / deferred / stalled windows

| Window | Status | start_time UTC | end_time UTC | Next token |
|---|---|---|---|---|
| timeline-recent | open | `None` | `None` | `7140dibdnow9c7btwp0gm9gqgrurrob7n4a5eytlynzg0` |
| 2012-06 | open | `2012-06-01T00:00:00Z` | `2012-07-01T00:00:00Z` | `1jzu9lk96gu5npvzzanm3xv7nxvpxvpqi095bckztcvx` |

Calendar windows with no job yet: 4 (see JSON).

## Notes

- Explicitly partial. Day4 collection stopped at the true 75-read daily reserve (usable 0) on 2026-11-27 10:51:24 GMT+8. Not window exhaustion.
- Profile lookup lifetime counts are not missing-count proofs. Profiles were not refreshed on day3 or day4.
- Archives and this manifest were rebuilt from canonical normalized/posts.jsonl at day4 packaging. Day-3 findings in analysis.md are retained; day-4 addenda cover only newly collected material.
- All walked 2013–2015 windows and 2016-01 through 2022-11 (plus already-exhausted 2022-12, 2021-01, 2016-12), and 2012-12 through 2012-07 plus 2012-05 through 2012-01, are exhausted. The still-open window is the 2012-06 mid-month cursor (p12 +299, next_token 1jzu9lk96gu5npvzzanm3xv7nxvpxvpqi095bckztcvx; do not reuse last_input_token 1jzu9lk96gu5npvzzao158uyzgd8qu0oxkp1ukpijtdp). Four unattempted calendar windows remain (2011-12 back to 2011-09). The timeline-recent cursor stays deferred. Incremental day4-inc-2026-11-25T0035to2359 was exhausted (0 new taresky posts).

Machine-readable companion: `coverage_manifest.json`. Remaining-job authority: `../logs/remaining_jobs_day4.json`.

