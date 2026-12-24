# hail/2 draft, revision 5: the envelope

Generated from `spec/contract.toml` and `spec/envelope.toml` by `tools/hailspec/render.py`. Not edited by hand: a copy that differs from the generation is refused.

**Status.** Draft, not locked, not in force. This text holds Layer 1 alone. The vocabulary, the record rules and the duties of tools follow; until they do, revision 4 is the draft for them.

## How to read this

- **What binds, in this order:** cases, then definitions.
  - Cases: A case of the hail-vectors suite names the entry it holds and gives the expected result. Where a case and an entry disagree after the lock, the case binds.
  - Definitions: The text fields of entries, each stated once.
- **What never binds:** the reference reader, the checker, the generated text, any one implementation.
- **Cases:** `shoalmark/hail-vectors`, suite `hail-2`. Under each rule stand the cases that hold it.
- **Ids:** every rule has an id, such as `define.header`. Cases, codes and reviews name rules by id.
- **What a reader gives for one file** (`contract.toml`, `result`):
  - Verdict: refuse where a fault is given; otherwise not-judged where a cause is given; otherwise pass. A cause may stand beside faults; the verdict is then refuse.
  - Exit: 1 for refuse, 2 for not-judged, 0 for pass.
  - Count: A fault is a code at a location. A code is given once at a location, however often its rule is broken there. The same holds for a cause.
  - Order: Faults stand in the order of the lines their locations stand for, from the first line of the file to the last. Faults at one location stand in the order of the table of codes. Causes are ordered the same way. Notices stand in the order of the table of notices. Where an entry puts several locations at one line, it says which of them stands first.

| File | Layer | Changes | May name |
|---|---|---|---|
| `contract.toml` | 0 | with the envelope | — |
| `envelope.toml` | 1 | frozen at the lock by its hash | nothing outside itself |
| `vocabulary.toml` | 3 | grows only: no entry leaves and none changes | the envelope |
| `rules-1.toml` | 2 | one file for each rules-version; never edited after the lock | the envelope and the vocabulary |
| `rules-2.toml` | 2 | one file for each rules-version; never edited after the lock | the envelope and the vocabulary |
| `tools.toml` | live | with a tool release | any file |

## 1. The file and its first line

- **`form.plain`** First line `hail/2-draft`, closing line `end hail/2-draft`; at the lock `hail/2`. Read by: this file.
  - Why: The one form this file defines: header, sources, body, ask, then signature blocks.
  - Cases (2): `plain-information`, `plain-request`.
- **`form.named`** First line `hail/2-draft <word>`, closing line `end hail/2-draft <word>`; at the lock `hail/2 <word>`. Read by: the record rules. A reader that does not know the word gives `h-unknown-form`.
  - Why: Room for later forms. This file defines none of them.
  - Cases (3): `dispatch-named-form-not-read-further`, `first-line-named-form-no-line-feed`, `frame-named-form`.
- **`define.first-line`** The first line of a file is its bytes up to the first line feed, or all of its bytes where it holds no line feed. The first line of a hail file is an opening line; a closing line is none. A file that begins otherwise holds no hail. Code: `h-frame`.
  - Cases (5): `first-line-closing-line`, `first-line-no-hail-no-line-feed`, `first-line-other-edition-trailing-space`, `frame-empty-file`, `frame-leading-text`.
- **`define.dispatch`** A reader chooses how to read a file from its first line alone and never tries one reading after another. Where the first line names another edition, or a named form the reader does not know, the hail is not judged: the reader examines nothing after the first line, and nothing is acted on. Code: `h-unknown-form`.
  - Why: A file must mean one thing. Guessing lets a sender choose the reading.
  - Cases (5): `dispatch-other-edition-not-read-further`, `first-line-other-edition-no-line-feed`, `frame-locked-line`, `frame-other-edition`, `frame-other-edition-sealed`.
- **`define.file`** A plain hail file is one frame, from the first line through the closing line, followed at once by zero or more signature blocks. Nothing else stands in the file: no text before the frame, none after the last block, and no blank line before or between blocks. The first line that equals the closing line closes the frame. What follows the closing line is read block by block. A line that is the first line of a signature block, with a label in the place of <signature-label>, begins a block; the block runs through the next line that is its last line with the same label, or to the end of the file where none follows. A line that begins no block stands after the frame, with every line that follows it. Code: `h-frame`.
  - Cases (14): `after-frame-with-tab`, `armor-that-is-no-signature`, `frame-blank-line-at-end`, `frame-blank-line-before-block`, `frame-closing-line-in-body`, `frame-no-closing-line`, `frame-one-line-no-line-feed`, `frame-text-after-block`, `frame-two-hails`, `frame-unclosed-no-final-line-feed`, `signature-broken-then-text`, `signature-label-in-small-letters`, `signature-label-with-two-spaces`, `signature-without-a-label`.
