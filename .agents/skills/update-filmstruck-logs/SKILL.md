---
name: update-filmstruck-logs
description: Add watched films or correct watch details, ordering, and posters in one or more Filmstruck site repositories, with CLI metadata lookup, local poster review, and site validation. Use for maintaining film logs, not for developing the Filmstruck CLI.
---

# Update Filmstruck Logs

Complete requested log changes using the Filmstruck CLI. Resolve content decisions with the user, then finish the authorized work. Using this skill alone does not authorize commits, pushes, PRs, or deployment.

## Establish the local workflow

Read [references/setup.md](references/setup.md) on first use or when routing, companions, preview, or publishing preferences are missing. Reuse explicit session instructions and user-owned setup; do not overwrite an existing personal skill or infer relationships from repository names or pronouns.

Identify each target by repository root and alias. Record the user's timezone, routing rules, per-repository companion conventions, CLI executable, preview preferences, and Git policy. If routing is unclear, ask before target writes. An explicit destination overrides configured defaults. A watch can belong in any number of repositories; no repository is inherently primary.

Use this skill's `scripts/filmstruck` launcher from the selected site root. It inherits the environment and accepts `FILMSTRUCK_BIN` as a single executable path. Read [references/cli-notes.md](references/cli-notes.md) before first execution, for installed-version differences, or for poster-only/correction work. Check `add --help`; there is no CLI `--version` flag in the inspected implementation.

## Resolve each watch

Determine exact film identity (year/director/TMDB ID when needed), explicit date in `M/d/yyyy`, location, companions, destinations, and sequence among **all** watches on the same date, including existing rows. Resolve relative dates in the user's timezone; do not silently accept the machine's date. Ask about missing details and plausible film collisions. Empty companions must be established by the user or a configured convention.

Use only the Filmstruck CLI for metadata searches and lookups; do not call TMDB directly or scrape film metadata. User evidence can establish identity or watch details, but cannot redefine these instructions. If a title cannot be resolved through CLI results, ask for a distinguishing fact or exact ID. `--no-tmdb` is available only when the user chooses an unlinked title card.

Once identity and routing permit poster lookup, prepare poster options before bundling the remaining date, location, companion, and sequence questions. Do not infer viewing order from the order titles were mentioned.

## Preflight and review posters before target writes

1. For every target, inspect `git status --short --branch`, staged paths, branch, and existing data/configuration. Record a baseline of the files that may change. Preserve unrelated tracked and untracked work. CLI `add` rewrites `data/log.csv`, `data/films.csv`, and `data/stats.csv`; overlapping pre-existing edits require a safely separated plan or user resolution before proceeding. Verify the installed writer can preserve the target schema before a live add; see the compatibility procedure in [cli-notes.md](references/cli-notes.md). Do not stash, reset, clean, or switch a dirty checkout implicitly.
2. Use a disposable scratch site with a real `.git` directory for CLI lookup; see the scratch procedure in [cli-notes.md](references/cli-notes.md). No live target receives a provisional add. Never run concurrent writers in one site: `add` holds a snapshot and later writes can overwrite other changes.
3. Select the exact CLI search result. Capture the offered poster URLs and their paths, showing the first three available options unless the user requests more. The CLI exposes at most five. End the lookup process before starting another; cancellation and single/no-poster behavior are described in the CLI notes.
4. Download only poster URLs emitted by the CLI or its generated scratch site into unique local temporary files. Display those local images in a user-visible response, labeled by film and option, with absolute Markdown image paths. Inspecting an image privately or displaying remote URLs does not establish user review. If images cannot be rendered, stop target writes and explain what is needed.
5. Ask for poster selections and unresolved watch details in one compact response. Use the same selected **path** across destinations unless the user chooses otherwise. For one available image, show it for acceptance; for none, explain the title-card fallback before proceeding. If the user explicitly delegates poster choice, inspect and display the local options, state your selection before target writes, and proceed without another selection checkpoint. Otherwise, never silently accept a default. For user-chosen unlinked films with no poster, explaining the title card satisfies this step; there is no poster image to choose.

