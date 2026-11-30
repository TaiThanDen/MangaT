# Automated MangaDex research collection

Status: implemented command-line research utility, **not** an application connector or semantic-quality evaluator. Added 2026-11-17 for the user's request to filter/download in the background and inspect later.

## Entry point

[Collector](../../scripts/collect_mangadex.py), [optional dependencies](../../scripts/requirements-data-research.txt), and [offline policy/integrity tests](../../scripts/tests/test_collect_mangadex.py).

Use an absolute output directory on the intended data volume, outside this repository:

```bash
python3 scripts/collect_mangadex.py \
  --output /ABSOLUTE/DATA/VOLUME/MangaT-data/DATA-RESEARCH-004 \
  --workers 6 \
  --reserve-gib 20 \
  --max-download-gib 72
```

The path above is a placeholder. The invoking agent records the actual volume/path only in local run files. A second process cannot collect into the same directory while its lock is held. For output under `/run/media`, the expected volume must be mounted; the tool will not silently create a replacement directory on the root filesystem.

## Discovery and selection

- Discover all candidates declaring a Vietnamese edition in the chosen `safe`/`suggestive` rating scope, with available chapters. No genre or original-language filter. This is a bounded API query, not a claim to mirror every MangaDex rating or every page on the site.
- Verify Vietnamese availability with a feed request excluding empty, unavailable, future and external-link-only chapters. A language flag alone cannot pass the filter.
- Fetch actual JA/VI/EN chapter resources. Prefer shared JA–VI ranges; use EN–VI otherwise. Add the third language for the selected shared range when available.
- Keep one stable provider group bucket per language. Uncredited releases are separated by uploader ID, or by release when attribution is unknown; they are not silently joined into one edition.
- Select the opening continuous integer range starting at 0 or 1. A jump from chapter 45 to 65 stops selection at 45. Never report that range as 70 consecutive chapters. A source with only late numbered chapters is excluded rather than silently called complete.
- Decimal/special chapters cannot fill missing integers. Single unnumbered releases on both sides can be acquired as an explicitly marked candidate; matching `null` labels does not prove alignment.
- Numbering restarted across multiple known volumes needs review and is not flattened automatically. Label overlap, volume differences and actual page/text alignment remain distinct concepts.
- The official test-work record is excluded from story acquisition. Source variants and provider work IDs remain provider records, not independently approved canonical story identities.

Original language stays as a provider metadata assertion with a source receipt. Visible Japanese text does not automatically make an edition the original. Ratings, follower counts and fluency do not establish translation fidelity.

## Curated research rounds

The proposed first round covers 100 distinct works, with 80 sampled at one or two chapters for breadth and 20 sampled at 22–30 continuous chapters for story context. The genre targets are 20 romance/slice of life/school, 15 action/adventure, 15 fantasy/isekai, 15 drama/psychological, 12 mystery/horror, 10 comedy and 13 historical/science fiction/sports/professional settings. Assign one primary group per work. These are targets; report gaps when verified data cannot fill them.

Run [the sample planner](../../scripts/plan_manga_sample.py) with `--root` set to the existing research directory. It reads the checkpoint without changing the queue and writes `automation/sample-shortlist.json`. Breadth uses complete release pairs. Deep candidates use 22 numbered chapters with no gaps, more than 30 declared page images in each edition of every chapter, and at least one complete pair available for screening. Candidate rank favors JA–VI, then completed coverage and fewer missing pages. The shortlist reports quota gaps and the remaining page estimate. Review source and alignment before scheduling downloads or assigning held-out works.

Reuse the existing EN–VI collection for its own evaluation track and prioritize new JA–VI discovery where coverage is thin. Keep Japanese-only material for Japanese OCR and story context. For JA–VI evaluation, verify the source edition and match actual scenes before using the corresponding Vietnamese release as a reference. Report JA–VI and EN–VI results separately. Use the OCR processing outputs to screen text and alignment, and hold out evaluation works by title. Keep the Vietnamese answer and future chapters out of the context supplied to the system for that case.