- **`block.signature`** The line `-----BEGIN <signature-label> SIGNATURE-----`, one or more lines of the form `pattern.base64-line`, and the line `-----END <signature-label> SIGNATURE-----`. In the place of `<signature-label>` stands a text of the form `pattern.signature-label`, the same in both lines. Code: `h-signature-block`.
  - Why: A detached signature, armored. The envelope takes a block of any label; which labels a record takes, its rules say.
  - Cases (12): `signature-another-label`, `signature-begin-inside-block`, `signature-broken-then-complete`, `signature-empty`, `signature-last-line-of-another-label`, `signature-last-line-of-another-label-then-its-own`, `signature-line-not-base64`, `signature-two-blocks`, `signature-two-broken-blocks`, `signature-two-labels`, `signature-unclosed`, `signature-unclosed-holds-the-rest`.
- **`define.signed-bytes`** A signature block signs the bytes of the frame: from the first line through the closing line with its line feed.
  - Proven in the suite of `rules-1`, not here.
  - Why: Checking a signature needs keys, which the record rules hold.
  - Cases: none name this rule; see the rules that use it.
- **`define.whole-file-hash`** The hash of a hail file is SHA-256 over every byte of the file, the frame and the signature blocks after it, written as 64 lowercase hex characters.
  - Cases (1): `hash-of-whole-file`.

## 2. Bytes

- **`define.utf8`** A plain hail file is valid UTF-8, and so is the first line of every file. Code: `h-encoding`.
  - Cases (3): `encoding-not-utf8`, `file-not-utf8-and-unclosed`, `first-line-not-utf8`.
- **`charset.frame-text`** Barred: U+0000 to U+0009, U+000B to U+001F, U+007F to U+009F, U+2028 to U+202E, U+2066 to U+2069, U+FEFF. Holds for: every line of a plain hail file, from its first line to its last, and the first line of every file. Code: `h-control-character`.
  - Why: No character that can end a line, hide text or reorder it. The line feed alone ends a line.
  - Carried: Third edition: once a hail is in canonical form, no line of it holds a control character or a direction control (19 cases control-*). Revisions 3 and 4 had narrowed this to header and source lines.
  - Cases (25): `body-direction-marks`, `control-bom-at-start`, `control-c1-0085`, `control-cr-at-line-end`, `control-cr-in-body`, `control-cr-in-header`, `control-crlf-line-ends`, `control-del`, `control-direction-202a`, `control-direction-202b`, `control-direction-202c`, `control-direction-202d`, `control-direction-202e`, `control-direction-2066`, `control-direction-2067`, `control-direction-2068`, `control-direction-2069`, `control-escape`, `control-feff-in-body`, `control-in-signature-block`, `control-line-separator-2028`, `control-nul`, `control-paragraph-separator-2029`, `control-tab`, `control-tab-in-ask`.
- **`define.canonical`** Canonical form has three parts. One: the text is normalized to NFC as Unicode 13.0.0 defines it, a code point that Unicode 13.0.0 leaves unassigned passing through unchanged. Two: no line ends in a space (U+0020). Three: the last line of the file ends in a line feed. A plain hail file is held to all three; part three is checked where a closing line stands, and its fault stands at the location file. Of every other file the first line alone is held to canonical form, in parts one and two. Code: `h-canonical`.
  - Why: One hail has one sequence of bytes, so one hash and one signature.
  - Cases (12): `body-frame-line-trailing-spaces`, `body-non-ascii`, `body-unassigned-in-unicode-13`, `canonical-closing-line-no-line-feed`, `canonical-first-line-trailing-space`, `canonical-no-final-line-feed`, `canonical-not-nfc-in-body`, `canonical-not-nfc-in-header`, `canonical-not-nfc-in-marker`, `canonical-trailing-space`, `canonical-trailing-space-in-header`, `line-ends-in-no-break-space`.

## 3. The header

- **`define.header`** The sources line is the first line after the first line of the file that begins with sources and a colon. Every line between the first line and the sources line is a header line, and so is the sources line. A header line is a key, a colon, one space, and a value that is not empty and does not begin with a space. Keys, markers and frame lines are case-sensitive. A line that begins with a key and a colon is a line of that key under every rule of this file, also where the rest of it is malformed; a value that is malformed is not checked further. Where no sources line stands before the closing line, the key sources is missing, and nothing else between the first line and the closing line is checked. Code: `h-header`.
  - Cases (16): `body-line-like-a-key`, `header-frame-line`, `header-malformed-line-out-of-place`, `header-malformed-then-well-formed`, `header-no-space`, `header-two-spaces`, `header-value-empty`, `header-well-formed-then-malformed`, `header-word-without-colon`, `header-wrong-case-key`, `must-unknown-key-malformed`, `sources-empty`, `sources-line-in-body-only`, `sources-no-space`, `sources-two-spaces`, `value-with-parentheses`.
