# hail/2 draft: the body of a governing hail

Generated from the second part of `rules-1.toml` by `render_body.py`. Not edited by hand: a copy that differs from the generation is refused.

**Status.** Draft, not locked, not in force; the rules file, Layer 2, version 1. This text says what the body of one GOVERNANCE, SELF-GOVERNANCE, PROFILE or USAGE hail holds. It compares no two hails and reads no record.

## 1. How a body is read

- **`define.body-checked`.** The body of a GOVERNANCE, a SELF-GOVERNANCE, a PROFILE or a USAGE hail is checked against this part where the reading of the hail gives no fault and no notice, and, for a GOVERNANCE hail, where its first lines state the rules-version of this file. Where either fails, nothing of the body is checked. A hail of any other marker has no body that this part reads: of this part it is held to one thing, the limit of its file (limit.body-other), and that where its reading gives no fault and no notice. A file that the reading of the hail refuses is refused by that reading alone, however long it is. Where a hail is checked so and its file is longer than the limit for its marker, that is the one fault of this part: it stands at the location body, whether the hail holds lines of a body or none; no body is read; and a cause that leaves the hail not judged stands beside it. The faults of a body stand with the causes of the hail in one result; the codes of this part follow the codes of the rules of one hail.
- **`define.body-place`.** A fault of a body stands at the location body, followed by the path of the key or table it speaks of: the names from the top of the body down, joined by a slash; a grant is named by its place in its list, counted from 1. A key that is missing is named by the path it would have. A fault of the whole body stands at body alone, and so does the fault of a file that is longer than its limit, also on a hail that holds no line of a body. Every such location stands at the closing line, in the order of the bytes of its text. Where a rule finds two or more entries of a body in conflict with each other, the fault stands at each of them but the first: the root keys count as first, then the order of the bytes of the whole paths at which the faults would stand. A slash within a name is written into a location as it stands; where two keys then give one location, a code is given there once.
  - Why: A reader of TOML keeps no line numbers, and one body can be written in many layouts.
- **`define.first-step`.** A body is read in two steps. The first reads each key and table by itself, from the table of fields: whether it may stand, the form of its name, its type and its form, and each grant by its own keys, its holder and the kind of the record. Its rules are boundary, schema, names, values, collaborator, team-head, public-key, skills, sandbox, urls, paths, hash, role-name, grants, holders and usage-models. A key or table that may not stand gives that one fault: its value is held to no form, and for the second step it is not there. A key or table that is faulted in another way, or reported as missing, is not known, and neither is any key within such a table. Where the key that decides whether another may stand is not known, that other is neither refused nor asked for, and where it stands it is held to its form; it decides nothing in its turn, and no key within such a table does. Where the key that decides only whether another is needed is not known, that other is not asked for; where it stands it is read as any key that may stand, and decides as it is written. A value that names an entry of a table of the body names a key of that table, whatever that key holds; a table that may not stand has no keys.
  - Why: One mistake gives one fault: a key that is wrong in itself is not also held against the rules that read it.
- **`define.second-step`.** The second step reads keys together. Its rules are homes, roles, keys, key-unique, identities, retired-identities, teams, lead-acts, filer, kinds, member-scope, grant-scope, origins, picture and usage-window. A key that is not known may hold anything the first step lets stand, and where it is not needed it may not be there. Where a key that is not known decides another, the second step is read for each value it may hold: under each, what it decides stands as it is written where it may stand, is not there where it may not, and is not known where it is needed and missing. A rule of the second step gives a fault where, and only where, it would give that fault whatever the keys that are not known hold. No rule gives a fault at a key or table that is not known, or within one. A fault at one key leaves the table it stands in, and the other keys of that table, as they stand.
  - Why: No fault follows from another, and no second mistake hides behind the first: two readers give the same faults.
- **`define.body-toml`.** A body is TOML 1.0.0 with tables, inline tables, arrays, strings, integers and booleans. A string stands on one line; an inline table opens and closes on one line, with no comma before the brace that closes it; an array may run over lines. An integer lies within 64 bits with a sign. The body holds no array of tables, no date, no time and no float, no key twice, and no line with three quotation marks or three apostrophes in a row, in a comment too. In a string the only escapes are those of a quotation mark, of a backslash, and of a code point by its number; no escape stands for a character that the envelope bars from a line, or for a line feed. No table and no array of a body lies deeper than the limit of its depth (limit.body-depth). The depth is counted on the body as a tree, however the body is written: its top table has depth 0, and a table or an array that stands in a table or an array of depth d has depth d + 1. Every part of the path of a header makes a table, and so does every part of a dotted key but its last; an empty table and an empty array count as any other. Where a body is not so, that is its one fault and nothing else of the body is checked.
  - Code: `h-gov-syntax`.
  - Why: A reader cannot lean on its library: libraries read later versions of TOML, and wider integers.
  - Cases (18): `toml-array-of-tables`, `toml-array-over-lines`, `toml-comma-before-the-closing-brace`, `toml-date-value`, `toml-escape-of-a-control-by-number`, `toml-escape-of-a-letter-by-number`, `toml-escape-of-a-line-feed`, `toml-float`, `toml-inline-table-over-two-lines`, `toml-integer-too-wide`, `toml-key-twice`, `toml-later-escape`, `toml-later-escape-of-a-byte`, `toml-table-twice`, `toml-three-quotation-marks`, `usage-body-not-toml`, `usage-cost-with-a-decimal-point`, `usage-counter-beyond-64-bits`
- **`limit.body-governance`.** At most 262144 bytes: the file of a GOVERNANCE hail. Code `h-limit-exceeded`. Cases: `governance-file-too-long`, `governance-too-long-and-no-toml`
- **`limit.body-other`.** At most 65536 bytes: the file of every hail that is no GOVERNANCE hail. Code `h-limit-exceeded`. Cases: `plain-hail-file-at-the-cap`, `plain-hail-file-one-byte-over`, `plain-hail-of-a-bot-file-too-long`, `plain-hail-of-two-byte-characters-at-the-cap`, `plain-hail-of-two-byte-characters-one-byte-over`, `plain-hail-over-the-cap-with-a-key-it-must-know`, `plain-hail-without-a-body-at-the-cap`, `plain-hail-without-a-body-one-byte-over`, `profile-file-too-long`, `request-file-at-the-cap`, `request-file-one-byte-over`, `usage-file-too-long`, `verdict-file-at-the-cap`, `verdict-file-one-byte-over`
- **`limit.body-depth`.** At most 32 levels: the depth of a table or an array of a body, counted on the body as a tree (define.body-toml). Code `h-gov-syntax`. Cases: `depth-array-in-a-table-of-a-header-one-beyond`, `depth-arrays-far-beyond`, `depth-arrays-one-beyond`, `depth-dotted-key-one-beyond`, `depth-header-path-one-beyond`, `depth-inline-tables-far-beyond`, `depth-inline-tables-one-beyond`, `depth-mixed-one-beyond`
- **`define.usage`.** A USAGE hail is a checkpoint of what one session of a bot has used. Its keys bot and session name the session counted; its body holds the table usage and, in the table models, one table of counters for each model. The key mode says how the counters are read: cumulative, they are the totals of that session up to this checkpoint; delta, they are what this checkpoint adds, counted in no other checkpoint of that session. The keys window-start and window-end, where they stand, give the stretch of time the counters cover. The key harness names the program that counted.
  - Why: A harness reports in the way it can count: some keep running totals, some know only what a turn has used. The word in mode keeps the two apart, so that no tool adds a total to a difference.
  - Cases (2): `usage-model-as-an-inline-table`, `usage-plain`