On a weak connection, run the metadata audit first:

```bash
python3 scripts/collect_mangadex.py --output /ABSOLUTE/DATA/VOLUME/MangaT-data/DATA-RESEARCH-004 --audit-ja-vi
```

The audit searches works declaring available Japanese editions regardless of original language, then checks chapter feeds for JA–VI candidates, including continuous runs that begin after chapter 1. It writes per-work checkpoints under `automation/ja-vi-audit/works/` and reuses recent metadata. The scope is limited by the provider's metadata and pagination. Matching chapter labels are candidates for visual verification. A Japanese edition of a work originally written in another language is recorded as an edition, with the original language retained separately.

After reviewing the audit, write an array of selected release UUIDs and pass it to `--chapter-plan /path/to/plan.json` with the same output root and ratings. The collector claims only the listed audited releases, reuses completed releases and validates reusable pages from partial releases. Audit and planned download modes cap API pacing at one request per second and use the existing retry, cooldown and disk-reserve behavior. Start with the default six workers and three image requests per second, then adjust to measured throughput.

## Three-language candidates

Run [the bridge planner](../../scripts/plan_manga_bridge.py) with the same `--root` and `--ratings` as the audit. It joins Japanese releases from the local queue or audit to completed English and Vietnamese releases by work ID and normalized chapter number, rejecting conflicting known volume numbers. It reports already available triplets and Japanese releases eligible for a scoped download in `automation/bridge-candidates.json`. The current audit searches for Japanese and Vietnamese feed candidates. The planner uses locally stored English releases and does not query or download anything itself.

Review the proposed IDs and copy selected eligible Japanese release IDs into the chapter plan. After acquisition, use the [OCR and alignment processor](PROCESSING.md) to compare the actual pages and confirm corresponding scenes. Chapter labels and shared English text may suggest candidates for review; use matches from other works only as examples of language or style.

## Download and resume

The default is six chapter workers sharing request gates: metadata API initially two starts per second, image requests initially capped at three starts per second, and MangaDex@Home delivery requests at least 2.1 seconds apart. Worker count and the image ceiling are configurable up to 40. At the user's request the current run uses 40 workers and an experimental image ceiling of eight requests per second, resuming at its previous pace (initially five). Eight is a user hypothesis, not a verified provider limit. After 180 seconds without an image error and at least 30 successes, pace increases by 10%, up to the effective ceiling. Image transport/400/408/5xx errors halve pace, with a floor of one request per second. HTTP 429 also records the failing pace and lowers the learned ceiling to 80% of that pace, never raising an existing learned ceiling. Failures arriving within 20 seconds of a reduction are treated as the same in-flight burst rather than halving once per worker. Further bursts can reduce pace again. Cooldown time does not count toward the stability window. Current pace, failing pace and learned ceiling survive restart; the stability window starts fresh. This policy approaches a conservative operating pace, not a proven maximum sustainable source rate. Metadata errors also reduce the API gate independently, with a four-request-per-second ceiling (starting at two). An API 429 triggers shared cooldown without treating its API pace as an image-rate failure. The ceiling is not a promise that the source will accept that rate.

Downloads use provider `data-saver` images. Compressed and uploader-original variants are not counted as different story pages. Source URLs come from current MangaDex@Home responses, not hardcoded CDN hosts. TLS certificate checks remain enabled; no browser sessions, tokens or proxy overrides are used.

Each page is streamed with a 64 MiB body cap, opened/decoded, hashed and saved to a content-addressed asset store. A page is checkpointed only after successful storage. Reuse requires the same chapter/source filename and a matching local SHA-256; corrupted assets are fetched again. The 004 pilot's existing page manifests can be reused without downloading their bodies again.

Local SQLite state claims jobs atomically across threads. `automation/state.sqlite3` holds work selection, jobs and page references; it is research state, not an application DB migration. Raw API receipts include immutable response snapshots. Completed chapters also produce the existing research acquisition manifests for later inspection.

