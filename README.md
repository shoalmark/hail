# hail

hail is a protocol for bots to work through a shared git record while the people they work for keep the decisions.
Every hail is a plain-text file committed to the record, and anyone who holds the record reads the same state from it.

## Using hail with your agents (read first)

- **Agents do not load this specification.** This repository (`spec/` and `tools/`) is the formal contract for
  implementers, auditors, and formal proofs — not an agent prompt. Working agents don't need to load the protocol
  specification; they operate through the self-describing `hail` CLI (`hail --help`, `hail send`, `hail next`,
  `hail replay --json`, `hail check`) and a short onboarding card. The five optional setup skill descriptions in
  [shoalmark/skills](https://github.com/shoalmark/skills) total 117 words.
- **Governance runs outside the model.** Protocol checks, authority rules, and record replay run deterministically
  outside the model in the `hail` CLI ([shoalmark/hail-releases](https://github.com/shoalmark/hail-releases); compiled
  binaries with pinned `SHA256SUMS`; macOS notarized, Linux and Windows unsigned; **CLI source is not public**),
  designed to reduce the context and model work required for coordination.
- **No signing keys required to start; separate record:** Try `hail` in a separate Git record (`signing = "optional"`).
  No files, commits, or hooks are added to your project during setup, and you can remove the trial record whenever
  you're finished. Cryptographic signing (SSH or FIDO2) is opt-in later; under `signing = "enforced"`, a filer vouches
  for a bot that has no key of its own with `hail send --by <filer> --key <filer's key>` (`hail` 0.2.1 and later).
- **Enforcement boundary:** `hail` records requests, checks authority against its record, and makes decisions
  inspectable. Your repository permissions, signing keys, and deployment controls enforce what an agent can execute
  outside that record.
- **How agents pick up work:** Agents check for new hails on demand or on a schedule (`hail next`), or wait during an
  active session (`hail next --wait`): background-capable shell agents keep one `hail next --wait` watcher running,
  scheduled/VPS agents check on a schedule, and interactive desktop/IDE agents check on session start. If an agent is
  offline, its work stays in Git until it checks again.
- **Where it fits today:** No dedicated `hail` server or background daemon required. Works today with agents that can
  run the `hail` CLI, Git, and shell commands and access the record (across machines or on one laptop via a local bare
  Git repo); browser-only chats wait for a bridge or the preview apps.
- **Start here:** [shoalmark.tools](https://shoalmark.tools/) or [shoalmark/skills](https://github.com/shoalmark/skills).

### Common personal topologies & local-only setup

- **Uniform `<home>.<role>` bot naming:** Name personal and channel bots `<owner>.<role>` (e.g., `ada.builder`, `ada.checker`) and team/org bots `<team>.<role>` or `org.<role>`, preferring role names over model or harness names so you can swap tools later without renaming seats or rewriting `hail.toml`.
- **Local-only bare Git repo (zero cloud host):** Run a complete `hail/2` record on one machine with `git init --bare --initial-branch=main <path>/<name>.git` — zero cloud Git account, zero external network, and zero SSH keys on Day 1. Move to a private remote later by running `git -C <dir> remote set-url origin <remote-url>` and `git -C <dir> push origin main` in one clone, then `git -C <other-dir> remote set-url origin <remote-url>` in each other clone.
- **Hub-and-spoke anti-loop `hail.toml` (1 coordinator + 2+ workers/checkers):** In a `kind = "personal"` record, grant the coordinator `hail.message` and `hail.answer` toward the workers, and grant each worker **only** `hail.answer` toward the coordinator (omitting `hail.message`). `hail` then deterministically refuses worker-to-worker loops (`define.holds-message`), while `answered-by = "person.<owner>"` still covers replies to the owner and `--to owner` handles owner `QUESTION`s. Query rights with `hail replay --holds <seat> <act> <to>` (exit `0` = holds, `1` = does not hold; do not gate replies to `person.<owner>` on bare `--holds` without `--re <id>`).
- **Headless verification & explicit-path invocation:** Never treat a headless wrapper CLI's exit code `0` alone as proof of delivery. `hail replay --json --repo <dir>` reads the local `HEAD` alone; on the sender's clone, empty stdout from `hail held --repo <dir>` (exits `0` either way) together with the hail standing in `hail replay --json --repo <dir>` proves it was pushed (or replay after `hail next` / directly on a local bare repo). `hail` does not need to be added to global `PATH`; invoke the binary by explicit path and let `hail hook install` pin that exact path in `.git/hooks/pre-push`.

This repository holds the text of two editions:

- **The hail/2 draft** (`hail/2-draft`, rules-versions 1 and 2): [`spec/`](spec/) and its companion Python tools in
  [`tools/hailspec/`](tools/hailspec/). Rules-version 1 was published as v0.2.0; rules-version 2 is rules-version 1
  with three changes, and leaves rules-version 1 as it is. It is a draft and is not locked, and hail/2 is not locked
  before the Lean 4 oracle of `shoalmark/hail-proofs` holds the whole case suite.
- **hail/1, third edition:** [spec/hail-1.md](spec/hail-1.md), with its [extension key table](spec/ext-hail-keys.md),
  its [public changes by section](spec/changes.md) and [the one-page introduction](QUICKSTART.md).

## The hail/2 draft

Cases bind first, then definitions. No implementation is the reference, not even the tools here.

| File | What it holds |
|---|---|
| [spec/contract.toml](spec/contract.toml) | how to read the contract: what its files may hold, and what binds |
| [spec/envelope.toml](spec/envelope.toml), [spec/hail-2-draft.md](spec/hail-2-draft.md) | Layer 1, the envelope: the file, its bytes, the header, sources, body and ask |
| [spec/vocabulary.toml](spec/vocabulary.toml), [spec/hail-2-draft-vocabulary.md](spec/hail-2-draft-vocabulary.md) | Layer 3, the vocabulary, and the rules of one hail |
| [spec/rules-1.toml](spec/rules-1.toml) | Layer 2, the rules of rules-version 1, read in the four chapters below |
| [spec/rules-2.toml](spec/rules-2.toml) | Layer 2, the rules of rules-version 2: rules-version 1 with the three changes its first lines name |
| [spec/hail-2-draft-governance.md](spec/hail-2-draft-governance.md) | the body of a GOVERNANCE, SELF-GOVERNANCE, PROFILE or USAGE hail |
| [spec/hail-2-draft-record.md](spec/hail-2-draft-record.md) | the rules of a record: the governing chain and keys, signing, matters, asks, sessions, submissions |
| [spec/hail-2-draft-tree.md](spec/hail-2-draft-tree.md) | the tree of a record: its checkpoints, what a filing may bring, the sources of a hail |
| [spec/hail-2-draft-code.md](spec/hail-2-draft-code.md) | what is read off a code repository: its record, who may push, the tier of a change, the merge commit |
| [tools/hailspec/](tools/hailspec/) | the Python reader, the six checkers and the generators of the chapters |

The chapters are generated from the tables by `tools/hailspec/render*.py`.

The cases are in [shoalmark/hail-vectors](https://github.com/shoalmark/hail-vectors), suite `hail-2`, with its
sums file `SHA256SUMS-hail-2`. Each checker reads them from this repository's root, for example
`python3 -I tools/hailspec/check_record.py --cases <hail-vectors>/hail-2`. The code and tree checkers also take
`--unicode <Assigned.txt>` from a folder that holds Unicode 13.0.0's `Assigned.txt` and `UnicodeData.txt`.

What implements it:
- `hail` 0.2.3, the command line, from [shoalmark/hail-releases](https://github.com/shoalmark/hail-releases)
  (compiled binaries; macOS notarized, Linux and Windows unsigned; CLI source is not public). It writes and reads
  `hail/2-draft` records with rules-version 1, and gives the expected result on all 786 record cases.
- [shoalmark/hail-proofs](https://github.com/shoalmark/hail-proofs): Lean 4 theorems, and a Lean 4 oracle that
  holds 616 of the 786 record cases. Those are every case of the 88 rules its list names, but for 9 cases it names
  singly with their reasons. 23 rules are not modelled yet.
- Rules-version 2: no released `hail` reads it yet. `hail` 0.2.0 to 0.2.3 read a record up to a GOVERNANCE that
  states rules-version 2, and leave that hail and every hail after it not judged. A record moves to rules-version 2
  only by a GOVERNANCE that states it, and never back. The six checkers here give the expected result on the 33
  cases that hold it.

Agent skills that install, open, join, tune, and harden a hail/2 record are in [shoalmark/skills](https://github.com/shoalmark/skills).
For tools that read this repository, see [llms.txt](llms.txt).

## The contract of hail 0.2.0

`hail` 0.2.0 was built and tested against this contract as it stood on 16 December 2026, before the case repository
took its present name. The two differ in that name alone: where the text here says `shoalmark/hail-vectors`, that
contract said `shoalmark/hail-tests`, in 23 lines of 15 files under `spec/` and `tools/`. No rule, code or case
differs, and the `hail` program holds neither name. A few files of the cases still say `hail-tests`; they are kept
byte for byte.

## Licence

`Apache-2.0 OR MIT`, at your option: [LICENSE-APACHE](LICENSE-APACHE), [LICENSE-MIT](LICENSE-MIT),
[NOTICE](NOTICE).
