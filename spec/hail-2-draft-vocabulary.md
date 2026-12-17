# hail/2 draft: the vocabulary and the rules of one hail

Generated from `spec/vocabulary.toml` and `spec/rules-1.toml` by `tools/hailspec/render_vocabulary.py`. Not edited by hand: a copy that differs from the generation is refused.

**Status.** Draft, not locked, not in force. Two files stand behind this text. The vocabulary, Layer 3, says that a marker or a key exists and what form it has; it only grows, and no entry of it changes. The rules file, Layer 2, version 1, says which words a value may be, which key stands on which marker and what a marker requires; a later version may say otherwise. Every rule below is marked with its file. What depends on more than one hail is not in this text.

## 1. How the two files are applied

- **`define.checked`** (vocabulary). A hail is checked against this file where the envelope gives no fault and no notice. The causes the envelope gives stay; the faults and causes of this file stand with them in one result, under the rules of contract.toml, and the table of codes of this file follows the envelope's. Where the envelope gives a fault or a notice, nothing of this file is checked and the notice says so. A key that the rules file in force bars from the hail is checked by no rule of this file.
  - Why: A marker or a key read out of a broken header is a guess. A hail that is only not judged has a sound header.
- **`define.place`** (vocabulary). A fault of this file stands at a location of the envelope. A fault of a key stands at that key. A key that is missing stands after the sources line, after every missing key of the envelope, in the order of the table of keys of this file; a missing key of the envelope keeps the envelope's place. An ask that is missing stands at the closing line.
- **Notice `vocabulary-not-checked`.** When: The envelope gives a fault or a notice. Then left unchecked: Everything this file and the rules of one hail ask.
- **`define.hail-rules`** (rules). A hail is checked against the rules of one hail of this file where it is checked against the vocabulary, in one reading with one result. The table of codes of this file follows the vocabulary's, and a fault stands where the vocabulary's rule of places puts it. These rules read one hail and nothing else. They are applied to a GOVERNANCE hail where the vocabulary's rule of versions lets a rules file be applied.
- **`define.barred`** (rules). Where a rule of this file bars a key from a hail, the key gives that one fault: its lines are not checked for form or for repetition, and it does not count as standing for any rule after it. Where more than one rule bars a key, the first of them in the order of this file gives the fault.
  - Why: One mistake, one fault: a key in the wrong place is not also judged as if it stood in the right one.

## 2. Markers

The first three columns are the vocabulary's, and so are to and sources where they are marked frozen; the others are the rules'.

| Marker | Class | Ask | Receipt | to | Sources | A key no file names | re | From | Always carries |
|---|---|---|---|---|---|---|---|---|---|
| `INFORMATION` | message | forbidden | may |  |  | skipped |  |  |  |
| `ADVICE` | message | forbidden | may |  |  | skipped |  |  |  |
| `WARNING` | message | forbidden | may |  |  | skipped |  |  | `receipt` |
| `QUESTION` | message | required | may |  |  | skipped |  |  |  |
| `ANSWER` | message | forbidden | may |  |  | skipped | some |  |  |
| `REQUEST` | message | required | may |  |  | skipped |  |  |  |
| `STOP` | message | forbidden | may |  |  | skipped |  |  | `subject` |
| `RECEIVED` | receipt | forbidden | never |  |  | skipped | some |  |  |
| `WILCO` | receipt | forbidden | never |  |  | skipped | some |  |  |
| `DONE` | receipt | forbidden | never |  |  | skipped | some |  |  |
| `DECLINED` | receipt | forbidden | never |  |  | skipped | some |  | `reason` |
| `GOVERNANCE` | record | forbidden | may | `record` (frozen) | 0 (frozen) | refused |  | person |  |
| `SELF-GOVERNANCE` | record | forbidden | may | `record` | 0 | refused |  | person |  |
| `PROFILE` | record | forbidden | may | `record` | 0 | refused |  | person | `profile-for` |
| `REDACTION` | record | forbidden | may | `record` | 0 | refused |  | person | `reason` |
| `DECISION` | reserved | forbidden | may |  |  | refused | one | person | `answer` |
| `VERDICT` | reserved | forbidden | may |  |  | refused | one |  | `verdict` |
| `EXPIRE` | reserved | forbidden | may |  |  | refused | one |  |  |
| `AWAY` | reserved | forbidden | may |  |  | refused |  | person |  |
| `BACK` | reserved | forbidden | may |  |  | refused |  | person |  |
| `INSTRUCTION` | reserved | never sent | may |  |  | refused |  |  |  |
| `START` | control | forbidden | may |  |  | skipped |  |  | `bot`, `session`, `waiting`, `matter` |
| `END` | control | forbidden | may |  |  | skipped |  |  | `bot`, `session` |
| `CLAIM` | control | forbidden | may |  |  | skipped |  |  | `bot`, `session`, `matter` |
| `RELEASE` | control | forbidden | may |  |  | skipped |  |  | `bot`, `session`, `matter` |
| `FORCED END` | control | forbidden | may |  |  | skipped |  |  | `bot`, `session` |
| `USAGE` | control | forbidden | may | `record` | 0 | refused |  |  | `bot`, `session` |

