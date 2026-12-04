# skill-installer Specification

## Purpose
`install.py` at the repository root is a stdlib-only Python 3.9+ installer. It takes the stage-nested catalogue (`skills/<stage>/<skill>/`) and puts each skill into the flat skills folder of Claude Code, OpenAI Codex, GitHub Copilot or Cursor. It records what it installed in a manifest, so a later run can upgrade or remove exactly those folders. It runs from a local clone or, with `--ref`, downloads the catalogue from GitHub, for example when the script is piped into `python3 -`.

## Requirements
### Requirement: Agent selection
The installer SHALL require `--agent` and SHALL accept one of `claude`, `codex`, `copilot` or `cursor`, a comma-separated list of them, or `all`, which expands to all four agents in that order. Before validation it SHALL map the aliases `claude-code` to `claude`, `openai-codex` to `codex`, and `github-copilot` and `vscode` to `copilot`. Any other name SHALL end the run with an argparse usage error (exit code 2) that lists the valid choices. The run SHALL handle each selected agent in turn, using the same skill selection for all of them.

#### Scenario: Comma list with an alias
- **WHEN** the user runs `python3 install.py --agent claude,vscode --skills glossary --dry-run`
- **THEN** the output contains a `[claude]` section for `.claude/skills` and a `[copilot]` section for `.github/skills`, and each lists the same skills

#### Scenario: All agents
- **WHEN** the user passes `--agent all`
- **THEN** the run installs for claude, codex, copilot and cursor

#### Scenario: Unknown agent
- **WHEN** the user passes `--agent foo`
- **THEN** the installer prints `unknown agent(s): foo; choose from claude, codex, copilot, cursor or all` and exits with code 2 without touching the filesystem

### Requirement: Target folder per agent and scope
The installer SHALL find each agent's target folder from `--scope`, which is `project` (the default) or `user`. Project scope SHALL resolve under `--project`, which defaults to the current directory. User scope SHALL resolve under the user's home directory. The folders SHALL be:

| Agent | Project scope | User scope |
| --- | --- | --- |
| claude | `<project>/.claude/skills` | `~/.claude/skills` |
| codex | `<project>/.agents/skills` | `~/.agents/skills` |
| copilot | `<project>/.github/skills` | `~/.copilot/skills` |
| cursor | `<project>/.cursor/skills` | `~/.cursor/skills` |

Each target folder SHALL be resolved to an absolute path and created with its parents unless the run is a dry run.

#### Scenario: Default project scope
- **WHEN** the user runs `python3 install.py --agent copilot --project /repo`
- **THEN** the skills are installed into `/repo/.github/skills`

#### Scenario: User scope for Copilot
- **WHEN** the user runs `python3 install.py --agent copilot --scope user`
- **THEN** the skills are installed into `~/.copilot/skills`

### Requirement: Explicit target override
When `--target <dir>` is given, the installer SHALL install into that exact directory (with `~` expanded, resolved to an absolute path) and SHALL ignore the agent and scope defaults. `--target` combined with more than one agent SHALL end the run with the usage error `--target works with a single --agent` (exit code 2). `--target` SHALL also apply to `--uninstall`.

#### Scenario: Custom directory
- **WHEN** the user runs `python3 install.py --agent claude --target ./custom --skills glossary --no-primitives`
- **THEN** `glossary` is installed into `./custom/glossary`, and the manifest is written to `./custom`

#### Scenario: Target with several agents
- **WHEN** the user passes `--agent all --target ./x`
- **THEN** the installer exits with code 2 and the message `--target works with a single --agent`

### Requirement: Catalogue source and discovery
Without `--ref`, the installer SHALL use the directory that contains `install.py` as the source, but only if that directory has a `skills/` subfolder. Otherwise, for example when the script comes in on stdin with no `__file__`, it SHALL end the run with the usage error `not running from a clone; pass --ref main to download the catalogue` (exit code 2). With `--ref <ref>`, the installer SHALL download `https://codeload.github.com/renzrollon/hairspring/tar.gz/<ref>` into a temporary directory and delete that directory when the run ends. Before extracting, it SHALL reject any archive member whose resolved path falls outside that directory. It SHALL use the `data` extraction filter where the Python version has one. It SHALL require exactly one top-level directory in the archive. The installer SHALL discover skills as `skills/*/*/SKILL.md`, sorted by path. From each file's frontmatter it SHALL read the first `name`, `stage`, `invocation`, `priority` and `version` values, wherever they are indented. If `name` is missing, it SHALL use the folder name. If no skill is found, the run SHALL end with `error: no skills found under <source>/skills` (exit code 1). How the installer handles network or HTTP failures during the download, such as an unknown ref, is undetermined: the code does not catch them, so they surface as an uncaught Python exception.