- **`define.order`** Header keys stand in the order of the slots. A key that is no envelope key stands in the slot *. Code: `h-envelope-order`.
  - Cases (3): `order-key-before-after`, `order-marker-before-re`, `order-matter-after-key`.
- **`define.required`** A key whose slot is required is present. Code: `h-key-missing`.
  - Cases (6): `missing-after`, `missing-re`, `missing-sources`, `missing-sources-malformed-header`, `missing-sources-then-text`, `missing-written-at`.
- **`define.repeat`** A key stands on one line, or, where its slot says adjoining, on lines that follow one another with no other line between them. A key that stands again otherwise is refused. This holds for every key, known or not. Where a key stands more often than it may, each of its lines is still checked by itself. Code: `h-key-twice`.
  - Why: A later version may add a key that repeats, with or without must-; a reader of today must then give the same answer as for any unknown key.
  - Cases (6): `header-key-apart`, `header-key-twice`, `id-twice-other-sender-then-malformed`, `key-adjoining-broken-by-other-line`, `key-unknown-repeated-adjoining`, `must-unknown-key-twice-apart`.
- **`define.none`** The keys re and after carry either the word none alone, or one reference on each line, no reference twice. Codes: `h-re` for the value of re; `h-after` for the value of after.
  - Cases (6): `after-none-beside-reference`, `after-two-references`, `order-re-before-time`, `re-none-beside-reference`, `re-same-reference-twice`, `re-two-references`.
- **`define.unknown-key`** A reader skips a key it does not know. Where such a key begins with must-, the hail is not judged. Code: `h-must-unknown`.
  - Why: Growth by addition: an old reader ignores what it may ignore and stops where it must understand.
  - Cases (3): `key-unknown-skipped`, `must-unknown-key`, `must-unknown-key-twice-adjoining`.

| # | Key | Required | Repeats | Value | Code | Cases |
|---|---|---|---|---|---|---|
| 1 | `id` | yes | no | `pattern.id` | `h-id` | 7 |
| 2 | `from` | yes | no | `pattern.from` | `h-address-form` | 2 |
| 3 | `to` | yes | no | `pattern.to` | `h-address-form` | 4 |
| 4 | `re` | yes | adjoining | `pattern.ref`, or `none` alone | `h-re` | 6 |
| 5 | `marker` | yes | no | `pattern.marker` | `h-marker` | 3 |
| 6 | `written-at` | yes | no | `pattern.timestamp` | `h-time` | 8 |
| 7 | `after` | yes | adjoining | `pattern.ref`, or `none` alone | `h-after` | 1 |
| 8 | `matter` | no | no | `pattern.matter-ref` | `h-matter` | 2 |
| 9 | `*` | no | adjoining | any text | - | 0 |
| 10 | `sources` | yes | no | `pattern.digit` | `h-source-count` | 3 |

## 4. Values

- **`define.id`** An id is the minute of writing in UTC, the sender's address and six random characters, joined by hyphens. The minute is a real time of the calendar, in an id and in every reference: a value that holds another does not fit its slot, and a source that holds another has no permitted form. The address of the id is the one in from, without the session. Each line of the key id whose value fits its slot is compared with the first line of the key from whose value fits its slot. Code: `h-id-sender`.
  - Cases (5): `from-person-with-session-and-id-of-another-sender`, `from-without-session-and-id-of-another-sender`, `id-minute-differs`, `id-sender-differs`, `order-id-sender-before-time`.
- **`define.calendar`** A real time of the calendar is a time of the Gregorian calendar, its rules applied to every year alike: year 0001 to 9999, month 01 to 12, a day that the month has in that year, hour 00 to 23, minute 00 to 59, second 00 to 59. No leap second is written.
  - Why: Two readers must agree on year 0000, on 29 February and on second 60.
  - Cases (2): `time-leap-day-2000`, `time-year-0001`.
- **`define.time`** written-at is a real time of the calendar to the second, with Z or a numeric offset; a value that holds another does not fit its slot. The hour of the offset is 00 to 23 and its minute 00 to 59. Code: `h-time-offset`.
  - Cases (6): `time-offset-colon`, `time-offset-compact`, `time-offset-compact-outside-a-day`, `time-offset-last-minute`, `time-offset-minute-60`, `time-offset-outside-a-day`.