- **`define.usage-counters`.** The counters of a model are apart: no token is counted in two of them. input holds the tokens read that came from no cache, cache-read those read from a cache, cache-write those written to a cache; output holds the tokens written that are no reasoning, reasoning those of reasoning. Where a harness cannot split what was read or what was written, the whole stands in input or in output. requests counts the requests made. cost-microusd is the cost the provider reported, in millionths of a US dollar. What a checkpoint states, its sender declares: nothing in a hail proves a count.
  - Why: Providers cut their counts differently. Counters that never overlap can be added across providers without counting a token twice.
  - Cases (2): `usage-counter-at-the-greatest-integer`, `usage-in-full`

## 2. The table of fields

### The body of a GOVERNANCE hail

| Field | Type | Record | Stands on | Needed | Value |
|---|---|---|---|---|---|
| `record` | table | every |  | always |  |
| `record/spec` | string | every |  | always |  |
| `record/rules-version` | integer | every |  | always |  |
| `record/kind` | string | every |  | always | a word of `record-kind` |
| `record/name` | string | every |  | always |  |
| `record/signing` | string | every |  | always | a word of `signing` |
| `record/date-depth` | string | every |  | always | a word of `date-depth` |
| `record/root-keys` | strings | every |  | where signing is enforced | pattern `public-key` |
| `record/root-holder` | string | every | with root keys | always | pattern `person-address` |
| `record/critical-paths` | strings | org |  |  | pattern `glob` |
| `repositories` | table | every |  |  |  |
| `repositories/<short>` | string | every |  |  | pattern `url` (name: pattern `short-name`) |
| `attachments` | table | every |  |  |  |
| `attachments/<short>` | string | every |  |  | pattern `url` (name: pattern `short-name`) |
| `people` | table | every |  | always |  |
| `people/<name>` | table | every |  |  |  (name: pattern `name`) |
| `people/<name>/role` | string | personal, org |  | always | a word of `role` |
| `people/<name>/standing` | string | channel |  | always | a word of `standing` |
| `people/<name>/first-key` | table | every | with root keys |  |  |
| `people/<name>/first-key/id` | string | every |  | always | pattern `key-id` |
| `people/<name>/first-key/public` | string | every |  | always | pattern `public-key` |
| `people/<name>/first-key/namespaces` | strings | every |  | always | a word of `namespace` |
| `people/<name>/first-key/label` | string | every |  | always |  |
| `people/<name>/first-key/added` | string | every |  | always | pattern `date` |
| `people/<name>/identities` | strings | every |  |  |  |
| `people/<name>/matters` | strings | channel | collaborator |  | pattern `ref` |
| `people/<name>/ends` | string | channel | collaborator |  | pattern `timestamp` |
| `people/<name>/origin` | string | channel |  |  |  |
| `people/<name>/teams` | strings | org |  |  |  |
| `people/<name>/seen-by` | strings | org |  |  |  |
| `people/<name>/grants` | grants | every |  |  |  |
| `teams` | table | org |  |  |  |
| `teams/<team>` | table | every |  |  |  (name: pattern `name`) |
| `teams/<team>/org` | boolean | every |  |  |  |
| `teams/<team>/audit` | boolean | every |  |  |  |
| `teams/<team>/places` | strings | every |  |  | an entry of `repositories` |
| `teams/<team>/principal` | string | every | the organisation's team, the audit team | there |  |
| `teams/<team>/lead` | string | every | every other team | there |  |
| `teams/<team>/filers` | strings | every |  |  |  |
| `teams/<team>/critical-paths` | paths | every |  |  |  |
| `teams/<team>/mode` | string | every |  |  | a word of `mode` |
| `teams/<team>/private-id-prefixes` | strings | every |  |  | pattern `id-prefix` |
| `teams/<team>/public-destinations` | destinations | every |  |  |  |
| `kinds` | table | org |  |  |  |
| `kinds/<kind>` | table | every |  |  |  (name: pattern `name`) |
| `kinds/<kind>/name` | string | every |  |  | pattern `role-name` |
| `kinds/<kind>/definition` | table | every |  |  |  |
| `kinds/<kind>/definition/repo` | string | every |  | always | an entry of `repositories` |
| `kinds/<kind>/definition/path` | string | every |  | always | pattern `file-path` |
| `kinds/<kind>/definition/sha256` | string | every |  | always | pattern `sha256` |
| `kinds/<kind>/skills` | skills | every |  |  |  |
| `kinds/<kind>/model` | string | every |  |  | a word of `model` |
| `kinds/<kind>/effort` | string | every |  |  | a word of `effort` |
| `kinds/<kind>/required` | boolean | every |  |  |  |
| `kinds/<kind>/profile` | sandbox | every |  |  |  |
| `bots` | table | every |  |  |  |
| `bots/<address>` | table | every |  |  |  (name: pattern `bot-address`) |
| `bots/<address>/answered-by` | string | every |  | always |  |
| `bots/<address>/role` | string | org |  |  | a word of `bot-role` |
| `bots/<address>/kind` | string | org |  |  | an entry of `kinds` |
| `bots/<address>/sessions` | integer | every |  |  | , at least 1 |
| `bots/<address>/signing-required` | boolean | every |  |  |  |
| `bots/<address>/identities` | strings | every |  |  |  |
| `bots/<address>/keys` | table | every | with root keys |  |  |
| `bots/<address>/keys/signing` | string | every |  |  | pattern `public-key` |
| `bots/<address>/keys/namespaces` | strings | every |  |  | a word of `bot-namespace` |
| `bots/<address>/model` | string | every |  |  | a word of `model` |
| `bots/<address>/effort` | string | every |  |  | a word of `effort` |
| `bots/<address>/profile` | sandbox | every |  |  |  |
| `bots/<address>/grants` | grants | every |  |  |  |
| `bots/<address>/intervals` | table | every |  |  |  |
| `bots/<address>/intervals/watcher` | integer | every |  |  | , at least 0 |
| `bots/<address>/intervals/wake` | integer | every |  |  | , at least 0 |
| `bots/<address>/intervals/notice` | integer | every |  |  | , at least 0 |
| `bots/<address>/links-from` | string | every |  |  | pattern `bot-address` |
| `owner-acts` | table | org |  |  |  |
| `owner-acts/acts` | strings | every |  | always |  |
| `retired-people` | table | every |  |  |  |
| `retired-people/<name>` | table | every |  |  |  (name: pattern `name`) |
| `retired-people/<name>/since` | string | every |  | always | pattern `date` |
| `retired-identities` | table | every |  |  |  |
| `retired-identities/<identity>` | table | every |  |  |  (name: pattern `identity`) |
| `retired-identities/<identity>/bot` | string | every |  |  | pattern `bot-address` |
| `retired-identities/<identity>/person` | string | every |  |  | pattern `person-address` |
| `retired-keys` | table | every | with root keys |  |  |
| `retired-keys/<key-id>` | table | every |  |  |  (name: pattern `key-id`) |
| `retired-keys/<key-id>/public` | string | every |  | always | pattern `public-key` |
| `retired-keys/<key-id>/holder` | string | every |  | always | pattern `address` |
| `revoked-keys` | table | every | with root keys |  |  |
| `revoked-keys/<key-id>` | table | every |  |  |  (name: pattern `key-id`) |
| `revoked-keys/<key-id>/public` | string | every |  | always | pattern `public-key` |
| `revoked-keys/<key-id>/holder` | string | every |  | always | pattern `address` |
| `retired-keys/<key-id>/since` | string | every |  | always | pattern `date` |
| `revoked-keys/<key-id>/cut` | strings | every |  | always | pattern `ref` |

### The body of a SELF-GOVERNANCE hail