#### Scenario: Piped install without a ref
- **WHEN** the user runs `curl ... install.py | python3 - --agent claude` without `--ref`
- **THEN** the installer exits with code 2 and tells the user to pass `--ref main`

#### Scenario: Remote install
- **WHEN** the user runs `python3 - --agent claude --ref main` with the script on stdin
- **THEN** the installer prints `Downloading https://codeload.github.com/renzrollon/hairspring/tar.gz/main`, extracts the archive into a temporary directory and installs from the single root folder in it

#### Scenario: Unsafe archive member
- **WHEN** the downloaded archive has a member whose path resolves outside the temporary directory
- **THEN** the installer exits with `error: unsafe path in archive: <member>` and extracts nothing

### Requirement: Skill selection filters
The installer SHALL install every discovered skill by default and SHALL narrow the selection with these filters, applied in order and intersected:
- `--skills a,b` keeps the named skills. Any name that does not match a discovered skill SHALL end the run with `error: unknown skill(s): <names>` (exit code 1).
- `--priority P0|P1|P2` keeps skills at that priority or higher: P0 keeps P0, P1 keeps P0 and P1, P2 keeps P0 to P2.
- `--stage s1,s2` keeps skills whose `stage` is in the list.

Skills whose `invocation` is `primitive` SHALL pass both the `--priority` and the `--stage` filter.

#### Scenario: MVP subset
- **WHEN** the user runs `python3 install.py --agent claude --priority P0 --list`
- **THEN** the output lists the 12 P0 skills and the 3 primitives, 15 rows in all

#### Scenario: Stage filter keeps primitives
- **WHEN** the user passes `--stage validation`
- **THEN** the selection is the four validation-stage skills and `re-ids`, `re-interview` and `re-templates`

#### Scenario: Unknown skill name
- **WHEN** the user passes `--skills nope`
- **THEN** the installer prints `error: unknown skill(s): nope` and exits with code 1

### Requirement: Automatic primitives
When `--skills` is given and `--no-primitives` is not, the installer SHALL add every primitive skill (`re-ids`, `re-interview`, `re-templates`) that is not already selected. When `--no-primitives` is given, the installer SHALL remove every primitive from the selection, whatever other filters were used.

#### Scenario: Named skill pulls in primitives
- **WHEN** the user passes `--skills glossary`
- **THEN** the selection is `glossary`, `re-ids`, `re-interview` and `re-templates`

#### Scenario: Primitives suppressed
- **WHEN** the user passes `--skills glossary --no-primitives`
- **THEN** the selection is only `glossary`

### Requirement: Copy mode excludes evals by default
By default the installer SHALL copy each selected skill folder into `<target>/<name>`. The copy SHALL leave out every directory named `evals`, `__pycache__` or `.pytest_cache`, and every file ending in `.pyc`. With `--with-evals`, the installer SHALL copy the folder without any exclusions, so caches and `.pyc` files that exist in the source are copied too.

#### Scenario: Default copy has no evals
- **WHEN** the user runs `python3 install.py --agent all --project <tmp>`
- **THEN** each agent folder has `requirement-phrasing/SKILL.md` but no `requirement-phrasing/evals`

#### Scenario: Evals included on request
- **WHEN** the user adds `--with-evals`
- **THEN** each installed skill folder that has evals in the source also has an `evals/` folder

### Requirement: Link mode for contributors
With `--link`, the installer SHALL create a directory symlink from `<target>/<name>` to the skill folder in the source, instead of copying it. Because a symlink takes the whole folder, evals are included. `--link` combined with `--ref` SHALL end the run with the usage error `--link needs a local clone; drop --ref` (exit code 2). The behavior on platforms or accounts that cannot create symlinks, such as Windows without the needed privilege, is undetermined: the installer does not handle a symlink failure.

#### Scenario: Symlinked install
- **WHEN** a contributor runs `python3 install.py --agent claude --skills glossary --link` from a clone
- **THEN** `.claude/skills/glossary` is a symlink to `<clone>/skills/foundations/glossary`, the output line reads `link    glossary`, and the manifest records `"mode": "link"`

#### Scenario: Link with remote ref
- **WHEN** the user passes `--link --ref main`
- **THEN** the installer exits with code 2 before downloading anything

### Requirement: Manifest recording and upgrade
For each target folder, the installer SHALL keep a manifest at `<target>/.re-skills-manifest.json`. The manifest SHALL be JSON, written with sorted keys and an indent of 2. It SHALL hold an `installed` map from skill name to `{"version": <frontmatter version or "">, "mode": "copy"|"link"}`, and a `source` string: the absolute path of the local clone, or `renzrollon/hairspring@<ref>` when `--ref` is used. A manifest that is missing or is not valid JSON SHALL be treated as empty. When a skill folder already exists and its name is in the manifest, the installer SHALL delete it, install it again, update its manifest entry and print `update  <name>`. It SHALL do this without comparing versions. The installer SHALL only add or update entries. A skill that a later run no longer selects SHALL stay installed and stay in the manifest. A manifest that is valid JSON but has no `installed` key is not guarded against, so its behavior is undetermined.