- **`define.address`** A person's address is person.<name>. A bot's address is <home>.<bot>. In from, a bot's address is followed by one space and its session, and a person's address stands alone. In to stand addresses separated by a comma and a space, a bot's with or without a session, or one keyword alone. Code: `h-address-form`.
  - Cases (6): `from-person-with-an-overlong-session`, `from-person-with-session`, `from-without-session`, `to-keyword`, `to-person-with-session`, `to-two-addresses`.
- **`set.reserved-name`** `person`, `owner`, `host`, `hail`, `record`, `self`, `con`, `prn`, `aux`, `nul`, `com1`, `com2`, `com3`, `com4`, `com5`, `com6`, `com7`, `com8`, `com9`, `lpt1`, `lpt2`, `lpt3`, `lpt4`, `lpt5`, `lpt6`, `lpt7`, `lpt8`, `lpt9`. Code: `h-name-reserved`.
  - Why: The words of the protocol, and the names a Windows file system cannot store.
  - Cases: none name this rule; see the rules that use it.
- **`define.reserved`** No name in an address is a reserved name, wherever the address stands: in from, in to, and in every id. The scope of an address is a name too. The word person stands only as the first part of a person's address. Code: `h-name-reserved`.
  - Cases (7): `id-address-rules-without-from`, `name-reserved-device`, `name-reserved-home`, `name-reserved-in-hail-source`, `name-reserved-in-re`, `name-reserved-person`, `scope-reserved-word`.
- **`define.scope`** An address may carry a scope and a tilde at its front. The form is kept free: a reader that meets it, wherever the address stands, does not judge the hail. Code: `h-scope-unassigned`.
  - Cases (5): `scope-in-after`, `scope-in-hail-source`, `scope-in-matter`, `scope-in-re`, `scope-unassigned`.

A pattern is anchored at both ends. `<name>` stands for the pattern of that name.