- `INFORMATION`: cases `information-plain`
- `ADVICE`: cases `advice-plain`
- `WARNING`: cases `warning-with-receipt`
- `QUESTION`: cases `question-with-ask`
- `ANSWER`: cases `answer-with-reference`
- `REQUEST`: cases `request-with-ask`
- `STOP`: cases `stop-one-subject`
- `RECEIVED`: cases `received-one-reference`
- `WILCO`: cases `wilco-one-reference`
- `DONE`: cases `done-one-reference`
- `DECLINED`: cases `declined-with-reason`
- `GOVERNANCE`: cases `governance-from-a-person`
- `SELF-GOVERNANCE`: cases `self-governance-from-a-person`
- `PROFILE`: cases `profile-of-a-person`
- `REDACTION`: cases `redaction-of-a-hail`
- `DECISION`: cases `decision-yes`
- `VERDICT`: cases `verdict-ready`
- `EXPIRE`: cases `expire-one-reference`
- `AWAY`: cases `away-from-a-person`
- `BACK`: cases `back-from-a-person`
- `START`: cases `start-of-a-session`
- `END`: cases `end-of-own-session`
- `CLAIM`: cases `claim-of-a-matter`
- `RELEASE`: cases `release-of-a-matter`
- `FORCED END`: cases `forced-end`
- `USAGE`: cases `usage-of-its-own-session`
- **`define.unknown-marker`** (vocabulary). A marker this file does not name is read as INFORMATION.
  - Why: A new marker must not break an old reader, and must not make it act.
  - Cases (1): `unknown-marker`
- **`define.never`** (vocabulary). A marker whose entry says never stands on no hail.
  - Code: `h-reserved-marker`.
  - Cases (1): `instruction`
- **`define.marker-ask`** (vocabulary). A hail carries an ask where its marker's entry says required, and none where it says forbidden.
  - Code `h-ask-missing`: no ask where one is required.
  - Code `h-ask-forbidden`: an ask where none may stand.
  - Cases (5): `ask-missing-on-question`, `ask-missing-on-request`, `ask-on-answer`, `unknown-marker-with-ask`, `usage-with-an-ask`
- **`define.receipt`** (vocabulary). The key receipt stands only on a marker whose entry says receipt may. A key that this rule bars is not checked further.
  - Code: `h-receipt-loop`.
  - Why: A receipt is not receipted.
  - Cases (1): `receipt-on-received`
- **`define.governance-frame`** (vocabulary). Where a marker's entry in this file gives to, the key to holds that word alone, and where it gives sources, the sources line holds that count.
  - Code: `h-record-marker`.
  - Why: A reader must find a governing hail before it knows the rules of the record. So what marks one stands here and never changes.
  - Cases (2): `governance-to-a-bot`, `governance-with-a-source`
- **`define.rules-version`** (vocabulary). The body of a GOVERNANCE hail begins with three lines: the header of the table record; the key spec, an equals sign with a space on each side, and in quotation marks the first line of the file; the key rules-version, an equals sign with a space on each side, and a number. Where they do not stand so, that is a fault. Where the number is of a rules file the reader does not hold, the hail is not judged. In both cases the fault or the cause stands at marker, and no rule of a rules file is applied to the hail. Every other hail is read under the rules-version of the record it stands in; a reader of one hail alone applies the newest rules file it holds.
  - Code `h-rules-version-form`: the body does not begin with the three lines that state the spec and the rules-version.
  - Code `h-rules-version-unknown`: a rules-version this reader holds no file for.
  - Why: The rules of a record are stated by its governing hail. A reader must read that statement before it applies any rules, and without the rules that say how to read the rest.
  - Cases (7): `governance-of-a-later-version`, `governance-of-a-later-version-in-another-armor`, `governance-of-a-later-version-with-a-new-key`, `governance-of-another-spec`, `governance-of-version-zero`, `governance-without-its-first-lines`, `governance-without-its-first-lines-in-another-armor`
- **`define.reserved-marker`** (rules). A marker whose entry says from person is sent by a person, never by a bot.
  - Code: `h-reserved-marker`.
  - Cases (3): `away-from-a-bot`, `decision-from-a-bot`, `governance-from-a-bot`
- **`define.answers`** (rules). Where a marker's entry says re some, the key re holds one reference or more, not the word none. Where it says re one, it holds one reference exactly.
  - Code: `h-receipt-re`.
  - Cases (9): `answer-names-nothing`, `decision-two-references`, `done-names-nothing-and-carries-disposition`, `done-two-references`, `receipt-re-none-declined`, `receipt-re-none-done`, `receipt-re-none-received`, `receipt-re-none-wilco`, `verdict-names-nothing`
- **`define.record-marker`** (rules). Where a marker's entry gives to, the key to holds that word alone, and where it gives sources, the sources line holds that count. The word record stands in to on no other marker.
  - Code: `h-record-marker`.
  - Cases (6): `information-to-the-record`, `profile-to-all`, `profile-with-a-source`, `usage-to-a-bot`, `usage-to-all`, `usage-with-a-source`
- **`define.to-word`** (rules). A single word in to is a word of the set to-word.
  - Code: `h-keyword-form`.
  - Cases (1): `to-an-unknown-word`
- **`define.needed`** (rules). A key that a marker's entry names in need stands on every hail of that marker.
  - Code: `h-key-missing`.
  - Cases (12): `claim-without-matter`, `decision-without-answer`, `declined-without-reason`, `profile-without-profile-for`, `start-missing-three-keys`, `start-without-waiting`, `stop-without-subject`, `tier-without-verdict`, `usage-without-bot`, `usage-without-session`, `verdict-without-verdict`, `warning-without-receipt`

## 3. Keys

The first three columns are the vocabulary's; the next two are the rules'.