| Field | Type | Record | Stands on | Needed | Value |
|---|---|---|---|---|---|
| `self` | table | every |  | always |  |
| `self/<name>` | table | every |  |  |  (name: pattern `name`) |
| `self/<name>/keys` | table | every |  |  |  |
| `self/<name>/keys/<key-id>` | table | every |  |  |  (name: pattern `key-id`) |
| `self/<name>/keys/<key-id>/public` | string | every |  | always | pattern `public-key` |
| `self/<name>/keys/<key-id>/kind` | string | every |  | always | a word of `key-kind` |
| `self/<name>/keys/<key-id>/namespaces` | strings | every |  | always | a word of `namespace` |
| `self/<name>/keys/<key-id>/label` | string | every |  | always |  |
| `self/<name>/keys/<key-id>/added` | string | every |  | always | pattern `date` |
| `self/<name>/keys/<key-id>/device-kind` | string | every |  |  |  |
| `self/<name>/retired-keys` | table | every |  |  |  |
| `self/<name>/retired-keys/<key-id>` | table | every |  |  |  (name: pattern `key-id`) |
| `self/<name>/retired-keys/<key-id>/public` | string | every |  | always | pattern `public-key` |
| `self/<name>/retired-keys/<key-id>/retired-note` | string | every |  |  |  |
| `self/<name>/intervals` | table | every |  |  |  |
| `self/<name>/intervals/<address>` | table | every |  |  |  (name: pattern `bot-address`) |
| `self/<name>/intervals/<address>/watcher-interval` | integer | every |  |  | , at least 0 |
| `self/<name>/intervals/<address>/wake-interval` | integer | every |  |  | , at least 0 |
| `self/<name>/intervals/<address>/notice-interval` | integer | every |  |  | , at least 0 |

### The body of a PROFILE hail

| Field | Type | Record | Stands on | Needed | Value |
|---|---|---|---|---|---|
| `display-name` | string | every |  |  |  |
| `title` | string | every |  |  |  |
| `language` | string | every |  |  | pattern `language` |
| `picture` | table | every |  |  |  |
| `picture/path` | string | every |  | always | pattern `asset-path` |
| `picture/sha256` | string | every |  | always | pattern `sha256` |
| `bots` | table | every |  |  |  |
| `bots/<address>` | table | every |  |  |  (name: pattern `bot-address`) |
| `bots/<address>/display-name` | string | every |  |  |  |
| `bots/<address>/title` | string | every |  |  |  |
| `bots/<address>/picture` | table | every |  |  |  |
| `bots/<address>/picture/path` | string | every |  | always | pattern `asset-path` |
| `bots/<address>/picture/sha256` | string | every |  | always | pattern `sha256` |

### The body of a USAGE hail

| Field | Type | Record | Stands on | Needed | Value |
|---|---|---|---|---|---|
| `usage` | table | every |  | always |  |
| `usage/mode` | string | every |  | always | a word of `usage-mode` |
| `usage/harness` | string | every |  |  |  |
| `usage/window-start` | string | every |  |  | pattern `timestamp` |
| `usage/window-end` | string | every |  |  | pattern `timestamp` |
| `models` | table | every |  | always |  |
| `models/<model>` | table | every |  |  |  (name: pattern `model-id`) |
| `models/<model>/input` | integer | every |  | always | , at least 0 |
| `models/<model>/output` | integer | every |  | always | , at least 0 |
| `models/<model>/cache-read` | integer | every |  |  | , at least 0 |
| `models/<model>/cache-write` | integer | every |  |  | , at least 0 |
| `models/<model>/reasoning` | integer | every |  |  | , at least 0 |
| `models/<model>/requests` | integer | every |  |  | , at least 0 |
| `models/<model>/cost-microusd` | integer | every |  |  | , at least 0 |


## 3. The first step: each key by itself

- **`define.boundary`.** The body of a GOVERNANCE hail holds no key self. The body of a SELF-GOVERNANCE hail holds the table self alone, and in it one table alone, named as the sender. Its first line that is no comment is the header of a table, so that no key stands before one; that fault stands at body.
  - Code `h-gov-boundary`: a key or table that belongs to the other part of the governance, or a key before the first header.
  - Code `h-gov-required`: the sender's own table is missing.
  - Why: The record's part and a person's part are laid end to end in the checkpoint; a key without a header would fall into the table before it.
  - Cases (6): `governance-with-self`, `self-empty`, `self-governance-of-another`, `self-governance-with-a-record-table`, `self-key-before-a-header`, `self-not-a-table`
- **`define.schema`.** A body holds the keys and tables of the table of fields for its marker, and no other. A field stands only in a record of a kind its entry names: the kind of the record decides it. A field that its entry marks as standing with root keys stands only where the record names root keys. A record names root keys where the key root-keys of its table record stands, or where its signing is enforced; it names none where its signing is optional and that key is not written. Where neither is so, as where the key is written and faulted beside a signing that is not enforced, or not written beside a signing that is not known, whether the record names root keys is not known. A field is of the type its entry gives; where the entry names a set, a pattern or a table of the body, the value is a word of the set, fits the pattern, or is a key of that table. No string of a body is empty. A field its entry marks as needed stands: always, wherever it may stand, or where the record's signing is enforced: the signing of the record decides it.
  - Code `h-gov-key`: a key or table no entry names, one that is not of this kind of record, or one that stands only with root keys where the record names none.
  - Code `h-gov-required`: a needed key is missing.
  - Code `h-gov-value`: a value of another type, empty, no word of its set, of no form its entry gives, or naming nothing.
  - Why: Without root keys nothing in a record is signed, and anybody who may write to the repository could give a holder a key. So a record holds keys only under root keys.
  - Cases (114): `bot-answered-by-the-address-of-a-person-beside-a-team-that-is-no-table`, `bot-effort-of-no-class`, `bot-key-that-takes-the-namespace-of-decisions`, `bot-keys-given-as-a-word`, `bot-keys-without-root-keys`, `channel-bot-answered-by-one-who-is-no-table`, `channel-identities-as-a-word`, `depth-array-in-a-table-of-a-header`, `depth-arrays-at-the-limit`, `depth-dotted-key-at-the-limit`, `depth-header-path-at-the-limit`, `depth-inline-tables-at-the-limit`, `depth-mixed-at-the-limit`, `effort-of-each-class`, `empty-table-of-retired-keys-without-root-keys`, `ends-on-a-member-where-the-kind-is-missing`, `enforced-record-without-root-keys`, `every-key-without-root-keys`, `filer-as-a-number`, `filers-as-one-string`, `first-key-of-no-form-without-root-keys`, `first-key-without-root-keys`, `identities-as-tables`, `kind-missing`, `kind-name-not-a-string`, `kind-of-no-set-with-keys-of-two-kinds`, `lead-of-a-wrong-type-and-bot-wake`, `lead-with-a-wrong-role-holds-bot-wake`, `matters-beside-a-wrong-standing`, `matters-of-no-form-where-the-kind-is-not-known`, `matters-on-a-member-where-the-kind-is-not-known`, `matters-where-the-standing-is-missing`, `member-of-a-wrong-role-with-a-grant-outside`, `one-key-on-two-bots-without-root-keys`, `one-required-kind-missing-and-one-bot-of-no-kind`, `optional-record-without-root-keys`, `optional-root-keys-without-a-root-holder`, `org-governance`, `overseer-through-one-whose-overseers-are-not-known`, `owner-acts-as-one-string`, `owner-acts-with-a-number`, `owner-acts-with-an-unknown-key`, `person-and-a-team-that-is-no-table-of-one-name`, `person-teams-in-a-personal-record`, `person-with-a-publisher`, `personal-identity-empty`, `personal-with-a-second-person-that-is-no-table`, `place-of-a-store`, `place-of-no-repository`, `principal-on-an-ordinary-team-where-the-kind-is-not-known`, `profile-display-name-not-ascii`, `profile-display-name-zero-width`, `profile-hosts-beside-an-open-network-where-the-kind-is-not-known`, `profile-in-full`, `profile-plain`, `profile-with-a-role`, `push-grant-without-its-keys-where-the-kind-is-not-known`, `record-kind-as-a-list`, `record-name-empty`, `record-needed-key-missing`, `record-unknown-key`, `record-unknown-word`, `required-kind-beside-a-bot-that-is-no-table`, `required-kind-missing-on-a-team-whose-flag-is-of-a-wrong-type`, `retired-identities-two-keys-one-location`, `retired-identity-with-a-misspelt-address`, `retired-keys-without-root-keys`, `revoked-keys-without-root-keys`, `role-in-a-personal-record`, `root-holder-without-root-keys`, `root-key-without-a-root-holder-and-revoked`, `root-keys-as-a-word`, `seen-by-of-a-wrong-type-on-one-of-two-who-share-a-team`, `self-governance`, `self-interval-below-zero`, `self-key-of-another-kind`, `self-key-with-an-unknown-key`, `signing-missing-and-a-first-key-without-root-keys`, `signing-missing-and-a-root-key-revoked`, `signing-missing-and-root-keys-without-a-root-holder`, `signing-of-no-set-and-a-member-without-a-key`, `signing-of-no-set-and-a-root-key-revoked`, `signing-of-no-set-and-root-keys-of-no-form`, `signing-of-no-set-and-root-keys-without-a-root-holder`, `signing-of-no-set-beside-root-keys`, `signing-of-no-set-without-root-keys-and-a-push-grant`, `standing-in-an-organisation`, `store-that-is-a-table`, `team-flag-of-a-wrong-type`, `team-flag-of-a-wrong-type-with-a-head-that-stands`, `team-flag-of-a-wrong-type-with-no-head`, `team-that-still-writes-filer`, `team-with-keys`, `teams-in-a-personal-record`, `teams-of-a-wrong-type-and-a-grant-in-them`, `teams-with-a-team-in-a-personal-record`, `toml-array-of-arrays-over-lines`, `usage-body-empty`, `usage-cost-negative`, `usage-counter-a-string`, `usage-counter-negative`, `usage-counter-unknown`, `usage-harness-empty`, `usage-mode-of-no-set`, `usage-model-name-with-a-full-stop-and-no-quotation-marks`, `usage-model-not-a-table`, `usage-model-without-counters`, `usage-model-without-output`, `usage-unknown-key-in-usage`, `usage-unknown-table`, `usage-window-end-of-no-form`, `usage-without-mode`, `usage-without-models`, `usage-without-the-table-usage`
