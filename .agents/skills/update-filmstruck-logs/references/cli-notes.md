# CLI behavior and safe lookup

These notes reflect the source implementation inspected for this skill. Confirm the installed CLI with `--help` and `add --help`; use `dotnet tool list --global` for the version of a globally installed tool. Do not upgrade a user's tool implicitly. There is no CLI `--version` flag.

## Relevant capabilities and constraints

- `add` supports `--title`, `--date`, `--location`, `--companions`, `--tmdb-id`, `--default-poster`, and `--no-tmdb`. It has no dry-run, search-only, poster-export, or `--poster-path` option. `--no-tmdb` and `--tmdb-id` are mutually exclusive.
- A search lists up to five results with year and director. `<Cancel>` returns without a write. `--tmdb-id` skips search/confirmation and validates the ID, so establish identity first.
- `add` loads the log and metadata before prompting and later rewrites **all** of `log.csv` and `films.csv`, then `stats.csv`. Never hold competing add sessions, and compare state after errors before retrying. Console text “Added to films.csv” can appear before any disk write; inspect files rather than trusting that message.
- Poster selection lists up to five posters only when there are multiple and `--default-poster` is absent. `'s'` retains the cached/current poster; it does not cancel the watch. `--default-poster` bypasses review and can retain cached metadata. One/no-poster cases skip the poster prompt and retain the approved metadata's poster path, which is not necessarily the first image-list entry. Never assume a single poster URL will be printed.
- A successful add stores the supplied title in `log.csv`, even if the CLI found a different canonical title in `films.csv`. It does not deduplicate watches. Use canonical titles and check before replaying anything.
- The CLI's root search requires a `.git` directory, not a linked-worktree `.git` file. Run from the intended root, after verifying `filmstruck.json` and `data/log.csv` exist.
- `calculate` rewrites `data/stats.csv`. `build` writes `index.html` at the root, creating a default `favicon.png` if absent. Ignore the add command's stale suggestion to run `node build.js`; use `filmstruck build`.
- Metadata columns are `tmdbId,title,director,releaseYear,language,posterPath` and optional `runtimeMinutes` on current versions. Do not drop runtime or other existing columns in a scoped edit, or run an older CLI that drops them on write. Builds support legacy six-column files.
- Cached metadata is per ID, while log rows represent watches. Updating one cached poster affects every watch of that film in that repository. Legitimate rewatches are not duplicate errors.
- The main grid sorts newest date first, then later CSV row first for equal dates. Clear companion filters before checking full-log counts and order; favorites are a separate grid.

## Disposable lookup site

Before a live add, compare the site's CSV headers with the installed writer's supported schema. If columns or field formats are unfamiliar, exercise an offline `add --no-tmdb` in a disposable site seeded with **synthetic** records using the same headers and representative values. Compare before/after fields, headers, and untouched records. Do not copy private watch history into public fixtures. If any column or value would be lost, stop live adds and use a compatible CLI; a post-write check is too late to establish compatibility. This also catches older writers that omit runtime data.

Perform provisional lookup away from every live site. Create a unique directory with the environment's temporary-directory facility, initialize a local Git repository there (real `.git` directory), and create only this synthetic seed:

`filmstruck.json`:

```json
{"username":"preview","siteTitle":"Poster review"}
```

`data/log.csv` (header only):

```csv
date,title,location,companions,tmdbId
```

An absent `films.csv` is supported. Run the launcher by its resolved path from this scratch root in a PTY with the inherited API key. Do not echo the key or enable shell tracing.

1. Run `add --title <search text>`, leaving `--date` unset. Select a result only when the user's identity evidence makes it exact; ask when multiple candidates remain plausible. Capture displayed poster URLs, paths, and labels.
2. Once options are captured, interrupt and **wait for termination** before another session. Do not type `'s'` expecting cancellation. With multiple posters, interrupt at the poster-number prompt; with one/none, the date prompt is the next safe stopping point. With `--date` omitted, a real target would not yet have been written, but scratch isolation also protects against accidental completion.
3. If canonical ID/title or a single poster URL is still needed, finish an add **only in scratch** with synthetic watch details. Never send those details to a target. Inspect scratch `films.csv` for ID, title, year/director and `posterPath`, then run `build`. The generated HTML supplies the exact image URL in its grid (currently TMDB's `w154` base plus the cached path). Download that CLI-generated URL; do not invent an image-list choice or query TMDB yourself. When there is no poster, explain the generated title-card fallback; no poster selection is possible.
4. Show local images and collect content decisions. Once decided, retain a small task record of each exact ID/title and selected poster **path**, plus per-site watch details. Temporary filenames/number labels are not durable poster identities.
5. Finish or terminate scratch processes and remove only scratch files created for this task when no longer needed. Retain review images until the user's decision is complete. Never publish scratch contents or copy synthetic watch rows into targets.

For normal target adds with multiple posters, recheck that the approved path is still offered and choose its current number. With a single/no prompt, verify the resulting cached path; if it differs from the accepted preview, do not silently substitute it. A scoped metadata correction to the reviewed CLI-derived path is possible after the add, but requires checking the cached change's effect on existing watches.

## Watch corrections, reordering, and poster-only edits

There is no targeted update/reorder/poster-only command. Do not run bulk `enrich` on a live log for a single correction: it may process many entries and save incrementally. Do not append then remove a dummy watch in a live site.

After preflight and user decisions, edit only the requested CSV rows/fields using CSV-aware tooling. Resolve a watch-specific correction by ID plus watch details and its occurrence in the baseline; ask if rewatches remain indistinguishable. Poster-only changes need the exact ID, not an individual watch occurrence. Use the disposable lookup procedure when metadata or a new poster is needed, then set only the selected existing ID's `posterPath` to the reviewed CLI-derived path. Keep other metadata fields intact. Changing watch identity may require adding the CLI-verified metadata record for the new ID; leave unrelated cached records alone.

Preserve the CSV header, optional columns, quoting, and unaffected rows/order. The current CLI CSV writer has limited escaping support (for example commas in locations or embedded quotes in values). Inspect serialized output against intended field values; do not claim arbitrary CSV content is supported. If required values cannot round-trip safely through the installed CLI, stop the affected write and report the limitation rather than corrupting the log.

For a same-day correction/insertion, keep existing watches' relative order unless the user explicitly changes it. Verify the full same-day sequence in CSV and browser. Recalculate and build after scoped corrections, just as after adds.