| Key | Form | Lines | Stands on | Words | Later rules add |
|---|---|---|---|---|---|
| `supersedes` | pattern `ref` | one | every marker |  | What it withdraws or replaces, and when it is required, the record rules say. |
| `reason` | text | one | `DECLINED`, `REDACTION` | `declined-reason` on `DECLINED`, `redaction-reason` on `REDACTION` |  |
| `verdict` | text | one | `VERDICT` | `verdict` |  |
| `tier` | text | one | `VERDICT` | `tier` |  |
| `written-against` | text | adjoining | every marker | pattern `work-state` not `time-like` |  |
| `model` | text | one | every marker | pattern `words-2` |  |
| `rule-file` | text | adjoining | every marker | pattern `rule-file` |  |
| `receipt` | text | one | every marker but `ANSWER`, `GOVERNANCE`, `SELF-GOVERNANCE`, `PROFILE`, `REDACTION`, `DECISION`, `VERDICT`, `EXPIRE`, `AWAY`, `BACK`, `INSTRUCTION`, `START`, `END`, `CLAIM`, `RELEASE`, `FORCED END`, `USAGE` | `receipt` |  |
| `profile-for` | pattern `profile-for`, a person's or a team's name | one | `PROFILE` |  |  |
| `original-after` | pattern `none-or-ref` | adjoining | `REDACTION` |  |  |
| `redacted-asset` | pattern `path-and-hash` | one | `REDACTION` |  |  |
| `matter-name` | pattern `name` | one | every marker but `GOVERNANCE`, `SELF-GOVERNANCE`, `PROFILE`, `REDACTION`, `EXPIRE`, `AWAY`, `BACK`, `START`, `END`, `CLAIM`, `RELEASE`, `FORCED END`, `USAGE` |  | Which hail opens or renames a matter, the record rules say. |
| `matter-title` | text | one | every marker but `GOVERNANCE`, `SELF-GOVERNANCE`, `PROFILE`, `REDACTION`, `EXPIRE`, `AWAY`, `BACK`, `START`, `END`, `CLAIM`, `RELEASE`, `FORCED END`, `USAGE` |  |  |
| `matter-team` | pattern `name`, a person's or a team's name | one | every marker but `GOVERNANCE`, `SELF-GOVERNANCE`, `PROFILE`, `REDACTION`, `EXPIRE`, `AWAY`, `BACK`, `START`, `END`, `CLAIM`, `RELEASE`, `FORCED END`, `USAGE` |  |  |
| `matter-parent` | pattern `none-or-ref` | one | every marker but `GOVERNANCE`, `SELF-GOVERNANCE`, `PROFILE`, `REDACTION`, `EXPIRE`, `AWAY`, `BACK`, `START`, `END`, `CLAIM`, `RELEASE`, `FORCED END`, `USAGE` |  | What the word none does to a matter, the record rules say. |
| `matter-serves` | pattern `ref` | adjoining | every marker but `GOVERNANCE`, `SELF-GOVERNANCE`, `PROFILE`, `REDACTION`, `EXPIRE`, `AWAY`, `BACK`, `START`, `END`, `CLAIM`, `RELEASE`, `FORCED END`, `USAGE` |  |  |
| `matter-status` | text | one | every marker but `GOVERNANCE`, `SELF-GOVERNANCE`, `PROFILE`, `REDACTION`, `EXPIRE`, `AWAY`, `BACK`, `START`, `END`, `CLAIM`, `RELEASE`, `FORCED END`, `USAGE` | `matter-status` |  |
| `matter-tag` | pattern `name` | adjoining | every marker but `GOVERNANCE`, `SELF-GOVERNANCE`, `PROFILE`, `REDACTION`, `EXPIRE`, `AWAY`, `BACK`, `START`, `END`, `CLAIM`, `RELEASE`, `FORCED END`, `USAGE` |  |  |
| `for` | text | one | `QUESTION` | `for` |  |
| `for-team` | pattern `name`, a person's or a team's name | one | `QUESTION` |  |  |
| `disposition` | text | one | `ANSWER` | `disposition` | Which ANSWER must carry it, the record rules say. |
| `urgent` | text | one | `QUESTION`, `WARNING` |  |  |
| `harm-by` | pattern `timestamp` | one | `QUESTION`, `WARNING` |  |  |
| `decide-by` | pattern `timestamp` | one | `QUESTION` |  |  |
| `bcc` | text | one | no marker |  |  |
| `copy` | pattern `copy`, not `copy-all-among` | one | every marker but `GOVERNANCE`, `SELF-GOVERNANCE`, `PROFILE`, `REDACTION`, `RECEIVED`, `WILCO`, `DONE`, `DECLINED`, `EXPIRE`, `AWAY`, `BACK`, `START`, `END`, `CLAIM`, `RELEASE`, `FORCED END`, `USAGE` |  | That a copy asks nothing of anybody and changes nothing of what replay finds, the record rules say. |
| `due-by` | pattern `timestamp` | one | `REQUEST` |  | From when a request that is still open may be closed by an EXPIRE, the record rules say. |
| `kind` | text | one | `QUESTION` | `kind` |  |
| `why` | text | one | `QUESTION` |  |  |
| `clarify` | pattern `addresses` | one | `QUESTION` |  |  |
| `raised-by` | pattern `address` | one | `QUESTION`, `WARNING` | not `person-address` |  |
| `option-a` | text | one | `QUESTION` |  |  |
| `option-b` | text | one | `QUESTION` |  |  |
| `option-c` | text | one | `QUESTION` |  |  |
| `option-d` | text | one | `QUESTION` |  |  |
| `option-e` | text | one | `QUESTION` |  |  |
| `answer` | text | one | `DECISION` | pattern `answer` |  |
| `scope` | text | one | `DECISION` | `scope` |  |
| `outcome` | text | one | `WARNING` | `outcome` |  |
| `disclosure-to` | text | one | `INFORMATION` |  |  |
| `disclosure-until` | pattern `timestamp` | one | `INFORMATION` |  |  |
| `take-up` | pattern `ref` | one | `INFORMATION` |  |  |
| `hand-back` | pattern `ref` | one | `INFORMATION` |  |  |
| `brief` | pattern `token-and-hash` | one | every marker but `START`, `END`, `CLAIM`, `RELEASE`, `FORCED END`, `USAGE` |  | Which hail must carry it, the record rules say. |
| `subject` | text | adjoining | every marker |  | The form of an item is fixed with the rules of briefs; a matter is named by its reference. |
| `decision` | pattern `ref` | one | every marker |  |  |
| `bot` | pattern `address` | one | `START`, `END`, `CLAIM`, `RELEASE`, `FORCED END`, `USAGE` | not `person-address` |  |
| `session` | pattern `session` | one | `START`, `END`, `CLAIM`, `RELEASE`, `FORCED END`, `USAGE` |  |  |
| `waiting` | text | one | `START` |  |  |
| `skills` | text | adjoining | `START` | pattern `skill` | When a START must carry it, the record rules say. |