- **`define.names`.** A key of a body that names a person, a team or a kind is of the envelope's form of a name, within its limit of a name and none of its reserved names; no team is called all, the word that stands for everybody in to and in copy; a key that is the address of a bot is a home, a full stop and a name, each such a name. A short name of the table of repositories or of the table of attachments is no word of the envelope's set reserved-repo-name. The key of an entry of the table of retired identities is not empty.
  - Code `h-gov-value`: a name of no form.
  - Code `h-name-reserved`: a reserved name.
  - Code `h-limit-exceeded`: a name longer than the envelope allows.
  - Cases (11): `bot-named-as-a-pattern`, `kind-of-a-reserved-name`, `person-name-too-long`, `person-named-owner`, `repository-named-asset`, `retired-identity-of-no-name`, `store-name-of-no-form`, `store-named-asset`, `store-named-asset-with-the-origin-of-a-repository`, `team-called-all`, `team-of-a-bad-name`
- **`define.values`.** A time in a value of a body is a real time of the envelope's calendar with an offset the envelope allows; a date is a real day of that calendar; the minute of a reference is real. An address or a reference in a value holds no scope and no reserved name, and each of its names is within the limit of a name. The address of a bot is not the address of a person. A list of namespaces holds one at least, and so does the list of matters of a collaborator.
  - Code: `h-gov-value`.
  - Why: Under a version the reader knows, a scope is a fault like every other thing it does not know.
  - Cases (9): `collaborator-ends-on-no-day`, `collaborator-matter-with-a-scope`, `collaborator-with-an-empty-list-of-matters`, `first-key-added-on-no-day`, `first-key-without-a-namespace`, `links-from-a-person`, `retired-key-holder-with-a-scope`, `usage-window-end-with-an-offset-of-25-hours`, `usage-window-start-on-no-real-day`
- **`define.collaborator`.** In a channel the keys matters and ends stand on a collaborator alone: the standing of the person decides it.
  - Code: `h-gov-key`.
  - Cases (2): `matters-of-no-form-on-a-member-of-a-channel`, `matters-on-a-member-of-a-channel`
- **`define.team-head`.** A team is the organisation's team where its key org is true, and the audit team where its key audit is true; these two keys decide what follows. Those two teams have a principal and no lead; every other team has a lead and no principal.
  - Code `h-team-shape`: a principal or a lead where the other belongs.
  - Code `h-gov-required`: a team without its principal or lead.
  - Cases (5): `lead-on-the-audit-team`, `lead-on-the-organisation-team`, `leads-where-the-team-names-none`, `principal-on-an-ordinary-team`, `team-without-a-lead`
- **`define.public-key`.** A public key is the name of its type, a space, and its bytes in base64 with padding, in the one form base64 gives them. The bytes hold the name of the type and a key of 32 bytes; for the type whose name begins with sk they hold after it the application, which is the four bytes of ssh and a colon and then none or more bytes from 0x21 to 0x7E; and they hold nothing more.
  - Code: `h-public-key-type`.
  - Why: The application is given in bytes, so that no reader's decoder of text decides what a key is.
  - Cases (16): `bot-key-of-a-wrong-length`, `bot-key-rsa`, `bot-key-too-short`, `person-key-of-a-wrong-length`, `root-key-application-not-ascii`, `root-key-application-with-a-name`, `root-key-application-with-a-space`, `root-key-ecdsa`, `root-key-in-loose-base64`, `root-key-of-a-wrong-length`, `root-key-rsa`, `root-key-without-application`, `root-keys-of-no-form-and-a-filer-without-a-key`, `root-keys-of-no-form-and-a-root-holder-who-is-a-member`, `root-keys-of-no-form-and-no-root-holder`, `root-keys-of-no-form-and-one-key-on-two-bots`
- **`define.skills`.** A skill of a kind is a table of a repository of the record and a path.
  - Code `h-gov-value`: a skill that is no table, or of a repository the record does not name.
  - Code `h-path-invalid`: the path of a skill is of no form.
  - Cases (3): `skill-in-a-store`, `skill-of-no-repository`, `skill-path-with-dots`
- **`define.sandbox`.** A sandbox profile holds the keys isolation, writes, network, escape, held-by and secrets, each a word of the set of its name, and hosts, a list. Hosts stand only where network is restricted: the key network decides it, and a profile without that key has no hosts. A host is a name of two labels at least whose last label holds a letter, with a port from 1 to 65535 where one is given; never an address in digits.
  - Code `h-gov-key`: a key no profile has.
  - Code `h-gov-value`: a value of no set or of another type.
  - Code `h-profile-hosts`: hosts beside a network that is not restricted, or beside none.
  - Code `h-host-form`: a host of no form.
  - Cases (17): `bot-profile-beside-its-kind`, `profile-bad-host-beside-a-wrong-network`, `profile-host-with-a-port-too-high`, `profile-host-with-a-port-with-a-zero`, `profile-host-with-a-trailing-dot`, `profile-host-with-an-address`, `profile-host-with-an-address-out-of-range`, `profile-host-with-an-underscore`, `profile-host-with-digits-and-dots`, `profile-hosts-beside-a-wrong-network`, `profile-hosts-with-open-network`, `profile-hosts-without-network`, `profile-isolation-as-a-list`, `profile-of-no-isolation`, `profile-open-network-and-a-bad-host`, `profile-with-an-unknown-key`, `profile-with-hosts`