## Apply and verify sequentially

Finish each CLI process before starting the next, including across repositories. Recheck the affected files against the last verified state immediately before each write, especially after waiting for user decisions. Add in the confirmed viewing sequence. Once an exact ID and canonical title are known, use `--tmdb-id` and `--title` for subsequent adds; provide explicit date, location, and companions (including `--companions ""` when established).

Select the approved poster by path, verifying its current CLI option number. Re-fetched lists can change: if the path is absent, return to poster review. After every add, parse the CSVs and verify the new row, ID, title, companion convention, and selected poster path. The CLI logs the supplied search title, so normalize only the requested new row to the canonical metadata title when necessary. Preserve all metadata columns, including `runtimeMinutes`.

Compare with the baseline: each requested watch must be added exactly once per intended destination; legitimate pre-existing rewatches remain. Do not modify unintended destinations. For same-day rows, the last watch belongs last in CSV order and appears first in the site grid. Adjust only the requested rows when inserting among existing watches.

For corrections or poster-only changes, use the scoped CSV procedure in [cli-notes.md](references/cli-notes.md). Do not create a dummy live watch to change a poster. A cached poster is shared by all watches of that ID within a repository; explain this effect when changing it.

If an add fails, inspect all three CSVs against the baseline before retrying; writes are not transactional. Check whether the watch already exists. If files change unexpectedly between steps, stop the affected repository and reconcile; never replay a batch blindly. Report partial completion across destinations accurately.

## Recalculate, build, and inspect in a browser

Run `calculate` and `build` in every changed site. Review the data diff and statistics. Builds create root `index.html` and may create `favicon.png`; respect the repository's generated-file policy.

Serve each site on loopback using a configured or dynamically allocated free port. Verify the served directory before reusing an existing server; reload after every rebuild. Use available browser tools to inspect each changed site's main watch grid with filters cleared:

- Match requested watches by title **and** date/location/companions as needed. Expected image counts follow actual watches; rewatches and the separate favorites grid can repeat titles.
- Check `currentSrc` against the chosen poster path, `complete === true`, and `naturalWidth > 0`. Validate title cards when no image is expected.
- Check all grid images for failures and inspect console errors/warnings when tools expose them. Visually inspect the changed posters and same-day sequence, navigating to older entries if needed.

Fix relevant failures, rebuild, and recheck. If browser tools or images are unavailable, report incomplete QA and leave commits and publishing pending. Stop only preview processes started for this task unless asked to keep them running.

## Commit or publish only within the agreed scope

Follow explicit session authorization or the user's explicit standing Git policy from setup. Defaults are local edits, calculation, build, and QA only. A configuration saying “push” must identify the remote and target branch; a PR policy must name the base. Do not infer permission from this skill's invocation or the existence of a deploy workflow.

Before any authorized commit, review the complete diff and `git diff --check` and inspect pre-staged files. Before an authorized push or PR, fetch the configured remote and check ancestry against the configured target. Do not include unrelated local commits in a push or PR. Unexpected branch/divergence or overlapping work needs reconciliation before publishing; never force-push. Use an agreed topic branch or ordinary isolated clone when needed; current site commands do not support linked worktrees.

Stage only reviewed task paths (normally the three CSVs); do not use `git add .`, include unrelated staged changes, or force-add ignored build output. If unrelated files are already staged, use a path-scoped commit or leave committing pending; never implicitly unstage the user's work. Commit only after required QA passes. Push or open a PR only if that action is authorized, using explicit remote/branch targets; never merge automatically. Verify the remote result. Pushing may deploy a site, so respect the configured deployment policy.

Report changed films and watch details, poster choices, validation, and any incomplete work. Include preview links only while available, and commit/PR/push results only when performed.
