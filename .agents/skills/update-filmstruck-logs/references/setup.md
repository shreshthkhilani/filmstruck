# Local setup and installation

This skill is instructions plus a launcher, not a new Filmstruck configuration format. It supports one site or multiple independent sites. No routing or publishing preferences are built in. The CLI still reads only its own `filmstruck.json` settings.

## Make the skill available

The source checkout exposes `.agents/skills/update-filmstruck-logs/` to agents working in that checkout. To use it from site repositories, copy this **entire folder**, including scripts, references, and `agents/`, into your agent's user skill directory or the desired repository's `.agents/skills/`. For Codex, the user directory is `${CODEX_HOME:-$HOME/.codex}/skills/`. Use `$update-filmstruck-logs` or an ordinary film-log request. Automatic discovery remains enabled.

Inspect the destination first. If a personal skill with this name already exists, preserve it; compare and adapt a separate copy deliberately, or use this source skill by path. Do not overwrite a working personal workflow during installation. A future checkout/merge containing this folder can also collide with an untracked local folder of the same name; move or back up that local customization before adopting the upstream version.

Install Filmstruck using the main README's installation instructions. The current CLI targets .NET 9. Set `TMDB_API_KEY` in the agent process environment for linked-film lookup; never store credentials in this skill, setup notes, or committed files. Offline `--no-tmdb` adds, calculation, and builds do not need a key. Update older CLIs before writing metadata with optional columns they cannot preserve; `runtimeMinutes` was introduced in 1.6.0.

The launcher uses `filmstruck` on `PATH`, or `FILMSTRUCK_BIN` pointing to **one executable**, including a path with spaces. It preserves arguments, working directory, terminal settings, and environment. It does not source `.zshrc`, assume a shell, install tools, or select a site. Configure the launching app's environment explicitly. For source execution, make your own executable wrapper for `dotnet run --project ... -- "$@"`; do not put a command string with arguments in `FILMSTRUCK_BIN`.

## Record preferences once

Keep setup in session instructions or a user-owned local file such as `.filmstruck-workflow.md`; tell the agent its location. It is read as instructions, not executed or auto-discovered by the CLI. Keep private paths and companion information out of the public source repository. If saving setup inside a checkout, explicitly arrange local exclusion (for example `.git/info/exclude`) or use a private location. This skill does not change Git excludes automatically.

Record only the settings needed for your workflow:

| Setting | What to specify | If absent |
| --- | --- | --- |
| Sites | Alias and filesystem root for every site | Ask which site/root before writes |
| Routing | Explicit labels or rules mapping a request to one or more aliases | Ask; pronouns and relationships carry no built-in meaning |
| Timezone | User's IANA timezone for relative dates | Use explicit session timezone; otherwise ask before resolving relative dates |
| Companions | Omitted site owners, canonical spellings/aliases, rules for additional people, when an empty list is established | Preserve supplied names; ask about missing companions |
| CLI | `PATH` or executable path for `FILMSTRUCK_BIN` | Use `filmstruck` on `PATH`; fail clearly if missing |
| Previews | Per-site loopback URL/port or automatic free ports, whether to keep new servers alive | Allocate free ports on loopback; close task servers afterward |
| Git | Local only, commit only, topic branch + PR, or explicitly authorized direct push; remote, base/target branch, branch naming, generated-file policy, commit style | Local edits and QA only |
| Deployment | Whether an authorized push deploys, and which destination is allowed | Do not publish without authorization |

Saved Git preferences must be the user's explicit standing authorization, not examples silently adopted by an agent. Current session instructions override saved defaults. Content questions such as exact film, poster, or sequence still apply under standing publishing permission.

### Single-site example

Replace bracketed values with your own values; this example grants no publishing permission.

```text
Site alias: primary
Root: [chosen site checkout]
Route requests to primary unless I explicitly name a different destination.
Timezone: [my IANA timezone]
Companions: omit the site owner; use names I supply for other attendees.
Ask if attendees are missing; do not assume solo viewing.
Preview: choose a free loopback port; stop the server when done.
Git: local edits and QA only; leave the diff for me.
```

### Multiple-site example

The labels below are user-defined examples, not repository names or relationship rules.

```text
Sites:
  primary -> [first site checkout]
  group -> [second site checkout]
Routing:
  "primary only" -> primary
  "group and primary" -> group, primary
  Otherwise ask which aliases to update; "we" alone is ambiguous.
Companions:
  primary: omit [owner]; include other named attendees.
  group: omit [members represented by that site]; include additional attendees.
  Canonical spellings: [optional user-specified alias -> canonical name map].
Timezone: [my IANA timezone]
Preview: one free loopback port per site; reuse only a verified matching server.
Git: local edits and QA only until I explicitly authorize another action.
```

To opt into Git work, explicitly replace the Git policy, for example: “After poster/detail decisions and QA, create a topic branch using [prefix], commit only requested changes, push to [remote], and open a PR against [base branch]. Do not merge.” Alternatively authorize commit only, or direct push to a named remote/branch when that is your intended deployment workflow. Do not assume the remote is named `origin` or the target branch is `main`.

## Compatibility and validation

Read [cli-notes.md](cli-notes.md) for supported commands and scratch lookup. A site's root must currently contain a `.git` **directory**: ordinary clones work, linked worktrees and bare repositories do not. An ordinary separate clone is the isolation option for site writes. Building the CLI source itself in a worktree is fine.

This skill does not add CLI dry-run, poster export, poster-path selection, targeted edit, or routing flags. Preview servers require a local static HTTP server (for example Python 3); full QA requires browser tools with image inspection. If those capabilities are missing, keep the changes local and report what remains.

From the source checkout, `make skill-test` builds the CLI and runs standard-library Python tests for launcher behavior and sequential scratch-site adds/calculation/build. `make test` runs the existing CLI suite. The skill-creator `quick_validate.py` can additionally check skill frontmatter and scaffolding when available in the authoring environment. These checks do not replace user poster review or browser QA on real log updates.