- **`define.urls`.** A repository, and a store of attachments, is named by a URL of one of three forms. Its host is a name of two labels at least whose last label holds a letter; its port, where one is given, is from 1 to 65535; no segment of its path is one or two full stops. A public destination is a short name of the table of repositories, or such a URL.
  - Code `h-url-form`: a URL of no form.
  - Code `h-gov-value`: a destination that is no repository of the record.
  - Cases (15): `destination-of-a-store`, `destination-of-no-repository`, `destination-url-with-an-address`, `store-named-as-a-repository-of-no-url`, `store-of-no-url`, `url-with-a-bad-user`, `url-with-a-dot-segment`, `url-with-a-double-slash`, `url-with-a-port-too-high`, `url-with-a-port-with-a-zero`, `url-with-a-query`, `url-with-an-address-as-host`, `url-with-an-encoded-path`, `url-with-an-underscore-in-the-host`, `url-with-localhost`
- **`define.paths`.** A path names a file: segments joined by slashes, none empty, none with an asterisk, none one or two full stops. A path glob has the same form with asterisks: one alone inside a segment, two as a whole segment. Neither holds a code point that Unicode 13.0.0 leaves unassigned. A critical path is a glob, or a table of a repository of the record and a glob. A branch glob has the form of a glob; branches are compared byte for byte, so the rule on unassigned code points does not hold for it. The path of a picture is events/assets/, 64 lower-case hex digits, a full stop and png or jpg.
  - Code `h-path-invalid`: a path or glob of no form.
  - Code `h-unicode-unassigned`: an unassigned code point in a path.
  - Code `h-gov-value`: a repository the record does not name.
  - Cases (8): `branch-glob-unassigned`, `critical-path-in-a-store`, `critical-path-of-no-repository`, `critical-path-unassigned`, `critical-path-with-a-bad-glob`, `critical-path-with-a-dot-segment`, `profile-picture-path-with-dots`, `skill-path-not-ascii`
- **`define.hash`.** A hash in a body is 64 lower-case hex digits.
  - Code: `h-hash-form`.
  - Cases (1): `hash-in-upper-case`
- **`define.role-name`.** The name of a kind is one or more words of ASCII letters, digits and hyphens, separated by single spaces, with one letter at least.
  - Code: `h-name-form`.
  - Cases (5): `kind-name-leading-hyphen`, `kind-name-not-ascii`, `kind-name-of-two-words`, `kind-name-two-spaces`, `kind-name-without-a-letter`
- **`define.grants`.** A grant is a table with the key act, a string, and the keys its act's entry names. An act no entry names, a key no grant key names, a key that is a grant key and not one of the act's, a needed key that is missing or holds an empty list, and a value of no form are each a fault of that grant. The key to holds addresses and patterns of bots, never the address of a person; a name in it is none of the reserved names and within the limit of a name. The text before a hyphen and an asterisk is the beginning of a name: no reserved name is asked of it, and with two bytes more it is within that limit. The reference in until has a real minute and an address without scope and reserved name. Where the act of a grant is not known, its other keys are neither refused nor asked for, and are held to their forms.
  - Code `h-unknown-act`: an act this version does not name.
  - Code `h-unknown-grant-key`: a key that is no grant key.
  - Code `h-grant-key-inapplicable`: a grant key that the act does not take.
  - Code `h-missing-grant-key`: a needed key is missing or empty.
  - Code `h-grant-value`: a value of no form, or naming a team, a kind or a marker the record or the vocabulary does not have.
  - Code `h-path-invalid`: a branch glob of no form.
  - Why: One result for every reader: the roster let a bot read on where its check refused.
  - Cases (35): `barred-teams-named-by-a-grant`, `empty-names-as-targets`, `filer-grant-with-an-unknown-key`, `filer-with-a-misspelt-act`, `filer-with-a-wrong-team-in-hail-file`, `grant-act-as-a-number`, `grant-earned-empty`, `grant-in-no-team`, `grant-of-an-unknown-act`, `grant-only-of-no-marker`, `grant-that-is-no-table`, `grant-to-a-name`, `grant-to-a-person`, `grant-to-a-reserved-home`, `grant-to-as-one-string`, `grant-until-a-time`, `grant-until-of-no-minute`, `grant-with-an-unknown-key`, `grant-with-earned`, `grant-without-act`, `member-grants-without-a-standing-act`, `merge-grant-with-branches`, `merge-grant-with-to`, `merge-grant-without-after`, `message-to-a-beginning-too-long`, `message-to-bots-by-the-beginning-of-a-name`, `org-governance-in-full`, `push-grant-with-a-bad-glob`, `push-grant-with-no-branch`, `push-grant-without-branches`, `second-filer-with-a-misspelt-act`, `unknown-act-with-a-bad-glob`, `wake-grant-of-no-kind`, `wake-grant-with-after`, `wake-grant-with-tiers`
- **`define.holders`.** An act stands only in the grant of a holder its entry names: a bot, or a person. The act hail.owner is held by rule and stands in no grant. An act whose entry names kinds of record stands only in a record of such a kind: the kind of the record decides it. The act of a grant decides which grant keys may stand and are needed; where the act may not stand, the grant is not there, and its other keys are held to no form. The key in on a grant of bot.wake stands on a person's grant alone.
  - Code `h-role-act`: an act on a holder that may not hold it, or in a record that has no such act.
  - Code `h-grant-key-inapplicable`: the key in on a bot's grant of bot.wake.
  - Cases (11): `forge-push-in-a-channel`, `forge-push-in-a-channel-with-keys-of-no-form`, `hail-owner-on-a-builder`, `hail-owner-on-a-lead`, `hail-owner-on-a-person`, `hail-owner-on-a-principal`, `member-holds-hail-brief`, `person-holds-forge-push`, `person-holds-hail-answer`, `person-holds-hail-file`, `wake-grant-with-in-on-a-bot`

| Act | Keys | Needed | Held by | Record | Decided by |
|---|---|---|---|---|---|
| `hail.message` | `to`, `only`, `until`, `earned` | `to` | bot or person | every |  |
| `hail.answer` | `to`, `until`, `earned` | `to` | bot | every | the draft's owner, 8 Dec 2026: no person holds it, as in the roster |
| `hail.stop` | `to`, `until`, `earned` | `to` | bot or person | every |  |
| `hail.warn` | `to`, `until`, `earned` |  | bot or person | every |  |
| `hail.owner` |  |  | rule alone | every | the draft's owner, 8 Dec 2026: held by rule alone; a grant that names it is refused |
| `hail.brief` | `to`, `until`, `earned` | `to` | bot or person | every |  |
| `hail.file` | `teams`, `until`, `earned` | `teams` | bot | org | the draft's owner, 8 Dec 2026: no person holds it; a filer is a bot |
| `matter.open` | `in`, `until`, `earned` |  | bot or person | every |  |
| `matter.close` | `in`, `until`, `earned` |  | bot or person | every |  |
| `matter.triage` | `in`, `until`, `earned` |  | bot or person | every |  |
| `forge.push` | `in`, `branches`, `until`, `earned` | `in`, `branches` | bot | org | the draft's owner, 8 Dec 2026: no person holds it; a person submits by rule |
| `forge.open-pr` | `in`, `until`, `earned` | `in` | bot | org |  |
| `forge.ready-pr` | `in`, `after`, `until`, `earned` | `in` | bot | org |  |
| `forge.merge` | `in`, `after`, `until`, `earned` | `in`, `after` | bot or person | org | the Owner, 8 Dec 2026: a member with the grant to merge may merge. person or bot. |
| `forge.review` | `in`, `until`, `earned` | `in` | bot | org | the draft's owner: revision 4 spoke of a reviewer bot and defined none (finding C2-1 of its review). An owner and the audit team's principal review by rule. |
| `bot.wake` | `kinds`, `in`, `until`, `earned` |  | bot or person | every |  |