- `supersedes`: cases `supersedes-is-no-reference`
- `reason`: cases `reason-of-no-set`, `reason-of-the-other-marker`
- `verdict`: cases `tier-beside-an-unknown-verdict`, `verdict-of-no-set`
- `tier`: cases `tier-of-no-set`, `verdict-and-tier-of-no-set`
- `written-against`: cases `keys-of-the-work`, `written-against-a-time`, `written-against-a-time-with-a-fraction`, `written-against-short-commit`, `written-against-upper-case-commit`
- `model`: cases `model-one-word`, `model-three-words`
- `rule-file`: cases `rule-file-without-a-source`
- `receipt`: cases `information-receipt`, `receipt-capitalised`
- `profile-for`: cases `profile-for-a-bot`, `profile-of-a-team`
- `original-after`: cases `original-after-is-no-reference`
- `redacted-asset`: cases `redacted-asset-of-any-kind`, `redacted-asset-without-a-hash`
- `matter-name`: cases `matter-keys`, `matter-name-of-a-device`, `matter-name-with-capitals`, `request-opens-a-matter`
- `matter-title`: cases `done-closes-a-matter`
- `matter-team`: cases `matter-team-with-a-capital`
- `matter-parent`: cases `matter-parent-capitalised-none`, `matter-parent-is-no-reference`, `matter-parent-none`
- `matter-serves`: cases `matter-serves-is-no-reference`
- `matter-status`: cases `decision-closes-a-matter`, `matter-status-of-no-set`
- `matter-tag`: cases `matter-tag-with-a-capital`
- `for`: cases `for-capitalised`
- `for-team`: cases `for-team-with-a-capital`, `member-ask-for-team`
- `disposition`: cases `answer-disposition`, `disposition-of-no-set`
- `harm-by`: cases `harm-by-is-no-time`
- `decide-by`: cases `decide-by-is-no-time`, `owner-ask-decide-by-with-z`
- `copy`: cases `copy-to-all`, `copy-with-a-capital`, `copy-with-a-full-reference`, `copy-with-a-session`, `copy-with-a-target-beside-all`, `copy-with-all-beside-a-target`, `copy-with-no-space-after-the-comma`, `information-to-all-with-a-copy`, `decision-with-a-copy`, `question-with-copy-to-the-owner`, `unknown-marker-with-a-copy`, `warning-with-a-copy`
- `due-by`: cases `due-by-is-no-time`, `request-with-due-by`, `request-with-due-by-and-an-offset`
- `kind`: cases `kind-capitalised`, `kind-of-no-set`
- `clarify`: cases `clarify-order-not-judged-on-a-bad-clarify`, `clarify-with-a-bad-address`
- `raised-by`: cases `raised-by-of-no-form`, `warning-urgent-concern`, `clarify-order-not-judged-on-a-bad-raised-by`, `raised-by-a-person`
- `answer`: cases `decision-later`, `answer-later-without-a-time`, `answer-of-no-form`, `answer-option-f`
- `scope`: cases `decision-option-standing`, `scope-capitalised`
- `outcome`: cases `warning-outcome`, `outcome-of-no-set`
- `disclosure-until`: cases `disclosure-until-is-no-time`
- `take-up`: cases `take-up`, `take-up-is-no-reference`
- `hand-back`: cases `hand-back`, `hand-back-is-no-reference`
- `brief`: cases `brief-id-of-any-form`, `brief-without-hash`
- `decision`: cases `decision-is-no-reference`
- `bot`: cases `bot-with-a-capital`, `bot-is-a-person`, `usage-of-a-person`
- `session`: cases `session-with-a-space`
- `skills`: cases `start-with-skills`, `skills-without-a-path`
- **`define.unknown-key-refused`** (rules). Where a marker's entry says unknown-keys refuse, a key that neither the envelope nor the vocabulary names is refused, whatever its first letters. On every other marker the envelope's rule holds and the key is skipped.
  - Code: `h-key-not-allowed`.
  - Why: What a person signs as a decision or as governance holds nothing a reader skips.
  - Cases (7): `decision-with-a-must-key`, `decision-with-an-unknown-key`, `governance-with-a-must-key`, `governance-with-an-unknown-key`, `option-f-on-a-decision`, `unknown-key-skipped`, `usage-with-an-unknown-key`