| Pattern | Form | Fits | Does not fit |
|---|---|---|---|
| `pattern.key` | `[a-z](?:[a-z0-9-]*[a-z0-9])?` | `id`, `written-at`, `must-x`, `a1` | `From`, `-a`, `a-`, `1a`, `a_b`, (empty) |
| `pattern.form-word` | `[a-z]+(?:-[a-z]+)*` | `tombstone`, `two-words` | `Sealed`, `a1`, `-a`, (empty) |
| `pattern.name` | `[a-z0-9](?:[a-z0-9-]*[a-z0-9])?` | `a`, `rust`, `brand-comms`, `0a` | `-a`, `a-`, `A`, `a_b`, `a.b`, (empty) |
| `pattern.address` | `(?:<name>~)?(?:person\.<name>\|<name>\.<name>)` | `person.morgan`, `rust.planner`, `acme~rust.planner` | `morgan`, `rust.planner.x`, `person.`, `Rust.planner`, `rust planner` |
| `pattern.session` | `[A-Za-z0-9._-]+` | `s1`, `sess-alpha-01`, `8b91dba2` | (empty), `a b`, `a/b` |
| `pattern.from` | `<address>(?: <session>)?` | — | — |
| `pattern.keyword` | `[a-z]+(?:-[a-z]+)*` | — | — |
| `pattern.to` | `<keyword>\|<from>(?:, <from>)*` | `owner`, `rust.planner`, `rust.planner s1, person.morgan` | `owner, rust.planner`, `rust.planner,person.morgan`, `a builder` |
| `pattern.key6` | `[0-9a-hjkmnp-tv-z]{6}` | `a2b3c4`, `000000` | `a2b3cl`, `A2B3C4`, `a2b3c`, `a2b3c4d`, `a2b3ci`, `a2b3co`, `a2b3cu` |
| `pattern.id` | `[0-9]{8}T[0-9]{4}Z-<address>-<key6>` | `20261209T0900Z-person.morgan-a2b3c4`, `20261209T1100Z-rust.planner-s8t9v2` | `rust.planner-20261209T1100Z-s8t9v2`, `20261209T1100Z-rust.planner-001`, `20261209T1100-rust.planner-s8t9v2` |
| `pattern.sha256` | `[0-9a-f]{64}` | — | — |
| `pattern.ref` | `<id> <sha256>` | — | — |
| `pattern.matter-ref` | `(?:<sha256>/)?<ref>` | — | — |
| `pattern.marker` | `[A-Z](?:[ -]?[A-Z0-9])*` | `REQUEST`, `FORCED END`, `SELF-GOVERNANCE`, `X1` | `Request`, `stop`, `A  B`, `A-`, `1A`, (empty) |
| `pattern.timestamp` | `[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:Z\|[+-][0-9]{2}:?[0-9]{2})` | `2026-12-09T09:00:00Z`, `2026-12-09T10:00:00+01:00`, `2026-12-09T10:00:00+0100` | `2026-12-09T09:00Z`, `2026-12-09 09:00:00Z`, `2026-12-09T09:00:00.5Z`, `2026-12-09T09:00:00`, `yesterday` |
| `pattern.digit` | `[0-9]` | — | — |
| `pattern.opening-line` | `hail/[0-9]+(?:-draft)?(?: <form-word>)?` | `hail/2-draft`, `hail/1`, `hail/3 sealed`, `hail/2 tombstone`, `hail/12` | `end hail/2-draft`, `hail/`, `Hail/2`, `hail/1x`, `hail/2-draft  x`, ` hail/2` |
| `pattern.frame-line` | `(?:end )?<opening-line>` | `hail/2-draft`, `end hail/2-draft`, `hail/1`, `end hail/2 tombstone` | `hail/`, `end hail/1x`, `end  hail/2` |
| `pattern.signature-label` | `[A-Z0-9]+(?: [A-Z0-9]+)*` | `SSH`, `PQ`, `ML DSA 87`, `SSH SIGNATURE` | (empty), `ssh`, ` SSH`, `SSH `, `SSH  SIG`, `ML-DSA` |
| `pattern.armor-line` | `-----(?:BEGIN\|END) [A-Z0-9][A-Z0-9 ]*-----` | `-----BEGIN SSH SIGNATURE-----`, `-----END ML DSA 87 SIGNATURE-----`, `-----END AGE ENCRYPTED FILE-----` | `-----BEGIN SSH SIGNATURE----- follows`, `----BEGIN SSH SIGNATURE----`, `-----begin ssh signature-----` |
| `pattern.base64-line` | `[A-Za-z0-9+/]+={0,2}` | — | — |
| `pattern.repo-name` | `[a-z](?:[a-z0-9-]*[a-z0-9])?` | — | — |
| `pattern.segment` | `[A-Za-z0-9_-][A-Za-z0-9._-]*\|\.[A-Za-z0-9_-][A-Za-z0-9._-]*\|\.\.[A-Za-z0-9._-]+` | `a`, `a.txt`, `.gitignore`, `..a`, `...`, `a..b` | `.`, `..`, (empty), `a b`, `a/b` |
| `pattern.path` | `(?:<segment>)(?:/(?:<segment>))*` | `a.txt`, `scripts/board.py`, `docs/hail/org/example.coord-20261125T0806Z-1h9p6m.txt`, `.github/workflows/x.yml` | `/a`, `a/`, `a//b`, `a b`, (empty), `scripts/../board.py`, `./a` |
| `pattern.full-commit` | `[0-9a-f]{40}\|[0-9a-f]{64}` | — | — |
| `pattern.line-number` | `[1-9][0-9]*` | `1`, `10`, `4096` | `0`, `01`, (empty) |
| `pattern.label` | `[^ ]+` | `key`, `café` | `two words`, (empty) |

## 5. Sources and citations