#### Scenario: First install writes the manifest
- **WHEN** the user installs `requirement-phrasing` into an empty folder from a clone
- **THEN** `.re-skills-manifest.json` has `"requirement-phrasing": {"mode": "copy", "version": "0.1.0"}` and `"source": "<clone path>"`

#### Scenario: Re-run upgrades owned skills
- **WHEN** the installer runs again with the same selection into the same folder
- **THEN** each skill already in the manifest is replaced, and its line reads `update  <name>`

### Requirement: Protection of folders not installed by re-skills
When `<target>/<name>` already exists (as a folder, file or symlink) and the name is not in the manifest, the installer SHALL leave it untouched. It SHALL print `skip    <name> (exists and was not installed by re-skills; use --force)` and SHALL NOT add the name to the manifest. With `--force`, the installer SHALL delete the existing entry, install the skill and record it in the manifest. From then on the folder is treated as installed by re-skills, including by `--uninstall`.

#### Scenario: Same-named folder without force
- **WHEN** `.claude/skills/glossary` already exists, the manifest does not list it, and the user installs `glossary`
- **THEN** the folder is left as it was, the output line reads `skip    glossary (...; use --force)`, and the other selected skills are still installed

#### Scenario: Same-named folder with force
- **WHEN** the same install runs with `--force`
- **THEN** the existing folder is replaced by the re-skills copy, the output line reads `copy    glossary`, and `glossary` is added to the manifest

### Requirement: Uninstall removes only manifest entries
With `--uninstall`, the installer SHALL work without a catalogue source and SHALL take no notice of the selection filters. For each selected agent's target folder, it SHALL print `remove  <name>` and delete `<target>/<name>` for every name in the manifest's `installed` map. It SHALL then delete the manifest file. It SHALL NOT touch any other entry in the target folder, and it SHALL leave the target folder in place. When the manifest is missing or empty, it SHALL print `Nothing installed by re-skills in <target>` and exit with code 0.

#### Scenario: Foreign folders survive uninstall
- **WHEN** the target folder holds re-skills folders listed in the manifest and a user folder `mine`, and the user runs `--uninstall`
- **THEN** only the listed folders and the manifest are deleted, and `mine` is left

#### Scenario: Nothing to uninstall
- **WHEN** the user runs `--uninstall` on a folder that has no manifest
- **THEN** the installer prints `Nothing installed by re-skills in <target>` and exits with code 0

### Requirement: Listing the selection
With `--list`, the installer SHALL resolve the source (downloading it if `--ref` is given) and apply the selection filters. It SHALL print one line per selected skill with the name, stage, invocation and priority in fixed-width columns, and then exit with code 0 without installing anything. `--agent` SHALL still be required and validated. When `--list` and `--uninstall` are both given, `--uninstall` SHALL take precedence.

#### Scenario: Full listing
- **WHEN** the user runs `python3 install.py --agent claude --list` from a clone
- **THEN** 38 rows are printed (35 skills and 3 primitives), and no folder is created

### Requirement: Dry run
With `--dry-run`, the installer SHALL print the same per-agent header (with the suffix `  (dry run)` when installing), the same per-skill action lines and the same uninstall `remove` lines as a real run. It SHALL NOT create target folders, copy, link, delete files or write or delete the manifest. A dry run with `--ref` SHALL still download the archive.

#### Scenario: Dry run changes nothing
- **WHEN** the user runs `python3 install.py --agent claude,copilot --skills glossary --dry-run --project <empty dir>`
- **THEN** the output lists `copy` lines for both agents, and `<empty dir>` stays empty

### Requirement: Completion summary and exit codes
After a successful install, the installer SHALL print `Installed <N> skills. Next: run the re-setup skill once in your repo` and a hint to run `/re-setup` (Claude Code, Copilot, Cursor) or `$re-setup` (Codex), and SHALL exit with code 0. N SHALL be the number of selected skills. That count includes skills that were skipped and is also printed on a dry run. Argument errors SHALL exit with code 2, as raised by argparse `error`. Catalogue errors (unknown skill, no skills found, unsafe or unexpected archive) SHALL exit with code 1 and a message that starts with `error:`.

#### Scenario: Count includes skipped skills
- **WHEN** five skills are selected and one of them is skipped because a same-named folder exists
- **THEN** the summary still reads `Installed 5 skills.`, and the exit code is 0

#### Scenario: Unexpected archive layout
- **WHEN** a downloaded archive does not have exactly one top-level directory
- **THEN** the installer exits with code 1 and `error: unexpected archive layout`