- Grant key `to`: a list of addresses or patterns of bots, one at least; never the address of a person.
- Grant key `only`: a list of markers, one at least.
- Grant key `until`: one reference; never a time. That it names a matter of the record is read from the record.
- Grant key `earned`: any text that is not empty; read by people, never by a tool.
- Grant key `teams`: a list of teams of the record, one at least.
- Grant key `in`: a list of teams of the record, one at least.
- Grant key `branches`: a list of branch globs, one at least.
- Grant key `after`: the word ready.
- Grant key `kinds`: a list of kinds of the record, one at least.
- **`define.usage-models`.** The table models holds one model at least; that fault stands at models. The name of a model is 1 to 128 characters of printable ASCII, none of them a space.
  - Code: `h-gov-value`.
  - Cases (3): `usage-model-name-of-129-characters`, `usage-model-name-with-a-space`, `usage-models-empty`

## 4. The second step: keys together

- **`define.homes`.** The names of the people and of the teams of a record are different names, and none of them is a name of the table of retired people. In a personal record and in an organisation's record the home of a bot is a person or a team of the record; that fault stands at the bot. Its answered-by is the word person, a full stop and the home, or the home alone: not the first where the home is a team and no person, and not the second where it is a person and no team; that fault stands at answered-by. In a channel answered-by is the address of a person of the record; that fault stands at answered-by. Where the home of a bot of a channel is the name of a person of the record, answered-by names no other person; that fault stands at the bot.
  - Code: `h-gov-value`.
  - Cases (12): `bot-answered-by-another`, `bot-answered-by-neither-form-beside-a-team-that-is-no-table`, `bot-of-a-team-answered-by-the-address-of-a-person`, `bot-of-no-home`, `bot-of-no-home-and-no-answerer`, `bot-of-no-home-answered-by-neither-form`, `channel-bot-of-nobody`, `channel-bot-of-the-home-of-a-person-answered-by-nobody`, `channel-bot-of-the-home-of-a-person-answered-by-one-who-is-no-table`, `channel-bot-under-another-person`, `name-of-a-person-and-a-team`, `person-of-a-retired-name`
- **`define.roles`.** A personal record has one person, an owner. An organisation's record has one owner at least. A channel has one host exactly.
  - Code: `h-gov-value`.
  - Cases (8): `channel-governance`, `channel-of-two-hosts`, `no-owner-beside-a-stray-key`, `organisation-without-an-owner`, `personal-governance`, `personal-record-of-two`, `personal-with-a-second-person-and-a-stray-key`, `second-owner`
- **`define.keys`.** Where the record names root keys, it names one or two, and its root holder is a person of the record and an owner or the host. A bot must sign where it is of a personal record or a channel, or its team names it as its principal, its lead or a filer, or it holds forge.push, forge.review or forge.merge; such a bot does not say that its signing is not required. Where signing is enforced, every person but the root holder has a first key, and every bot that must sign or says that its signing is required has a signing key. Where signing is optional and the record names root keys, a bot has a signing key where it says that its signing is required, where its team names it as a filer, or where it holds forge.push, forge.review or forge.merge; every other bot, and every person but the root holder, may be without a key. The fault stands at the key that is missing.
  - Code `h-gov-required`: a first key or a signing key that the record asks for is missing.
  - Code `h-gov-value`: no root key or more than two, a root holder who is no person of the record, no owner and not the host, or a bot that must sign and says it need not.
  - Why: A record can name its root keys on the first day and enrol its people and bots one by one. Who answers with a key for others, pushes, reviews or merges has one from the start.
  - Cases (34): `bot-keys-without-a-signing-key`, `bot-signing-required-without-a-key`, `enforced-lead-without-a-key`, `forge-push-with-a-wrong-team-on-a-bot-without-a-key`, `kind-of-no-set-and-a-push-grant-on-a-bot-without-a-key`, `lead-says-it-need-not-sign`, `lead-without-a-key`, `member-without-a-key`, `no-root-key`, `optional-bot-that-says-it-must-sign-without-a-key`, `optional-channel-root-holder-who-is-a-member`, `optional-channel-with-root-keys`, `optional-filer-without-a-key`, `optional-lead-says-it-need-not-sign`, `optional-list-of-root-keys-empty`, `optional-merge-grant-without-a-key`, `optional-push-grant-without-a-key`, `optional-record-with-every-key`, `optional-record-with-root-keys`, `optional-review-grant-without-a-key`, `optional-root-holder-who-is-a-member`, `optional-second-filer-without-a-key`, `optional-three-root-keys`, `optional-two-filers-with-their-keys`, `personal-governance-signed`, `root-holder-is-a-member`, `root-keys-where-signing-is-optional`, `second-filer-says-it-need-not-sign`, `second-filer-without-a-key`, `signing-key-missing-beside-wrong-namespaces`, `signing-of-no-set-and-a-bot-that-says-it-need-not-sign`, `signing-of-no-set-and-a-push-grant-without-a-key`, `three-root-keys`, `two-filers-without-root-keys`
- **`define.key-unique`.** One key belongs to one holder: no two of the root keys, the first keys of people, the root holder's among them, and the signing keys of bots are the same key. Two keys are the same where their type and the 32 bytes of the key are the same; the application is no part of it. No key in use is a key of the tables of retired and revoked keys. These faults stand at the key that holds the public key in use: root-keys of the record, public of a first key, signing of a bot. Where a root key stands in the table of revoked keys, that fault stands at public of that entry and not at the root keys. In a person's own part the keys are different keys, and none of them is a key of its table of retired keys; the fault stands at public of the key.
  - Code `h-identity-duplicate`: one key on two holders.
  - Code `h-identity-retired-live`: a retired or revoked key in use.
  - Code `h-gov-value`: a root key in the table of revoked keys.
  - Cases (15): `key-on-a-bot-and-a-person`, `key-on-a-bot-and-the-root`, `key-on-two-bots`, `kind-of-no-set-and-one-key-on-two-bots`, `own-keys-whose-names-differ-by-a-hyphen`, `retired-key-in-use`, `retired-tables`, `revoked-root-key-on-a-bot-too`, `root-holder-first-key-is-a-root-key`, `root-key-retired`, `root-key-revoked`, `root-keys-of-no-form-where-signing-is-enforced-and-one-key-on-two-bots`, `root-keys-of-one-key-and-two-applications`, `self-key-also-retired`, `self-key-twice`
- **`define.identities`.** The identities of all people and bots of a record are different, compared byte for byte, and none of them is an entry of the table of retired identities.
  - Code `h-identity-duplicate`: one identity on two holders.
  - Code `h-identity-retired-live`: a retired identity in use.
  - Cases (13): `channel-identities`, `channel-identity-of-a-person-on-their-bot`, `channel-identity-on-two-people`, `channel-identity-retired-and-in-use`, `identity-differs-in-case`, `identity-of-a-bot-on-a-person`, `identity-of-a-bot-retired`, `identity-of-the-owner-on-a-member`, `identity-of-the-owner-retired`, `identity-on-two-bots`, `kind-of-no-set-and-one-identity-on-two-people`, `personal-identities`, `personal-identity-of-the-owner-on-the-bot`
