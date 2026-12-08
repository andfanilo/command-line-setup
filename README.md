# Command Line Config

Modern CLI setup protocols for my development machines. Both use the same core stack: **Starship + Neovim + fzf + ripgrep + fd + zoxide + eza + bat + delta**.

## Protocols

- **[WINDOWS.md](WINDOWS.md)**: Windows 11 + Windows Terminal Preview + PowerShell 7 + Scoop
- **[UBUNTU.md](UBUNTU.md)**: Ubuntu 24.04 LTS + Zsh + Homebrew + tmux

The protocols install the tools. The config files themselves live in `home/` and [chezmoi](https://www.chezmoi.io/) copies them into place.

## Managed config files

chezmoi copies each file in `home/` to the same path under your home directory. `dot_` in a source name becomes `.` in the target name. Files outside `home/`, like this README, stay in the repository.

| Source in `home/` | Target | OS |
|---|---|---|
| `dot_config/starship.toml` | `~/.config/starship.toml` | both |
| `dot_config/git/config` | `~/.config/git/config` (delta and `lg` aliases) | both |
| `dot_claude/CLAUDE.md` | `~/.claude/CLAUDE.md` | both |
| `dot_claude/skills/` | `~/.claude/skills/` | both |
| `dot_claude/modify_settings.json` | sets five keys in `~/.claude/settings.json` | both |
| `dot_codex/AGENTS.md.tmpl` | `~/.codex/AGENTS.md`, built from `dot_claude/CLAUDE.md` with the skill path changed | both |
| `dot_codex/skills/symlink_<name>.tmpl` | `~/.codex/skills/<name>`, a symlink to `~/.claude/skills/<name>` | both |
| `dot_codex/modify_config.toml` | sets three keys in `~/.codex/config.toml` | both |
| `dot_gemini/config/GEMINI.md.tmpl` | `~/.gemini/config/GEMINI.md`, built from `dot_claude/CLAUDE.md` | both |
| `dot_gemini/config/skills.json.tmpl` | `~/.gemini/config/skills.json`, points Antigravity at `~/.claude/skills/` | both |
| `dot_config/powershell/profile.ps1` | `~/.config/powershell/profile.ps1` | Windows |
| `dot_config/zsh/custom.zsh` | `~/.config/zsh/custom.zsh` | Linux |
| `dot_tmux.conf` | `~/.tmux.conf` | Linux |

Some files stay machine-specific on purpose:

- `~/.gitconfig` keeps `[user]`, because the identity differs per machine. Git reads it and `~/.config/git/config` together.
- `$PROFILE` and `~/.zshrc` only load the managed shell file. A `run_once_` script adds the loader line. OneDrive can move `$PROFILE`, and zsh writes its own defaults into `~/.zshrc`, so chezmoi doesn't own either file.
- `~/.claude/settings.json` keeps everything except the five keys in `modify_settings.json`. herdr writes a hook into this file on each machine.
- `~/.codex/config.toml` keeps everything except `approval_policy`, `approvals_reviewer`, and `sandbox_mode`. Codex writes project trust levels and hook hashes into this file on each machine. chezmoi rewrites the file in its own key order.
- `~/.codex/hooks.json` comes from herdr.
- Windows Terminal settings hold per-machine profiles such as SSH hosts, so [WINDOWS.md](WINDOWS.md) keeps them as manual steps.
- `~/.claude/skills/synced/` comes from the claude.ai account.

chezmoi touches only the files it manages. It never deletes other files in `~/.claude/skills/` or `~/.config/`.

## Set up a new machine

The chezmoi commands are the same on Windows and Linux. Only the install command and the clone path differ:

| | Windows | Linux |
|---|---|---|
| Install | `scoop install chezmoi` | `brew install chezmoi` |
| Clone path | `C:\workspace\command-line-setup` | `~/workspace/command-line-setup` |

[WINDOWS.md](WINDOWS.md) and [UBUNTU.md](UBUNTU.md) stay separate because the package managers and shells differ. The OS-specific config sits in `.chezmoiignore` and in the `run_once_` scripts, and both check `.chezmoi.os`.

1. Follow the protocol for your OS up to the step that applies the dotfiles.
2. Clone the repository and write the chezmoi config. Replace `<path>` with the clone path for your OS:

   ```sh
   chezmoi init --source <path> https://github.com/andfanilo/command-line-setup.git
   git -C <path> config user.email contact@andfanilo.com
   ```

3. Read what chezmoi will change, then apply it:

   ```sh
   chezmoi diff
   chezmoi apply
   ```

   If a file already exists with different content, `chezmoi apply` asks before it overwrites the file.

4. If you pasted an older profile into `$PROFILE` or `~/.zshrc`, delete that block. Keep the loader line that chezmoi added.

Once Claude Code is installed, you can ask it to do the setup:

```text
Set up my dotfiles on this machine. Follow "Set up a new machine" in
https://github.com/andfanilo/command-line-setup/blob/main/README.md for this OS.
Show me the output of `chezmoi diff` and wait for my OK before you run `chezmoi apply`.
```

## Pull changes from another machine

```sh
chezmoi git -- pull --ff-only
chezmoi diff
chezmoi apply
```

`chezmoi update` pulls and applies in one step, so it skips the review.

```text
Pull my dotfiles with chezmoi. Show me `chezmoi diff` and wait for my OK before you apply.
```

## Push a change from this machine

For a plain file, such as a skill, `CLAUDE.md`, or `starship.toml`, you can edit the target and copy the edit back with `chezmoi re-add`:

```sh
chezmoi re-add
chezmoi git -- diff
chezmoi git -- commit -am "Update grilling skill"
chezmoi git -- push
```

`chezmoi re-add` ignores templates and `modify_` files. To change `modify_settings.json`, `.chezmoiignore`, or a `run_once_` script, edit the source with `chezmoi edit <target>` or in the repository, then commit.

`modify_settings.json` sets `model`, `theme`, `tui`, `autoUpdatesChannel`, and `agentPushNotifEnabled` on every apply. If you change one of these settings with `/model` or `/config`, the next apply resets it. Make lasting changes in the template.

To track a new file, such as a new skill, run `chezmoi add ~/.claude/skills/<name>`. To give Codex the new skill too, copy any `home/dot_codex/skills/symlink_*.tmpl` file to `symlink_<name>.tmpl` and change the skill name inside it.

On Windows, the Codex skill symlinks need Developer Mode (Settings > System > Advanced > For developers), or `chezmoi apply` must run as administrator.

```text
I changed my dotfiles on this machine. Run `chezmoi status` and `chezmoi re-add`,
show me the diff in the chezmoi source repository, then commit and push.
```

## Remove a file from every machine

1. Run `chezmoi forget <target>` to delete the file from the repository, for example `chezmoi forget ~/.claude/skills/<name>`.
2. Add the target path to `home/.chezmoiremove`, for example `.claude/skills/<name>`.
3. Commit and push.

On each other machine, `chezmoi apply` deletes the target.

## Update the third-party skills

Most skills in `home/dot_claude/skills/` are copies from other repositories. [`skills-upstream.json`](skills-upstream.json) records where each one comes from, the upstream commit it was last reviewed against, and its status:

- `tracked`: the copy equals upstream at that commit. `pull` replaces it with upstream's latest version.
- `patched`: small local edits, listed in `note`. Merge upstream changes by hand, then run `mark`.
- `fork`: rewritten here. Read upstream changes for ideas, then run `mark`.
- `personal`: no upstream.

`drop_frontmatter` removes `disable-model-invocation` from upstream before every comparison, so Claude can load the principle skills on its own without that counting as a local edit.

[`scripts/skills.py`](scripts/skills.py) needs uv and git, and runs the same on Windows and Linux:

```sh
uv run scripts/skills.py status          # one line per skill
uv run scripts/skills.py diff <skill>    # upstream changes since review, then local copy vs upstream
uv run scripts/skills.py pull <skill>    # tracked skills only
uv run scripts/skills.py mark <skill>    # after merging a patched or forked skill by hand
uv run scripts/skills.py resolve --write # find the upstream commit of a new, unreviewed copy
chezmoi apply ~/.claude/skills           # install the result
```

### Prompts

Paste one of these into Claude Code, started in this repository.

**Check for upstream changes without changing anything:**

```text
Run `uv run scripts/skills.py status` in this chezmoi source repository. For
each skill with upstream changes since review, run `diff` and tell me in one or
two lines what upstream changed and what my copy would lose or gain. Don't
change any files.
```

**Update every third-party skill:**

```text
Update my third-party skills. In this chezmoi source repository, run
`uv run scripts/skills.py status`. For each skill with upstream changes since
review, run `diff` and tell me in one or two lines what upstream changed and
what my copy would lose or gain. Then:
- tracked: `pull` it, unless the change drops something I rely on; ask me then.
- patched: merge upstream by hand, keep the edits in its `note`, then `mark` it.
- fork: propose the upstream ideas worth taking, merge the ones I accept, then
  `mark` it.
Check that no skill links to a skill that isn't in home/dot_claude/skills/.
Run `chezmoi apply ~/.claude/skills` (only that path).
Show me `git diff --stat` and a summary per skill, and commit and push when I
agree.
```

**Add a skill, from a known source or a new reference repository:**

```text
Add the skill <name> from <GitHub URL of the skill folder> to this chezmoi
source repository. If its repository isn't under `sources` in
skills-upstream.json, add it, and add its license and copyright line to
THIRD_PARTY_NOTICES.md. Add the skill under `skills` with status `tracked`,
`drop_frontmatter` set if it has `disable-model-invocation`, and no
`reviewed`, then run `uv run scripts/skills.py pull <name>`. Give Codex and pi
the skill: copy a `symlink_*.tmpl` in home/dot_codex/skills/ and in
home/private_dot_pi/private_agent/skills/ to `symlink_<name>.tmpl`. Point out
any link in the skill to a skill I don't have. Ask me whether it needs a row in
home/dot_claude/CLAUDE.md. Run `chezmoi apply`, show me the diff, and commit
and push when I agree.
```

**Record a local edit to a third-party skill:**

```text
I edited the skill <name> in this chezmoi source repository. Run
`uv run scripts/skills.py diff <name>` and summarize my edits against upstream.
Set its status in skills-upstream.json to `patched` (small edits) or `fork`
(a rewrite), ask me which if unclear, and write a one-line `note` listing the
edits so the next update keeps them. Show me the diff, and commit and push when
I agree.
```