- **`define.option-name`** (vocabulary). A key that begins with option- and is none of the option keys of this file is one the reader does not know as a choice: the hail is not judged.
  - Code: `h-option-unknown`.
  - Why: A decider answers by a letter. A choice a reader skipped would be answered unseen; and a later vocabulary may add a letter, which an older reader must not call a fault.
  - Cases (2): `option-f-on-information`, `options-six`
- **`define.once`** (vocabulary). A key of this file stands on one line, unless its entry says adjoining. Where it stands on more, each of its lines is still checked for its form, and no rule that reads the value of the key is applied.
  - Code: `h-key-twice`.
  - Cases (9): `answer-twice-no-then-yes`, `answer-twice-yes-then-no`, `copy-twice`, `due-by-twice`, `key-twice-on-adjoining-lines`, `kind-of-no-set-and-an-option-twice`, `kind-twice-with-options`, `session-twice`, `verdict-twice`
- **`define.value`** (vocabulary). The value of a key fits the form its entry names: a pattern, or text, which is any value. Where the entry names a second pattern in not, the value does not fit that one. A value that does not fit gives the code of its key's entry. A time in a value is a real time of the envelope's calendar with an offset the envelope allows. A reference or an address in a value is held to every rule the envelope has for it. A name in a value is held to the envelope's limit of a name, and a session to its limit of a session. Where the entry says names, the name is a person's or a team's and is none of the envelope's reserved names.
  - Code `h-time`: a time is not real.
  - Code `h-time-offset`: an offset is out of range.
  - Code `h-limit-exceeded`: a name or a session is longer than the envelope allows.
  - Code `h-name-reserved`: a reserved name as the name of a person or a team.
  - Cases (9): `decide-by-not-real`, `decide-by-offset-of-a-day`, `due-by-not-real`, `for-team-reserved`, `matter-name-too-long`, `matter-team-reserved`, `profile-for-a-reserved-person`, `profile-for-a-reserved-team`, `session-too-long`
- **`define.retired`** (vocabulary). A key of the set retired-key stands on no hail. Such a key gives this fault and no other.
  - Code `h-retired`: a retired key.
  - Code `h-pointer`: the retired key pointer.
  - Cases (5): `retired-acting-for`, `retired-handover`, `retired-pointer`, `retired-roster`, `retired-sealed-keys`
- **`define.allowed`** (rules). A key stands only on the markers its use entry names in on, and on none it names in off. An entry whose on names no marker bars its key from every hail. A key without such an entry, or with neither field, stands on every marker. A marker read as INFORMATION takes the keys INFORMATION takes.
  - Code: `h-key-not-allowed`.
  - Cases (140): `bcc-on-advice`, `bcc-on-answer`, `bcc-on-decision`, `bcc-on-done`, `bcc-on-governance`, `bcc-on-information`, `bcc-on-profile`, `bcc-on-question`, `bcc-on-request`, `bcc-on-start`, `bcc-on-stop`, `bcc-on-unknown-marker`, `bcc-on-usage`, `bcc-on-verdict`, `bcc-on-warning`, `bot-on-information`, `brief-on-start`, `copy-on-away`, `copy-on-back`, `copy-on-claim`, `copy-on-declined`, `copy-on-done`, `copy-on-end`, `copy-on-expire`, `copy-on-forced-end`, `copy-on-governance`, `copy-on-profile`, `copy-on-received`, `copy-on-redaction`, `copy-on-release`, `copy-on-self-governance`, `copy-on-start`, `copy-on-usage`, `copy-on-wilco`, `disposition-on-question`, `due-by-on-a-question`, `due-by-on-an-information`, `for-on-request`, `key-not-allowed-is-not-checked-further`, `matter-name-on-away`, `matter-name-on-back`, `matter-name-on-claim`, `matter-name-on-end`, `matter-name-on-expire`, `matter-name-on-forced-end`, `matter-name-on-governance`, `matter-name-on-profile`, `matter-name-on-redaction`, `matter-name-on-release`, `matter-name-on-self-governance`, `matter-name-on-start`, `matter-name-on-usage`, `matter-parent-on-away`, `matter-parent-on-back`, `matter-parent-on-claim`, `matter-parent-on-end`, `matter-parent-on-expire`, `matter-parent-on-forced-end`, `matter-parent-on-governance`, `matter-parent-on-profile`, `matter-parent-on-redaction`, `matter-parent-on-release`, `matter-parent-on-self-governance`, `matter-parent-on-start`, `matter-parent-on-usage`, `matter-serves-on-away`, `matter-serves-on-back`, `matter-serves-on-claim`, `matter-serves-on-end`, `matter-serves-on-expire`, `matter-serves-on-forced-end`, `matter-serves-on-governance`, `matter-serves-on-profile`, `matter-serves-on-redaction`, `matter-serves-on-release`, `matter-serves-on-self-governance`, `matter-serves-on-start`, `matter-serves-on-usage`, `matter-status-on-away`, `matter-status-on-back`, `matter-status-on-claim`, `matter-status-on-end`, `matter-status-on-expire`, `matter-status-on-forced-end`, `matter-status-on-governance`, `matter-status-on-profile`, `matter-status-on-redaction`, `matter-status-on-release`, `matter-status-on-self-governance`, `matter-status-on-start`, `matter-status-on-usage`, `matter-tag-on-away`, `matter-tag-on-back`, `matter-tag-on-claim`, `matter-tag-on-end`, `matter-tag-on-expire`, `matter-tag-on-forced-end`, `matter-tag-on-governance`, `matter-tag-on-profile`, `matter-tag-on-redaction`, `matter-tag-on-release`, `matter-tag-on-self-governance`, `matter-tag-on-start`, `matter-tag-on-usage`, `matter-team-on-away`, `matter-team-on-back`, `matter-team-on-claim`, `matter-team-on-end`, `matter-team-on-expire`, `matter-team-on-forced-end`, `matter-team-on-governance`, `matter-team-on-profile`, `matter-team-on-redaction`, `matter-team-on-release`, `matter-team-on-self-governance`, `matter-team-on-start`, `matter-team-on-usage`, `matter-title-on-away`, `matter-title-on-back`, `matter-title-on-claim`, `matter-title-on-end`, `matter-title-on-expire`, `matter-title-on-forced-end`, `matter-title-on-governance`, `matter-title-on-profile`, `matter-title-on-redaction`, `matter-title-on-release`, `matter-title-on-self-governance`, `matter-title-on-start`, `matter-title-on-usage`, `must-key-beside-a-barred-key`, `outcome-on-information`, `profile-opens-a-matter`, `receipt-on-answer`, `scope-on-question`, `urgent-on-request`, `usage-with-a-brief`, `usage-with-a-receipt`, `usage-with-waiting`, `waiting-on-claim`