- **`define.retired-identities`.** An entry of the table of retired identities holds one of the keys bot and person, not both.
  - Code: `h-gov-value`.
  - Cases (3): `retired-identities-whose-names-hold-a-slash`, `retired-identity-of-a-bot-and-a-person`, `retired-identity-of-nobody`
- **`define.teams`.** At most one team is the organisation's team and at most one the audit team, and no team is both. The principal or lead of a team is a bot whose home is the team and whose role says so. A bot's role is principal only where its team names it as its principal, and lead only where its team names it as its lead.
  - Code: `h-team-shape`.
  - Cases (12): `bot-of-the-organisation-team-says-lead`, `builder-says-principal`, `lead-given-by-a-name`, `lead-of-another-team`, `org-without-an-organisation-team`, `principal-of-another-team`, `stray-principal-beside-a-wrong-mode`, `team-both-organisation-and-audit`, `team-flag-of-a-wrong-type-and-a-second-bot-that-says-principal`, `team-org-false`, `two-audit-teams`, `two-organisation-teams`
- **`define.lead-acts`.** Of the bots, only one that its team names as its principal or its lead holds bot.wake and hail.brief.
  - Code: `h-role-act`.
  - Cases (4): `bot-wake-on-a-builder-where-the-kind-is-not-known`, `bot-wake-where-the-kind-is-not-known-and-no-team-stands`, `builder-holds-bot-wake`, `builder-holds-hail-brief`
- **`define.filer`.** A team names its filers in one list: the list is not empty and names no bot twice. Each filer is a bot whose home is the team and which holds hail.file for the team. No bot that the list does not name holds hail.file for it. A team may name one filer or several; whether it names one alone is the team's own choice.
  - Code: `h-record-filer`.
  - Cases (17): `bot-files-and-is-no-filer`, `bot-files-beside-two-filers`, `filer-in-place-of-filers`, `filer-named-twice`, `filer-of-another-team`, `filer-of-another-team-beside-an-unknown-act`, `filer-that-holds-hail-owner-alone`, `filer-with-a-misspelt-act-beside-a-filer-of-another-team`, `filer-with-a-misspelt-act-for-another-team`, `filer-without-hail-file-beside-a-wrong-address`, `filer-without-the-grant`, `first-filer-of-another-team`, `list-of-filers-empty`, `second-filer-of-another-team`, `second-filer-that-is-no-bot`, `second-filer-without-the-grant`, `two-filers-of-a-team`
- **`define.kinds`.** Where a kind is required, every team that is not the organisation's team and has more than one bot has a bot of that kind.
  - Code: `h-team-shape`.
  - Cases (6): `kind-no-bot-uses`, `kind-required-and-present`, `kind-required-single-bot-team`, `kind-with-definition-and-skills`, `required-kind-missing`, `two-required-kinds-missing-and-one-bot-of-no-kind`
- **`define.member-scope`.** The teams of a person are teams of the record and neither the organisation's team nor the audit team. A person's seen-by names other people of the record; no person oversees themselves, directly or through others; the teams of an overseer who is no owner hold all teams of the person overseen. Of two people who share a team and of whom neither is an owner, one oversees the other, directly or through others.
  - Code: `h-member-scope`.
  - Cases (14): `member-of-no-team`, `member-of-the-audit-team`, `member-of-the-organisation-team`, `member-seen-by-nobody-of-the-record`, `member-seen-by-the-owner`, `member-sees-itself`, `overseer-of-fewer-teams`, `oversight-chain-of-three`, `oversight-cycle-of-three`, `oversight-cycle-of-two`, `owner-shares-a-team-with-a-member`, `two-members-one-team-no-order`, `two-members-whose-names-differ-by-a-hyphen`, `two-share-a-team-beside-a-third-whose-overseers-are-not-known`
- **`define.grant-scope`.** The teams a member's grant names in the key in are teams of that member. An owner's grant may name any team of the record.
  - Code: `h-grant-value`.
  - Cases (2): `member-grant-outside-its-teams`, `owner-grant-in-any-team`
- **`define.origins`.** The origin of a URL is its host in lower case, a slash, and its path without a last .git; scheme, user and port are no part of it. No two short names of the table of repositories name one origin, and no two of the table of attachments: the fault stands at the later of the two in the order of their bytes. No short name of the table of attachments is a short name of the table of repositories, and none names the origin of a repository: these faults stand at the entry of the table of attachments.
  - Code: `h-gov-value`.
  - Cases (8): `store-named-as-a-repository`, `store-named-as-a-repository-and-of-its-origin`, `store-with-the-origin-of-a-repository`, `store-with-the-origin-of-a-repository-host-in-upper-case`, `three-stores-one-origin`, `two-short-names-host-in-upper-case`, `two-short-names-one-origin`, `two-stores-one-origin`
- **`define.attachments`.** A store of attachments is a place outside the record that holds files which a hail names by a source of the form asset: pictures, documents, recordings. The table of attachments lists it under a short name. A store is no repository of the record: no team has it as a place, and nothing in it is reviewed, given a verdict or claimed for a merge. The sha256 of such a source is the SHA-256 of the bytes of the file itself, never of a pointer that stands in its place. How a store keeps its files, in plain git, in git with pointers to large files, or otherwise by their hashes, is no matter of the record. Replay fetches no attachment.
  - Why: A picture in the record would swell its history for good, and one in a repository of code would ask for a review. A hash of the bytes holds whatever keeps them.
  - Cases (4): `attachments-in-a-channel`, `attachments-in-a-personal-record`, `attachments-one-store`, `attachments-two-stores`
- **`define.picture`.** The hash beside the path of a picture is the 64 hex digits in that path.
  - Code: `h-gov-value`.
  - Cases (1): `profile-picture-of-another-hash`
- **`define.usage-window`.** Where window-start and window-end both stand, the window does not end before it begins. Each of the two times is taken as an instant: the seconds of its date and its time of day in the envelope's calendar, less the seconds of its offset, an offset written with a minus sign being added. The instant of window-end is not less than that of window-start; equal instants pass. The fault stands at window-end. No clock is read.
  - Code: `h-usage-window`.
  - Why: Two times with different offsets cannot be put in order as text. The rule says to the second how they are, so that two readers agree.
  - Cases (6): `usage-three-mistakes`, `usage-window-ends-before-it-begins`, `usage-window-ends-before-it-begins-across-offsets`, `usage-window-in-order-across-offsets`, `usage-window-of-equal-instants`, `usage-window-start-alone`

## 5. Sets and patterns

- **Set `record-kind`:** `personal`, `org`, `channel`.
- **Set `signing`:** `optional`, `enforced`.
- **Set `date-depth`:** `day`, `month`.
- **Set `role`:** `owner`, `member`.
- **Set `standing`:** `host`, `member`, `collaborator`.
- **Set `namespace`:** `hail`, `hail-decision`, `hail-governance`.
- **Set `bot-namespace`:** `hail`.
- **Set `key-kind`:** `signing`.
- **Set `mode`:** `shadow`, `enforce`.
- **Set `model`:** `strongest`, `standard`, `light`.
- **Set `effort`:** `highest`, `high`, `standard`.
- **Set `bot-role`:** `principal`, `lead`, `member`.
- **Set `isolation`:** `none`, `harness`, `container`, `vm`, `hosted`.
- **Set `writes`:** `none`, `worktree`, `open`.
- **Set `network`:** `none`, `restricted`, `open`.
- **Set `escape`:** `never`, `person`, `reviewer`.
- **Set `held-by`:** `admin`, `person`, `bot`.
- **Set `secrets`:** `kept-out`, `inherited`.
- **Set `key-type`:** `ssh-ed25519`, `sk-ssh-ed25519@openssh.com`.
- **Set `usage-mode`:** `cumulative`, `delta`.