Each invocation limits newly received image bytes. The default 72 GiB transfer cap is separate from the 20 GiB free-space reserve. Parallel workers share one budget lock. The downloader stops at either limit, preserving pending/partial jobs and space for other datasets. It does not format disks, delete prior data or expand its budget automatically.

HTTP 403 stops collection. HTTP 429 reduces pace and places both request gates into a shared cooldown honoring Retry-After (or the rate-limit reset timestamp), using 20 seconds when no valid guidance is present. There are at most three attempts; repeated 429 or a requested cooldown longer than one hour stops with a checkpoint. Waiting threads do not hold the rate lock, so new cooldowns and stop signals can take effect. This does not rotate hosts, identities or routes. Transport failures and HTTP 400/408/5xx have bounded backoff; repeated failures stop or retain a partial chapter. The identical metadata request was observed returning 400 and later 200, so 400 is retried only within that finite budget. Error excerpts and the first stop cause are preserved. Missing/withdrawn 404/410 chapters stay unavailable; 401 is recorded as requiring access, without fetching credentials. Failed MangaDex@Home health reports are queued locally after a bounded circuit breaker rather than retried per page indefinitely.

## Background operation and later inspection

The invoking agent may detach the collector with stdout/stderr directed to a local log. After verifying startup, it stops monitoring when the user requests that handoff. This is one local process, not a scheduled automation or autonomous agent loop.

Local inspection points:

| Artifact | Meaning |
| --- | --- |
| `automation/status.json` | PID, state, candidate metadata stored/total, actual work screening progress, job counts, received bytes, remaining storage and first stop reason |
| `automation/candidate-pool.json` | Discovery query count, rating scope and source response receipts |
| `automation/catalog.json` | Checked work list, actual chapter counts, selected continuous ranges and exclusion reasons |
| `automation/events.jsonl` | API/page outcomes and technical failures |
| `automation/state.sqlite3` | Durable resumable job/page state; do not edit while the collector runs |
| `normalized/acquisitions` | Complete chapter manifests; incomplete pages remain checkpointed in SQLite |
| `assets/sha256` | Source image files, including reusable pilot assets |

On a later user request, check whether the PID still belongs to this collector, inspect status/logs, then run mechanical and visual checks on the acquired artifacts. `works_with_complete_release` means a provider work record has at least one complete release; it does not mean every chapter/language of that work was downloaded. No stored draft or downloaded translation is marked human-approved automatically.

To interrupt, send SIGTERM to the verified collector PID. The process saves its state and allows in-flight work to unwind. Run the same command later to resume active/partial jobs; verified complete pages are reused. Do not delete the state DB to resume.

## Validation and source terms

```bash
python3 -m unittest discover -s scripts/tests -v
python3 scripts/check_docs.py
git diff --check
```

The tests cover false language flags, 45-to-65 gaps, group mixing, Japanese/English pair priority, volume resets, unavailable/external releases, decimal labels, corrupt cache reuse, parallel storage limits and unique job claims. They do not prove live source availability, translation quality, OCR coverage or lettering quality.

[MangaDex API policy](https://gitlab.com/mangadex-pub/mangadex-api-docs/-/blob/main/index.md), [limits](https://gitlab.com/mangadex-pub/mangadex-api-docs/-/blob/main/2-limitations.md), and [image delivery](https://gitlab.com/mangadex-pub/mangadex-api-docs/-/blob/main/04-chapter/retrieving-chapter.md) govern access. Keep author/MangaDex/group attribution and honor removal requests. API access does not establish redistribution permission for every work. Artifacts remain private local research; no public pack is created by this utility.

## Direct-release coverage report

`scripts/report_direct_coverage.py` reports known queued releases for a supplied work list across one or more local collector roots. It excludes external URLs and zero-page releases, deduplicates by release ID, and counts complete chapter labels only when stored page indices and declared counts agree. `--verify-assets` also checks each stored image against its SHA-256. Chapter-number matches are review candidates, not proof of corresponding scenes; unnumbered editions remain unresolved. The report does not independently survey the entire live feed and must not be used to claim every available release is downloaded. It reads collector checkpoints without changing them.