- **`define.words`** (rules). Where a key's use entry names a set, the value is a word of it; where it names a set for each marker, a word of the set of the hail's marker. Where it names a pattern, the value fits it; where it names a pattern in not, the value does not fit that one. A value that breaks any of these gives the code of the use entry. A time in such a value is a real time of the envelope's calendar with an offset the envelope allows.
  - Code `h-time`: a time is not real.
  - Code `h-time-offset`: an offset is out of range.
  - Cases (2): `answer-later-not-real`, `answer-later-offset-of-a-day`
- **`define.retired-kind`** (rules). The key kind never holds a word of the set retired-kind. Such a word gives this fault in place of the fault of a word of no set.
  - Code: `h-retired`.
  - Cases (2): `kind-retired-twice`, `retired-kind-grant-change`
- **Set `copy-word`** (vocabulary): `owner`, `host`.
- **Set `retired-key`** (vocabulary): `pointer`, `roster`, `keys`, `acting-for`, `handover`, `authority-at`, `sealed-to`, `min-class`.
- **Set `to-word`** (rules): `owner`, `record`, `all`.
- **Set `to-all-marker`** (rules): `INFORMATION`, `ADVICE`.
- **Set `retired-kind`** (rules): `grant-change`.
- **Set `declined-reason`** (rules): `source-differs`, `commit-not-found`, `malformed`, `not-authorized`, `not-signed`, `reserved-marker`, `unknown-form`, `id-reused`, `already-done`, `cant-act`, `out-of-scope`, `refused`.
- **Set `redaction-reason`** (rules): `secret-leak`, `legal-erasure`.
- **Set `verdict`** (rules): `ready`, `changes-requested`, `blocked`.
- **Set `tier`** (rules): `records`, `standard`, `critical`.
- **Set `receipt`** (rules): `received`.
- **Set `matter-status`** (rules): `open`, `closed`.
- **Set `for`** (rules): `owner`.
- **Set `disposition`** (rules): `relayed`, `answered`, `rejected`.
- **Set `kind`** (rules): `allow-once`, `owner-act`, `decide`.
- **Set `scope`** (rules): `once`, `standing`.
- **Set `outcome`** (rules): `unknown`.
- **Set `signature-label`** (rules): `SSH`.

| Pattern | Form | Takes | Refuses |
|---|---|---|---|
| `version-line` | `rules-version = [1-9][0-9]*` | `rules-version = 1`; `rules-version = 12` | `rules-version = 0`; `rules-version=1`; `rules-version = one` |
| `profile-for` | `person\.<name>\|<name>` | `person.morgan`; `rust` | `person.`; `rust.planner`; `Rust` |
| `none-or-ref` | `none\|<ref>` | `none` | `None`; `20261209T1010Z-person.bob-p5q6r7` |
| `path-and-hash` | `<path> <sha256>` | `events/assets/6666666666666666666666666666666666666666666666666666666666666666.png 6666666666666666666666666666666666666666666666666666666666666666` | `events/assets/picture.png`; `events/../x 6666666666666666666666666666666666666666666666666666666666666666` |
| `copy` | `(?:<address>\|<name>)(?:, (?:<address>\|<name>))*` | `all`; `person.morgan`; `rust.planner, docs, owner`; `acme~rust.planner` | `rust,docs`; `rust.planner sess-1`; `Rust`; `` |
| `copy-all-among` | `all, [^\n]*\|[^\n]*, all\|[^\n]*, all, [^\n]*` | `all, rust`; `rust, all`; `rust, all, docs` | `all`; `rust`; `allan, rust`; `rust, small` |
| `addresses` | `<address>(?:, <address>)*` | `rust.planner`; `rust.planner, org.coordinator` | `rust.planner,org.coordinator`; `rust.planner sess-1` |
| `token-and-hash` | `[!-~]+ <sha256>` | `lane-4.r2 6666666666666666666666666666666666666666666666666666666666666666` | `lane-4`; `lane 4 6666666666666666666666666666666666666666666666666666666666666666` |
| `words-2` | `[!-~]+ [!-~]+` | `model-5 high` | `model`; `model 5 high`; `model  high` |
| `work-state` | `<repo-name>@<full-commit>\|[^@]+` | `workbook@950a7d8b4f3a6aa38cf0ef0685f88814a42701f5`; `pull request 9 open` | `workbook@950a7d8`; `workbook@950A7D8B4F3A6AA38CF0EF0685F88814A42701F5` |
| `time-like` | `[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}[^\n]*` | `2026-12-09T11:00:00Z`; `2026-12-09T11:00:00.5Z`; `2026-12-09T11:00` | `pull request 9 open`; `2026-12-09 release` |
| `rule-file` | `[!-~]+ (?:<repo-name>:<path>@<full-commit> sha256 <sha256>\|<repo-name>@<full-commit>)` | `style workbook@950a7d8b4f3a6aa38cf0ef0685f88814a42701f5` | `workbook@950a7d8b4f3a6aa38cf0ef0685f88814a42701f5`; `style workbook:docs/style.md@950a7d8b4f3a6aa38cf0ef0685f88814a42701f5` |
| `skill` | `<repo-name>:<path>` | `org:skills/code-review` | `org`; `org:skills/../x` |
| `person-address` | `(?:<name>~)?person\.<name>` | `person.morgan`; `acme~person.bob` | `rust.planner` |
| `answer` | `yes\|no\|option [A-E]\|words\|later <timestamp>\|talk` | `yes`; `option A`; `later 2026-12-10T09:00:00Z` | `Yes`; `option F`; `option a`; `later`; `later tomorrow` |