| Pattern | Form | Takes | Refuses |
|---|---|---|---|
| `short-name` | `[a-z](?:[a-z0-9-]*[a-z0-9])?` | `org`; `rust-2` | `Rust`; `2rust`; `rust-` |
| `key-id` | `[a-z0-9](?:[a-z0-9-]*[a-z0-9])?` | `alex-1`; `root` | `Alex`; `-a` |
| `date` | `[0-9]{4}-[0-9]{2}-[0-9]{2}` | `2026-12-01` | `2026-12-1`; `1 Dec 2026` |
| `public-key` | `(?:ssh-ed25519\|sk-ssh-ed25519@openssh\.com) [A-Za-z0-9+/]+={0,2}` | `ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIAEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEB` | `ssh-rsa AAAAB3NzaC1yc2E=`; `ssh-ed25519`; `ssh-ed25519 AAAA comment` |
| `bot-address` | `<name>\.<name>` | `rust.planner` | `rust`; `rust.planner.two`; `Rust.planner` |
| `role-name` | `[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?(?: [A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?)*` | `Planner`; `Code Reviewer`; `B2` | `Code  Reviewer`; `-Planner`; `Planner ` |
| `id-prefix` | `[A-Za-z]+-` | `RV-` | `RV`; `R2-` |
| `host` | `(?:[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?\.)+[A-Za-z0-9](?:[A-Za-z0-9-]*[A-Za-z0-9])?` | `forge.example.org`; `9.forge.example.org` | `localhost`; `forge_internal.example.org`; `forge.example.org.` |
| `port` | `[1-9][0-9]{0,4}` | `443`; `65535` | `0443`; `0` |
| `url-path` | `[A-Za-z0-9._~-]+(?:/[A-Za-z0-9._~-]+)*` | `cases/shoalmark`; `a/b.git` | `cases//shoalmark`; `cases/%73hoalmark`; `cases/shoalmark?view=source` |
| `url` | `https://<host>(?::<port>)?/<url-path>\|ssh://(?:[A-Za-z0-9._-]+@)?<host>(?::<port>)?/<url-path>\|(?:[A-Za-z0-9._-]+@)?<host>:<url-path>` | `https://forge.example.org/cases/shoalmark`; `ssh://git@forge.example.org:2222/cases/shoalmark`; `git@forge.example.org:cases/shoalmark.git` | `http://forge.example.org/cases/shoalmark`; `https://forge.example.org//cases/shoalmark`; `ssh://us+er@forge.example.org/cases/shoalmark` |
| `file-path` | `[^/*]+(?:/[^/*]+)*` | `org/kinds/planner.md`; `skills/code-review` | ``; `a//b`; `a/*.md`; `/a` |
| `asset-path` | `events/assets/<sha256>\.(?:png\|jpg)` | `events/assets/6666666666666666666666666666666666666666666666666666666666666666.png` | `events/assets/picture.png`; `events/assets/6666666666666666666666666666666666666666666666666666666666666666.gif` |
| `glob-segment` | `\*\*\|[^/*]+(?:\*[^/*]+)*\*?\|\*(?:[^/*]+(?:\*[^/*]+)*\*?)?` | `**`; `lane`; `a*b`; `*`; `*.md`; `a*`; `*a*b*` | `a**b`; `**a`; `a***`; `` |
| `glob` | `<glob-segment>(?:/<glob-segment>)*` | `lane/**`; `docs/*.md`; `**/x` | `lane/a**b`; `lane//x`; `/lane`; `lane/` |
| `identity` | `[^\n]+` | `old-bot@bots.example.org`; `x/y`; ` ` | `` |
| `bot-pattern` | `<name>\.<name>\|<name>\.\*\|<name>\.<name>-\*\|\*\.<name>` | `rust.planner`; `rust.*`; `rust.builder-*`; `*.planner` | `*`; `rust.*-x`; `Skipper` |
| `language` | `[A-Za-z]{2,3}(?:-[A-Za-z0-9]{1,8})*` | `en`; `de-CH` | `english language` |
| `model-id` | `[!-~]{1,128}` | `model-a`; `model-4.1`; `vendor/model:2026-12`; `m` | ``; `two words`; ` lead`; `trail ` |

## 6. Codes of this part

| Code | Exit | Meaning | Since |
|---|---|---|---|
| `h-gov-syntax` | 1 | the body is not TOML of the subset | roster, as syntax-file |
| `h-gov-boundary` | 1 | a table that belongs to the other part of the governance | hail/2 |
| `h-gov-key` | 1 | a key or table that the rules do not name for this record | roster, as core-key |
| `h-gov-required` | 1 | a needed key is missing | roster, as core-required |
| `h-gov-value` | 1 | a value of another type, of no set or form, or naming nothing | roster, as core-value |
| `h-name-form` | 1 | the name of a kind is of no form | roster |
| `h-hash-form` | 1 | a hash is not 64 lower-case hex digits | roster |
| `h-public-key-type` | 1 | a public key of no permitted type or form | roster |
| `h-url-form` | 1 | a URL of no permitted form | roster |
| `h-host-form` | 1 | a host of no permitted form | roster |
| `h-path-invalid` | 1 | a path or a glob of no permitted form | roster |
| `h-unicode-unassigned` | 1 | a path holds a code point that Unicode 13.0.0 leaves unassigned | roster |
| `h-profile-hosts` | 1 | hosts beside a network that is not restricted | roster |
| `h-identity-duplicate` | 1 | one identity or one key on two holders | roster |
| `h-identity-retired-live` | 1 | a retired identity or key in use | roster |
| `h-team-shape` | 1 | the teams of the record do not have the shape the rules give | roster |
| `h-record-filer` | 1 | a list of filers that is empty or names a bot twice, a filer that is none, or a bot that files and is no filer | roster |
| `h-member-scope` | 1 | a person's teams or overseers are not as the rules give | roster, as decider-scope |
| `h-unknown-act` | 1 | a grant names an act this version does not have | roster |
| `h-unknown-grant-key` | 1 | a grant holds a key that is no grant key | roster |
| `h-grant-key-inapplicable` | 1 | a grant holds a key its act does not take | roster |
| `h-missing-grant-key` | 1 | a grant lacks a key its act needs | roster |
| `h-grant-value` | 1 | a value of a grant is of no form or names nothing | roster |
| `h-role-act` | 1 | an act on a holder that may not hold it | roster |
| `h-usage-window` | 1 | the window of a usage checkpoint ends before it begins | hail/2 |

## 7. What revision 4 held here and this part does not

- Lines 478 of revision 4, dropped: The key people.<name>.publisher. The Owner's word of 11 Dec 2026: a person signs their own hails, and who brings a hail is a committer, of whom replay asks nothing (define.committer). Which bot may bring a person's hail is the filing guard's to say.
- Lines 464 of revision 4, dropped: The key record.legacy-list. The Owner's ruling of 8 Dec 2026: all existing hails are archived.
- Lines 513 of revision 4, to the rules of replay, later in this file: That the tables of the retired only grow compares two governing hails.
- Lines 691 of revision 4, to the rules of replay, later in this file: The namespace git signs commits, not hails; it stands with the rules of the merge commit.
- Lines 293 of revision 4, to the rules of the record's layout, later in this file: The size of a picture is a rule of the assets of a record.