- **`define.sources`** The value of the sources line is the count of the sources, one digit. The next lines, as many as the count says, are the sources, from [src#1] <value> to [src#<n>] <value>, in that order. Code: `h-source-label`.
  - Cases (6): `source-out-of-place-with-tab`, `sources-fewer-lines`, `sources-gap`, `sources-label-of-hail-1`, `sources-overrun-then-broken-block`, `sources-overrun-then-text`.
- **`define.source-value`** A source value has one of the forms of the list source. A git commit is written in full, as 40 or 64 lowercase hex characters. A whole file carries its sha256, and no other git form does. A file of a store of attachments is named by the word asset, the short name of the store and its path, with no commit, and carries its sha256. No repository and no store of a source bears a name of the set reserved-repo-name. A value that is the word asset, or begins with it and a colon or an at sign, is therefore one of three things: of the form asset, with a store of another name; that form without its sha256 and with nothing else amiss, which is the one fault of a missing sha256; or of no form, whatever else it holds or lacks. In a range the first line is not after the last. No part of a path is . or .. An id in a source follows every rule of an id. Codes: `h-source-form` for no permitted form; `h-source-commit` for no commit, or one not written in full; `h-source-hash-required` for a whole file, or a file of a store of attachments, without its sha256; `h-source-hash-form` for a sha256 on a form that takes none; `h-source-range-order` for a range whose first line is after its last.
  - Cases (55): `source-asset`, `source-asset-beside-a-file-of-the-same-name`, `source-asset-hash-in-upper-case`, `source-asset-malformed-hash`, `source-asset-of-any-kind`, `source-asset-path-dot-dot`, `source-asset-path-leading-slash`, `source-asset-path-with-a-colon`, `source-asset-store-alone`, `source-asset-store-in-upper-case`, `source-asset-store-named-asset`, `source-asset-store-named-asset-without-hash`, `source-asset-two-spaces`, `source-asset-with-a-commit`, `source-asset-with-a-commit-and-no-hash`, `source-asset-with-a-range`, `source-asset-without-a-store`, `source-asset-without-hash`, `source-asset-word-in-upper-case`, `source-branch`, `source-change-of-a-repository-named-asset`, `source-commit-of-a-repository-named-asset`, `source-commit-of-a-repository-named-asset-with-a-hash`, `source-commit-with-hash`, `source-every-form`, `source-file-of-a-repository-named-asset`, `source-file-of-a-repository-named-asset-without-commit`, `source-file-without-hash`, `source-hail-stamp-not-in-calendar`, `source-hail-without-hash`, `source-label-not-ascii`, `source-label-two-words`, `source-labeled-range-with-hash`, `source-legacy-form`, `source-malformed`, `source-malformed-escaping`, `source-malformed-hash`, `source-no-commit`, `source-path-dot-dot`, `source-path-dot-dot-without-hash`, `source-path-leading-slash`, `source-range-of-a-repository-named-asset`, `source-range-reversed`, `source-range-with-hash`, `source-range-zero`, `source-repository-named-asset-alone`, `source-repository-named-asset-with-a-short-commit`, `source-repository-named-hail`, `source-repository-named-hail-no-commit`, `source-repository-whose-name-begins-with-asset`, `source-repository-whose-name-begins-with-asset-alone`, `source-repository-whose-name-begins-with-asset-with-a-short-commit`, `source-short-commit`, `source-upper-case-commit`, `source-workbench`.
- **`set.reserved-repo-name`** `asset`. Code: `h-source-form`.
  - Why: The word that opens the source of an attachment. No repository and no store bears it, so that a value which begins with it names an attachment or nothing.
  - Cases: none name this rule; see the rules that use it.

| Form | Value | Names |
|---|---|---|
| hail | `hail:<ref>` | a hail of the same record |
| file | `<repo-name>:<path>@<full-commit> sha256 <sha256>` | one whole file at a commit |
| labeled-range | `<repo-name>:<path>@<full-commit>:<line-number>-<line-number> <label>` | lines of a file at a commit, with a word that stands on the first of them |
| range | `<repo-name>:<path>@<full-commit>:<line-number>-<line-number>` | lines of a file at a commit |
| file-change | `<repo-name>:<path>@<full-commit>\.\.<full-commit>` | the change of one file between two commits |
| change | `<repo-name>@<full-commit>\.\.<full-commit>` | the change between two commits |
| commit | `<repo-name>@<full-commit>` | one commit |
| asset | `asset:<repo-name>:<path> sha256 <sha256>` | one file of a store of attachments, by the hash of its bytes |

A value that fits no form is tried against these, in order; the first that fits gives the code, and a value none fits has `h-source-form`:

1. `hail:[0-9]{8}T[^@]*` gives `h-source-form`.
1. `asset:asset:[^\n]*` gives `h-source-form`.
1. `asset:<repo-name>:<path>` gives `h-source-hash-required`.
1. `asset(?:[:@][^\n]*)?` gives `h-source-form`.
1. `(?:<repo-name>:<path>@<full-commit>:<line-number>-<line-number>(?: <label>)?\|<repo-name>(?::<path>)?@<full-commit>(?:\.\.<full-commit>)?) sha256 <sha256>` gives `h-source-hash-form`.
1. `<repo-name>:<path>@<full-commit>` gives `h-source-hash-required`.
1. `<repo-name>(?::<path>)?` gives `h-source-commit`.
1. `<repo-name>(?::<path>)?@[0-9a-f]+(?:\.\.[0-9a-f]+)?(?::<line-number>-<line-number>(?: <label>)?\| sha256 <sha256>)?` gives `h-source-commit`.

- **`charset.label`** Barred: U+0020, U+00A0, U+1680, U+2000 to U+200A, U+202F, U+205F, U+3000. Holds for: the label of a labeled source, beside frame-text. Code: `h-source-form`.
  - Why: A label is one word.
  - Cases (1): `source-label-no-break-space`.
- **`define.citation`** A citation in the body or the ask is [src#<n>], n being every digit, 0 to 9, that follows the number sign. It names a source of this hail and has no leading zero. Every source is cited at least once. Codes: `h-citation` for a citation that names no source of this hail; `h-source-uncited` for a source no line cites.
  - Cases (10): `citation-beyond-count`, `citation-digit-not-ascii`, `citation-in-ask-beyond-count`, `citation-leading-zero`, `citation-prose-number-signs`, `citation-zero`, `source-prose-ids-in-body`, `sources-ask-citation`, `sources-uncited`, `three-independent-faults`.

## 6. Body and ask

- **`define.body`** The body is every line between the sources and the closing line. A body line is neither a frame line nor an armor line. Code: `h-body-frame`.
  - Carried: Third edition: a body holds no line of a frame's form and no armor line (16 cases body-frame-line-* and body-near-*). Revision 4 barred the closing line alone.
  - Cases (14): `body-empty`, `body-frame-line-age-begin`, `body-frame-line-age-end`, `body-frame-line-another-label-begin`, `body-frame-line-another-label-end`, `body-frame-line-end-hail-2`, `body-frame-line-end-named-form`, `body-frame-line-hail-1`, `body-frame-line-hail-2-draft`, `body-frame-line-hail-3-sealed`, `body-frame-line-ssh-begin`, `body-frame-line-ssh-end`, `body-many-lines`, `body-near-misses`.
- **`define.ask`** The first body line that begins with ask and a colon is the ask. It is ask, a colon, one space, and a value that is not empty and does not begin with a space. It is the last line before the closing line: a line that follows it is refused at its own place. Codes: `h-ask-form` for an ask without its space or its value, or whose value begins with a space; `h-ask-twice` for a later line that begins with ask and a colon; `h-after-ask` for any other line after the ask.
  - Carried: Third edition: codes h-ask-form, h-ask-twice and h-after-ask (7 cases ask-*).
  - Cases (7): `ask-empty`, `ask-then-body`, `ask-then-frame-line`, `ask-then-two-lines`, `ask-twice`, `ask-two-spaces`, `ask-without-space`.

## 7. Limits

| Limit | Greatest | Of | Code | Cases |
|---|---|---|---|---|
| `limit.name` | 48 bytes | one name in an address, wherever the address stands, the scope included | `h-limit-exceeded` | `limit-name-at`, `limit-name-over`, `limit-name-over-in-re` |
| `limit.session` | 64 bytes | a session | `h-limit-exceeded` | `limit-session-at`, `limit-session-over` |
| `limit.line` | 16,384 bytes | one line of a plain hail file, or the first line of any file, without its line feed | `h-limit-exceeded` | `limit-line-4096`, `limit-line-4097`, `limit-line-at`, `limit-line-over`, `limit-line-over-in-a-signature-block` |
| `limit.after` | 64 count | the lines of the key after | `h-limit-exceeded` | `after-sixty-five`, `after-sixty-five-malformed`, `after-sixty-five-with-malformed`, `after-sixty-four` |

## 8. Codes, locations and notices

| Code | Exit | Stands for | Since |
|---|---|---|---|
| `h-encoding` | 1 | the file is not valid UTF-8 | third edition |
| `h-control-character` | 1 | a line holds a barred character | third edition |
| `h-canonical` | 1 | the file is not in canonical form | hail/2 |
| `h-limit-exceeded` | 1 | a name, a session, a line or a count is over its limit | hail/2 |
| `h-frame` | 1 | the file is not one complete frame with nothing around it | third edition |
| `h-unknown-form` | 2 | the first line names a form this reader cannot read | third edition |
| `h-signature-block` | 1 | what follows the frame is not a complete signature block | third edition |
| `h-header` | 1 | a header line is not a key, a colon, one space and a value | third edition |
| `h-envelope-order` | 1 | a header key stands out of its place | hail/2 |
| `h-key-missing` | 1 | a required key is missing | third edition |
| `h-key-twice` | 1 | a key stands again where it may not | third edition |
| `h-must-unknown` | 2 | a key that must be understood is not known to this reader | hail/2 |
| `h-id` | 1 | the value is not a hail id | third edition |
| `h-id-sender` | 1 | the id names another sender than from | third edition |
| `h-address-form` | 1 | the value is not an address of the required form | third edition |
| `h-name-reserved` | 1 | an address holds a reserved name | hail/2 |
| `h-scope-unassigned` | 2 | an address carries a scope, which has no meaning yet | hail/2 |
| `h-re` | 1 | the value of re is not none alone or one reference a line | third edition |
| `h-after` | 1 | the value of after is not none alone or one reference a line | hail/2 |
| `h-matter` | 1 | the value of matter is not a reference | third edition |
| `h-marker` | 1 | the value is not a marker | third edition |
| `h-time` | 1 | the value is not a calendar time of the required form | third edition |
| `h-time-offset` | 1 | the offset of the time is outside a day | third edition |
| `h-source-count` | 1 | the count of sources is not one digit | third edition |
| `h-source-label` | 1 | a source line is out of its place or lacks its label | third edition |
| `h-source-form` | 1 | the source value has no permitted form | third edition |
| `h-source-commit` | 1 | the source names no commit, or one not written in full | third edition |
| `h-source-hash-required` | 1 | a whole-file source lacks its sha256 | third edition |
| `h-source-hash-form` | 1 | a sha256 stands on a source form that takes none | third edition |
| `h-source-range-order` | 1 | the first line of a range is after its last | third edition |
| `h-source-uncited` | 1 | no line cites the source | third edition |
| `h-citation` | 1 | a citation names no source of this hail | third edition |
| `h-body-frame` | 1 | a body line is a frame line or an armor line | third edition |
| `h-ask-form` | 1 | the ask lacks its space or its value, or its value begins with a space | third edition |
| `h-ask-twice` | 1 | the line is a second ask | third edition |
| `h-after-ask` | 1 | the line follows the ask | third edition |

Exit 1 is a proven fault. Exit 2 means the reader cannot judge; nothing is acted on. The order of this table is the order of faults at one location.

| Location | The line it stands for |
|---|---|
| `file` | before the first line |
| `frame` | the first line |
| `header <key>` | the first line of that key; for a key that is missing, after the sources line, in the order of the slots; for the key sources where no sources line stands, the closing line |
| `header line <n>` | line n of the file, counted from 1: a header line that has no well-formed key |
| `source <n>` | the n-th line after the sources line; where that line is the closing line or lies after it, the closing line, in the order of the sources |
| `body line <n>` | the n-th line after the sources, counted from 1, the ask counted with them |
| `ask` | the line of the ask |
| `signature <n>` | the first line of the n-th signature block, for every line of that block |
| `after frame` | the first line after the closing line that stands in no signature block, for that line and every line after it |

| Notice | Given when | Then | Since |
|---|---|---|---|
| `file-not-checked` | The first line of the file, or a plain hail file as a whole, is not valid UTF-8. | Everything else: no other fault, cause or notice is given. | hail/2 |
| `frame-not-checked` | The first line is no opening line, or names a form this reader cannot read, or no line of a plain hail file equals the closing line. | Everything after the first line, and the line feed that ends the file. Whether a plain hail file is valid UTF-8 is decided before. | third edition |
| `sources-delimiter-not-checked` | No line begins with sources and a colon before the closing line. | The header, the sources, the body and the citations. What follows the closing line is still checked. | third edition |
| `source-count-not-checked` | The sources line is no header line, or its value is not one digit. | The sources, the body and the citations. The header lines before the sources line and what follows the closing line are still checked. | third edition |
| `source-labels-not-checked` | A source line is out of its place or lacks its label. | The citations. Everything else is still checked. | third edition |

## 9. What revision 4 held in its frozen sections and this layer does not

| Lines of revision 4 | Goes to | Why it cannot stand here |
|---|---|---|
| 84 | vocabulary and tools | The reply DECLINED with reason unknown-form names a marker and a reason. |
| 85 | tools | What a released tool does with a draft frame is a tool's duty. |
| 86, 94, 101 | rules-1 | The folders under events/ and the bytes of a committed git blob belong to a record. |
| 87, 164, 165 | vocabulary | Which markers take an ask names markers. |
| 155, 240, 241, 242 | vocabulary and rules-1 | The keywords owner and record and where each may stand name markers and kinds of record. |
| 156, 250 | vocabulary | What re means for a marker names markers. |
| 159, 251, 252, 253 | rules-1 | Genesis, tips, the acyclic graph, resolving a reference in a record and a matter of another record are rules of a record. |
| 162, 257 | rules-1 | Which markers carry no source names markers. |
| 226, 227 | rules-1 | File names in a record and the reuse of an id are rules of a record. |
| 229, 273 | tools | The check against a live clock and the expanding of a short commit id are tool duties. |
| 239 | rules-1 | What a session in to does to a claim names record state. |
| 247 | vocabulary | The list of keys that carry a reference names vocabulary keys. |
| 263-269, 276, 278 | rules-1 | Checking a source against git objects reads the table of repositories of the governance. |
| 282, 291, 292, 293 | rules-1 | The size caps of whole files name markers and grow with the record rules; only limits of the wire stay here. |

## 10. What revision 4 held in its frozen sections and no file takes

| Lines of revision 4 | Why no file takes it |
|---|---|
| 270 | The Owner's ruling of 8 December 2026: every existing hail is archived. hail/2 names and reads no hail of an earlier edition, so the source form legacy: is gone. |