## 4. Rules that tie keys together, in the order in which they bar a key

- **`define.decision-ask`** (rules). An ask for a decision is a QUESTION whose to is the word owner, or whose to is the one address of a person and which carries the key kind. It carries kind, why, clarify and decide-by. On every other QUESTION none of kind, why, clarify, decide-by, for-team and the option keys stands. The key for-team stands only where from is a person.
  - Code `h-key-missing`: a key of the ask is missing.
  - Code `h-key-not-allowed`: a key of an ask for a decision on another hail.
  - Cases (15): `ask-to-a-person`, `clarify-barred-with-a-scope`, `decide-by-barred-and-malformed`, `decide-by-barred-and-twice`, `for-team-on-a-bot-ask`, `kind-on-a-question-to-a-bot`, `kind-retired-on-a-question-to-a-bot`, `options-not-judged-without-kind`, `owner-ask-decide`, `owner-ask-without-clarify`, `owner-ask-without-decide-by`, `owner-ask-without-its-keys`, `owner-ask-without-kind`, `owner-ask-without-why`, `why-on-a-plain-question`
- **`define.gate`** (rules). The key for stands on a QUESTION that a bot sends to another address than the word owner. The key urgent stands on a WARNING, on a QUESTION that carries the key for, and on an ask for a decision. The key harm-by stands only beside urgent.
  - Code: `h-key-not-allowed`.
  - Why: A bot asks its gate for the owner. A person, or whoever already writes to the owner, needs no such key.
  - Cases (7): `for-from-a-person`, `for-on-an-ask-to-the-owner`, `gate-question-urgent`, `harm-by-barred-and-malformed`, `harm-by-without-urgent`, `urgent-beside-a-barred-for`, `urgent-on-a-plain-question`
- **`define.options`** (rules). On an ask for a decision whose kind is decide, option-a and option-b stand, and the option keys that stand leave no gap: a letter that is missing before a letter that stands gives the fault at the missing key. They stand in the order of their letters: read from the top of the header, an option key whose letter comes before the letter of an option key already read gives the fault. On an ask whose kind is another word of its set, no option key stands. Where the kind is missing, stands on more than one line or is no word of its set, this rule says nothing of the option keys; their own rules still hold.
  - Code: `h-options`.
  - Cases (9): `options-b-c-a`, `options-c-a-b`, `options-not-sequential`, `options-on-allow-once`, `options-one`, `options-out-of-order`, `options-repeated`, `owner-ask-allow-once`, `owner-ask-five-options`
- **`define.clarify-order`** (rules). Where the keys raised-by and clarify stand on an ask for a decision and both values fit their form, the address of raised-by is the first address of clarify.
  - Code: `h-clarify-order`.
  - Cases (2): `clarify-gate-first`, `clarify-order-beside-a-scope`
- **`define.verdict-tier`** (rules). On a VERDICT whose verdict is ready, the key tier stands. On one whose verdict is another word of its set, it does not. Where verdict is missing, stands on more than one line or is no word of its set, this rule says nothing of tier; its own rules still hold.
  - Code `h-key-missing`: ready without a tier.
  - Code `h-key-not-allowed`: a tier beside another verdict.
  - Cases (4): `tier-barred-and-of-no-set`, `tier-beside-blocked`, `verdict-changes-requested`, `verdict-ready-without-tier`
- **`define.redaction-target`** (rules). A REDACTION names one thing. Where its re holds one reference, the key original-after stands and the key redacted-asset does not. Where its re is none, the key redacted-asset stands and the key original-after does not. Where its re holds more than one reference, that is the fault, it stands at re, and this rule says nothing of the two keys; their own rules still hold.
  - Code `h-key-missing`: the key of the target is missing.
  - Code `h-key-not-allowed`: the key of the other target.
  - Code `h-receipt-re`: re holds more than one reference.
  - Cases (7): `redacted-asset-barred-and-malformed`, `redaction-of-a-hail-with-an-asset`, `redaction-of-a-hail-without-original-after`, `redaction-of-an-asset`, `redaction-of-nothing`, `redaction-of-two-hails`, `redaction-of-two-hails-with-both-keys`
- **`define.original-after`** (rules). The lines of original-after hold either the word none alone, or one reference on each line and no reference twice. They are no more than the envelope allows lines of after.
  - Code `h-id`: none beside a reference, or a reference twice.
  - Code `h-limit-exceeded`: more lines than after may have.
  - Why: They restate the after lines of the hail that is redacted, so they follow the rule of after.
  - Cases (4): `original-after-none-beside-a-reference`, `original-after-sixty-five`, `original-after-twice-the-same`, `redaction-of-two-hails-with-malformed-keys`
- **`define.disclosure`** (rules). The keys disclosure-to and disclosure-until stand together; the fault stands at the one that is missing.
  - Code: `h-key-missing`.
  - Cases (2): `disclosure`, `disclosure-without-until`
- **`define.take-up`** (rules). The keys take-up and hand-back do not stand on one hail; where both do, hand-back is barred.
  - Code: `h-key-not-allowed`.
  - Cases (2): `hand-back-barred-and-malformed`, `take-up-and-hand-back`
- **`define.outcome`** (rules). The key outcome stands on a WARNING whose re holds a reference.
  - Code: `h-key-not-allowed`.
  - Why: It speaks of the act of a decision, which the warning names. That the reference names a decision is read from the record.
  - Cases (1): `outcome-without-a-reference`
- **`define.stop-subject`** (rules). A STOP carries the key subject on no more than one line.
  - Code: `h-stop-subject`.
  - Cases (1): `stop-two-subjects`
- **`define.session-distinct`** (rules). On a START and on a FORCED END, the value of session, where it fits its form, is not the session that stands in from.
  - Code: `h-session-distinct`.
  - Cases (2): `forced-end-own-session`, `start-own-session`
- **`define.decision-reason`** (rules). A DECISION whose answer is no or words has a body of one line at least; the fault stands at answer.
  - Code: `h-reason-required`.
  - Why: A no without a reason leaves the asker where it was.
  - Cases (3): `decision-no-with-reason`, `decision-no-without-reason`, `decision-words-without-reason`

## 5. Codes of the two files

They follow the envelope's codes, the vocabulary's before the rules'; this order is the order of faults at one location.

| Code | File | Exit | Meaning | Since |
|---|---|---|---|---|
| `h-reserved-marker` | vocabulary | 1 | a reserved marker stands where it may not | third edition |
| `h-record-marker` | vocabulary | 1 | a hail to the record is not addressed or counted as its marker asks, or another hail is addressed to the record | hail/2 |
| `h-rules-version-form` | vocabulary | 1 | a governing hail does not begin its body with the lines that state its spec and rules-version | hail/2 |
| `h-rules-version-unknown` | vocabulary | 2 | a governing hail states a rules-version this reader holds no file for | hail/2 |
| `h-retired` | vocabulary | 1 | a key or a value that hail has retired | third edition |
| `h-pointer` | vocabulary | 1 | the retired key pointer | third edition |
| `h-receipt-loop` | vocabulary | 1 | a receipt is asked for where none is owed | third edition |
| `h-value-form` | vocabulary | 1 | a value does not fit the form of its key | hail/2 |
| `h-brief-form` | vocabulary | 1 | the value of brief is no brief id and hash | third edition |
| `h-option-unknown` | vocabulary | 2 | a key that begins with option- and is no choice this reader knows | hail/2 |
| `h-ask-missing` | vocabulary | 1 | the marker requires an ask and none stands | third edition |
| `h-ask-forbidden` | vocabulary | 1 | an ask stands on a marker that takes none | third edition |
| `h-key-not-allowed` | rules | 1 | a key stands on a hail that may not carry it | third edition |
| `h-keyword-form` | rules | 1 | a value is no word of its set | third edition |
| `h-model-form` | rules | 1 | the value of model is not two words | third edition |
| `h-written-against-form` | rules | 1 | the value of written-against is no work state | third edition |
| `h-answer-form` | rules | 1 | the value of answer is none of the answers | third edition |
| `h-to-all` | rules | 1 | a hail to everybody that is no INFORMATION and no ADVICE | hail/2 |
| `h-options` | rules | 1 | the options of an ask are not option-a, option-b and so on, on an ask that takes them | third edition |
| `h-clarify-order` | rules | 1 | clarify does not begin with the bot that raised the need | third edition |
| `h-stop-subject` | rules | 1 | a STOP does not name one subject | third edition |
| `h-session-distinct` | rules | 1 | a session starts or ends itself by force | third edition |
| `h-reason-required` | rules | 1 | a decision that says no or words gives no reason | third edition |
| `h-receipt-re` | rules | 1 | the hail does not name what it answers as its marker asks | third edition |
| `h-signature-label` | rules | 1 | a signature block of a label this rules-version does not take | hail/2 |

## 6. What revision 4 held here and these files do not

- Lines 169 of revision 4, to tools: That a writer sorts the keys is a duty of the writing tool; a reader takes them in any order.
- Lines 216 of revision 4, to envelope: A key that begins with must- is the envelope's rule (define.unknown-key of the envelope).
- Lines 167, 297-300, 317, 319 of revision 4, to generated text: Headings and lines that introduce a table.
- Lines 184, 209 of revision 4, to the rules of the record's layout and of briefs, later in this file: That an asset lies under events/assets, is of a kind the record takes and bears its own hash in its name, and the form of a brief's id. The vocabulary keeps the generic form of both values.
- Lines 335-343 of revision 4, to the rules of replay, later in this file: What a receipt satisfies, withdrawal, duplicates, the effect of STOP and FORCED END: each reads more than one hail.
- Lines 174 of revision 4, dropped: The key answers-legacy. The Owner's ruling of 8 Dec 2026: all existing hails are archived, and hail/2 reads no earlier edition.
