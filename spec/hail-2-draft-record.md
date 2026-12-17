# hail/2 draft: the rules of a record. So far: the governing chain and the keys; signing and vouching; matters; asks, decisions and who holds an act of hailing; sessions and usage; submissions, verdicts and merge claims

Generated from the part of `rules-1.toml` that reads a record. Never edited by hand. It binds nobody: the cases bind, then the entries.

**Status.** Draft, not locked, not in force; the rules file, Layer 2, version 1. This text says which GOVERNANCE and SELF-GOVERNANCE hails of a record stand, which keys are in force, and of every other hail whether its sender is of the record and a signature covers it; what a hail does to a matter; how asks are decided, claimed, expired and withdrawn, what is owed, and who holds an act of hailing; which sessions run and which checkpoints of usage count; which submissions, verdicts and merge claims stand; where the file of a hail lies; what a commit with two parents and a file that changes are worth; what a REDACTION takes and what a tombstone is; which profile a subject has; and when a reader halts for a branch that was rewritten. It does not judge the tier of a change or a merge commit: the part on what is read off a code repository does. It does not judge the checkpoints in a tree, a filing or the sources of a hail: the part on the tree of a record does, by checks that replay never asks.

## 1. How a record is read, signatures, and the keys in force

- **`define.record`.** A record is read at a head: the commits from the first commit of its branch to the head, each the one parent of the next. Its hails are the files under events. Replay is the reading of a record at a head. It reads the commits, their files and the pin of the reader, and nothing else: no clock, and no name and no time that a commit states.
  - Why: Two readers of the same commits give the same result, today and in ten years.
- **`define.landing`.** A hail lands at the first commit whose tree holds its file, and is read as that file stood there. Hails are read in the order of landing: commit by commit; within one commit a hail comes after every hail of that commit that its after lines name, and otherwise the hails of a commit stand in the order of the bytes of their paths. An after line names one file at most: the file that holds that id (define.lands-once), where the hash the line names is the hash of that file. A file whose id another file holds waits for nothing, and nothing waits for it: it stands after every other file of its commit, such files among themselves in the order of the bytes of their paths.
  - Cases (10): `child-with-the-earlier-path`, `first-commit-holds-more-than-the-first-hail`, `hail-in-the-commit-of-the-own-hail-that-gives-its-key`, `hail-named-by-the-governing-hail-of-its-commit`, `own-hail-first-in-the-commit-that-retires-its-key`, `own-hail-in-the-commit-that-retires-its-key`, `own-hail-names-the-hail-that-retires-its-key`, `second-file-does-not-delay-a-hail-that-names-the-first`, `second-file-of-other-bytes-holds-back-no-hail-that-names-it`, `second-file-of-other-bytes-in-the-commit-of-the-first-holds-back-no-hail`
- **`define.ancestors`.** The parents of a hail are the hails of the record that landed before it and that its after lines name, each by its id and the hash of its file. The ancestors of a hail are its parents and the ancestors of its parents. A hail that lands later is no parent, whatever names it. They are read off the files as they landed, whatever stands and whatever is void. A file whose id another file holds (define.lands-once) is no parent. Of a file whose own reading did not pass, be it void or not judged, the after lines are read as its id is read (define.name-of-a-file): among the header lines before the line of sources, each line that is after, a colon, one space and one reference names the hail of that reference, and no other line names anything. Of such a file replay reads its id, these lines, and whether it is a GOVERNANCE hail that is not judged (define.later-version), and nothing else: for every other entry it is a hail of no marker, and its sender and what it names in re or in supersedes count for nothing.
  - Why: A hail can name the hash of a file that is not filed yet. Were that a parent, a later commit could change what an earlier hail was found to be.
  - Cases (2): `cut-names-an-ancestor-of-a-parent`, `turns-run-through-a-file-void-by-its-own-reading`
- **`define.own-reading`.** Every hail of a record is first read as one hail, by the parts of this file before this one. A hail whose reading gives a fault is void, with the first code of that reading. A hail whose reading is not judged is not judged in the record, and counts for nothing there.
  - Cases (5): `hail-with-a-fault-of-its-own`, `later-hail-with-a-fault-of-its-own`, `optional-signing-enforced-with-a-person-without-a-key`, `signed-hail-at-the-cap-and-one-byte-over`, `unsigned-kind-changed`
- **`define.lands-once`.** An id is of one file of a record. Of the files whose id can be read (define.name-of-a-file) and that bear one id, one holds it: the file that lands at the earliest commit, and among the files that land at one commit the one whose path comes first in the order of the bytes. Who holds an id is read off the commits and the paths alone, before the order of landing within a commit and before any reading. Every other file with that id counts for nothing, wherever it lies and whatever it holds, the same bytes too: it is void, its own reading is not asked, it stops no reading, it is in no tie, no reference and no after line names it, and no hail waits for it (define.landing). This is asked of every file that stands before the reading stops (define.later-version).
  - Code: `h-id-duplicate-path`.
  - Why: Were a second file judged afresh, the bytes of a void hail, filed again, could stand, and a copy of a governing hail could tie with it. An id that is spent stays spent: who means to send a hail again gives it a new id. Who holds an id is not asked of the order in which the files of a commit are read: a second file that a hail names could then hold that hail back, and so change what is found for another.
  - Cases (14): `governing-hail-and-its-copy-in-one-commit`, `hail-and-its-copy-in-one-commit`, `hail-filed-twice`, `of-two-files-in-one-commit-the-first-by-path-holds-the-id`, `of-two-files-of-one-commit-the-first-path-holds-the-id-wrong-as-it-is`, `refused-file-holds-its-id`, `second-file-in-the-commit-where-the-reading-stops`, `second-file-of-a-later-version-stops-no-reading`, `second-file-with-the-id-and-other-bytes`, `the-file-at-the-earlier-path-holds-the-id-and-names-the-other-in-vain`, `the-file-that-holds-the-id-waits-and-keeps-it`, `tombstone-that-is-the-second-file-of-its-id`, `void-hail-filed-again-after-its-key-is-given`, `void-own-hail-filed-again`
- **`define.later-version`.** Where the own reading of a GOVERNANCE hail, or of any file under events/governance, is not judged, as where a governing hail states a rules-version the reader holds no file for, or where a file is of an edition or a form the reader does not read, that file and every hail after it in the order of landing is not judged, with the first cause of that reading, and the state of the record is the state before it. Whether a file whose own reading is not judged is a GOVERNANCE hail is read as its id is read (define.name-of-a-file): it is one where, among the header lines before the line of sources, a line is marker, a colon, one space and GOVERNANCE. Where it lies is not asked then.
  - Why: A reader that cannot read a governing hail does not know the state of the record from there on, and a file it cannot read at all may be one. It must not judge by the state before, and must not guess whether the change was rightly made.
  - Cases (12): `file-of-another-edition-among-other-hails`, `file-of-another-edition-among-the-governing-hails`, `file-with-a-second-marker-line-that-says-governance-stops-nothing`, `governing-hail-of-a-later-version`, `governing-hail-of-a-later-version-among-the-other-hails`, `hail-that-is-not-judged-among-the-governing-hails`, `hails-around-a-governing-hail-of-a-later-version`, `later-version-between-two-in-one-commit`, `sealed-upgrade-halts-cleanly`, `two-empty-files-around-the-stop`, `two-equal-files-of-another-edition-around-the-stop`, `void-governing-hail-among-the-other-hails-stops-nothing`
- **`define.first-not-judged`.** Where the own reading of the first hail of the record is not judged, nothing of the record is judged: replay halts with the first cause of that reading.
  - Why: A file of another edition, or under rules the reader does not hold, is not known to be wrong. The halt says that the reader cannot judge, not that the record is broken.
  - Cases (2): `first-hail-of-a-later-version`, `first-hail-of-another-edition`
- **`define.replay-result`.** Replay gives one verdict for the record at the head: read, or halt with one code, where nothing of the record is judged. Where it reads, it gives the id of the record; the commit before which the reading stopped, where it stopped before a commit with more than one parent (define.merge-in-a-record); the paths under events that a later commit changed or took away (define.never-changes), in the order of those commits, each with its commit and with whether it was changed or taken away; the redactions that stand (define.redaction-does), in the order in which they landed, each REDACTION named by id and hash, with what it takes, the hail as a hail names another or the picture by its path and hash; the profiles of the record (define.profile-does), subject by subject, each with the PROFILE that is its profile, named as a hail names another; for every file that is read, whatever it is, in the order of landing, named by its id and the hash of its file, or by its path and that hash where its id cannot be read (define.name-of-a-file), whether it stands, is void with one code, or is not judged with its cause; for a void hail the hail that made it void, where one did: the governing hail that revoked a key, the hail it named and that has fallen, the SELF-GOVERNANCE hail that gave its keys and fell (define.cover-falls), or the first other hail of its tie; for a hail that is no GOVERNANCE and no SELF-GOVERNANCE hail and that stands, how it is covered: signed by its sender, vouched for by a filer, or unsigned, and, where it is signed or vouched for, who covers it and the keys whose signatures on it count, each as the hail that gives it writes it; the head of the governing chain; the standing SELF-GOVERNANCE hail of each person; and, where the head names root keys, the active keys of every holder at the head, each as the hail that gives it writes it, with its namespaces; and the matters of the record in the order in which they were opened, each named by its opening hail, with its name, its title, its team, its parent, the matters it serves and its tags in the order in which they came, and whether it is open or closed, each as the hails that count at the end say it (define.matters-there); the asks for a decision of the record in the order in which they landed, each named by the id and the hash of its hail, with how it stands, as open, closed, expired or withdrawn, the decision in force for it, the WILCO that has claimed that decision, whether that decision has lapsed, and the member who has taken the ask up; the stops in force, in the order in which they landed, each named so; whether the principal of the organisation's team is away; and what is owed (define.owed), hail by hail in the order of landing, for each hail those it is to in the order of its to, and for each of them what they owe, in the words received, then answer, wilco or done, and after them, for an ask for a decision that is open and that somebody decides, the word decision with those who decide it, named as the word owner or as the one person; the sessions that are running (define.sessions-there), in the order in which their STARTs landed, each with its bot, its value of session, its START, named by id and hash, and the matters it holds in the order in which its CLAIMs of them landed; and the checkpoints of usage that count and are not withdrawn (define.usage-adds), in the order of landing, each named by id and hash, with its bot and its session, the sender who declared it, its mode, its matter and what it names in re, its time, what it adds, model by model and counter by counter, and its marks; and the submissions of the record (define.submission-does), in the order in which they landed, each submission named by id and hash, with the head it pins, as its first source writes it, the matter it names, whether it is withdrawn, the verdicts on it that are in force and say ready, in the order in which they landed, and the merge claim on it, where one stands, each of these named as a hail names another. Who holds an act of hailing is asked of what replay gives at the head (define.holds).
  - Cases (1): `lists-are-in-the-order-of-landing`
- **`define.signature`.** A signature block of the label SSH holds, in base64 over its lines and in the one form base64 gives them: the six bytes SSHSIG; the number 1 in four bytes, the highest first; then, each as a length in four bytes, the highest first, and that many bytes, a public key, a namespace, a reserved field that is empty, the name of a hash, and a signature; and nothing after them. The public key is of a type that define.public-key permits and holds what that entry says. The name of the hash is sha512. The signature holds the name of the type of the key and 64 bytes. The bytes signed are the six bytes SSHSIG and then, each with its length, the namespace, the empty field, the name of the hash, and the SHA-512 of the bytes that define.signed-bytes names. A block verifies where all of this is so and the 64 bytes are the key's signature of the bytes signed by Ed25519, held strictly: the number S is below the order of the group; the key and the point R stand in their one encoding; neither the key nor the point R is of small order; and the equation holds without the cofactor. A block that does not verify counts for nothing; it is no fault of the hail.
  - Why: A signature that one reader takes and another refuses would split the record. The strict form leaves one reading, and it is the one a strict library gives.
  - Cases (1): `unsigned-hail-with-a-block-that-does-not-verify`
- **`define.signature-security-key`.** For a key of the type whose name begins with sk, the signature holds after its 64 bytes one byte of flags and a counter of four bytes, the highest first, and nothing more. The bytes the key signs are the SHA-256 of the application of the key as the block holds it, the byte of flags, the counter, and the SHA-256 of the bytes signed that define.signature names. The lowest bit of the flags, which says that a person was present, is set.
  - Cases (1): `root-hail-security-key-with-presence-and-verification`
- **`define.key-of-a-block`.** A block is of a key where the public key it holds is that key as a hail writes it: the type, the 32 bytes and, for a key of a security key, the application. Whether two keys are the same key is asked of the type and the 32 bytes alone, as define.key-unique says.
  - Why: A security key signs for one application. A signature made for another application is not a signature of the key that was enrolled; yet a key does not become another key, free of its revocation, by naming another application.
  - Cases (1): `key-written-by-a-void-hail-with-another-application`
- **`define.signs`.** A hail is signed by a holder in a namespace where one of its blocks verifies and names that namespace, and the block is of a key of the holder that is active where the hail lands and takes that namespace. Any other block of the hail changes nothing.
  - Cases (3): `person-hail-signed-with-two-keys`, `person-hail-with-a-block-of-nobody`, `root-hail-with-a-block-that-verifies-nothing-beside-a-good-one`
- **`define.proof-of-possession`.** A hail proves a key where one of its blocks verifies, is of that key as the hail writes it, and names the namespace hail-governance. The namespaces the key is given play no part in it.
  - Why: Whoever adds a key shows that they hold its private half, so that nobody enrols a key of another.
  - Cases (1): `spare-added`
- **`define.governing-state`.** The governing state where a hail lands is the body of the last GOVERNANCE hail that stands and landed before it; the head is that hail. The standing SELF-GOVERNANCE hail of a person there is the last SELF-GOVERNANCE hail of that person that landed before it, stood where it landed and has not fallen.
  - Cases (2): `own-hail-after-a-fall-names-the-hail-before`, `unsigned-hail-from-a-new-owner`
- **`define.active-keys`.** Where the governing state names root keys, the active keys of a person are: for the root holder, the root keys, each for the three namespaces hail, hail-decision and hail-governance; the first key of the person, for the namespaces it lists; and the keys of the person's standing SELF-GOVERNANCE hail, for the namespaces each lists. The active key of a bot is its signing key, for the namespaces it lists, and for hail alone where it lists none. A key that the governing state gives to a holder, or lists as retired or as revoked, is no active key of anybody by a SELF-GOVERNANCE hail. Where it names none, nobody has an active key.
  - Cases (2): `governing-hail-gives-an-own-key-to-a-bot`, `governing-hail-retires-an-own-key`
- **`define.retirement`.** A key that the governing state's table of retired keys lists is inactive, for every holder, from where the first standing hail that lists it lands. A key that a person's own table of retired keys lists is from there no key of that person's own. What a key signed before stands.
  - Cases (2): `governing-hail-gives-a-key-a-person-retired`, `own-hail-before-its-key-is-retired`
- **`define.revocation`.** A key that the governing state's table of revoked keys lists is distrusted. From where the first standing hail that lists it lands it is inactive, for every holder; and a signature it made on a hail that landed before that counts no more, but for the hails that the cuts of its entries in that hail name, and their ancestors.
  - Why: A stolen key may have signed before the theft was seen. The cut names the last hails its holder stands by.
  - Cases (3): `own-hail-an-ancestor-of-the-cut`, `own-hail-kept-by-the-cut`, `own-hail-signed-twice-and-one-key-revoked`
- **`define.falls`.** A SELF-GOVERNANCE hail that stood falls where a revocation lands after it and leaves it no signature of its sender that counts. A hail that names in supersedes a hail that has fallen falls with it. A fallen hail is void from there on, and the standing hail of its sender is again the last one that has not fallen. A hail that was void where it landed stays void, whatever lands later.
  - Why: What a reader found for a hail changes in one way alone as the record grows: a standing hail may fall. Nothing that was void comes back.
  - Cases (5): `own-chain-after-a-revoked-hail`, `own-hail-falls-with-the-hail-it-named-in-its-commit`, `own-hail-signed-by-a-key-revoked-later`, `void-duplicate-stays-void-when-the-first-falls`, `void-own-hail-stays-void-when-another-falls`
- **`define.record-id`.** The id of a record is the SHA-256 of the file of its first hail. A copy of the repository under another name or at another place is the same record; another first hail is another record.
  - Cases (1): `pin-holds`
- **`define.pin`.** A reader may hold a pin of a record: the id of the record, and its first root keys. The first root keys are the root keys of the first GOVERNANCE hail that stands and names root keys. Where the id of the record is not the pinned id, nothing of the record is judged. Where the pin holds root keys and the record has first root keys, and they are not the same keys, each as it is written with its application, nothing of the record is judged; the order in which they are written plays no part.
  - Code: `h-record-pin`.
  - Why: A record that was reset behind the reader's back is another record. No reader follows such a reset by itself; a person pins the record again.
  - Cases (9): `pin-holds-after-a-root-key-changed`, `pin-holds-the-root-keys-named-with-optional-signing`, `pin-holds-where-root-keys-were-named-later`, `pin-of-another-record`, `pin-of-another-record-whose-head-is-gone`, `pin-of-other-first-root-keys`, `pin-of-other-root-keys-named-with-optional-signing`, `pin-root-key-of-another-application`, `pin-with-root-keys-before-signing`
- **`define.has-cover`.** In a governing state that names root keys, a person has cover who is its root holder or has a first key there, and a bot has cover that has a signing key there or whose home is a team that names a filer there. In a governing state that names no root keys nobody has cover.
  - Why: Who has cover is read off one governing body. A sender that has cover is held to a signature; one that has none may be heard unsigned while signing is optional.
  - Cases (3): `one-of-two-filers-leaves-the-list-and-cover-is-kept`, `optional-bot-of-a-persons-home-is-heard-unsigned`, `optional-bot-without-key-or-filer-is-heard-unsigned`
- **`define.namespace-of-a-marker`.** The namespace of a hail is that of its marker: hail-decision for a marker of the set namespace-decision, hail-governance for a marker of the set namespace-governance, and hail for every other marker. A signature in any other namespace, such as the one in which a commit is signed, covers no hail.
  - Why: A key says what it may sign. A signature made to send a message is no decision, and none to govern.
  - Cases (3): `decision-signed-in-its-namespace`, `optional-decision-of-a-person-with-a-key`, `redaction-signed-in-its-namespace`
- **`define.name-of-a-file`.** The id of a file can be read where the whole file is UTF-8, its first line is the opening line of this edition, its closing line stands, a line of sources stands before that, and among the header lines before the line of sources one line alone begins with id and a colon, and that line is id, a colon, one space and a value of the pattern id. Such a file is named by that value. Every other file is named by its path, whether or not it stops the reading. Two files are two files, whatever they hold: each has its own result, also where both are named alike.
  - Why: A result must name each file one way that every reader finds. An id taken from a broken header, or from a line that is no header line, is none.
  - Cases (9): `file-of-another-edition-among-the-hails`, `file-that-is-not-utf-8`, `file-with-an-id-line-in-its-body-alone`, `file-without-its-closing-line`, `hail-with-an-id-line-that-is-no-header-line`, `hail-with-an-id-that-is-no-id`, `hail-with-two-id-lines`, `hail-without-an-id-line`, `two-files-of-one-hail-around-the-stop`
- **`define.committer`.** A commit is how a hail is brought, and never proof of anything. Replay reads no author and no committer of a commit, and not who pushed it, and asks nobody's right to file: whoever made the commit that brought a hail, the hail is held to what its own file holds and to where it lands. Nothing in the record proves who sent a hail that stands unsigned: the rights of the repository alone guard it.
  - Why: A commit names whom its maker likes. What every reader can check is the signature in the file. Who may push is the repository's to guard, and a tool's to ask before it files.
  - Cases (1): `one-commit-brings-the-hails-of-four-senders`
- **`define.signer`.** Who proves a hail is its signer: the sender itself, where a block of the sender's own key verifies (define.covered); or, for a bot that has no signing key, one filer of its team, where that filer's block verifies (define.vouched). The signer is read off the file of the hail and the governing state where it lands, and off nothing of the commit (define.committer).
  - Why: The Owner's word of 11 Dec 2026: who commits, who signs and who vouches are three things. Several filers may bring the hails of one team; each hail has one signer.
  - Cases (2): `two-filers-sign-their-own-hails`, `two-filers-sign-their-own-hails-in-one-commit`
- **`define.vouched`.** Where the sender is a bot that has no signing key in the governing state where the hail lands, and the bot's home is a team that names filers there, one of those filers covers the hail in the bot's place: the filer signs the bytes of the bot's frame as they stand, and the hail is vouched for, not signed. Exactly one filer of the team does so: the hail is covered where one filer of the team, and no second, has an active key of which a block of the hail is, in the namespace of the hail. Where no filer of the team has, or two or more have, nobody covers the hail. A block of anybody else counts for nothing, as on every hail. Nobody but a filer of its team covers the hail of such a bot; where its home is a person, or a team that names no filer, nobody does. No filer covers the hail of a bot that has a signing key, another filer among them, and no key of a person covers the hail of a bot. Which filers a team names is asked where the hail lands: a filer that the team names no more covered what it vouched for while it was named.
  - Why: A bot without a key cannot sign. One filer of its team, which the record names, answers with its own key for what it files; two that answer for one hail would leave open who did. Nobody answers for a bot that can sign for itself.
  - Cases (5): `blocks-beside-the-block-of-one-filer`, `filer-taken-off-the-list-and-what-it-vouched-for`, `filer-whose-grant-ended-still-covers-its-team`, `two-filers-vouch-for-the-bots-of-their-team`, `unkeyed-bot-hail-vouched`
- **`define.cover-falls`.** A hail of this pass that stood signed or vouched for falls where what lands after it leaves it no signature that counts. A hail that stood unsigned leans on no signature and does not fall. A signature that counted where the hail landed counts no more where a hail that lands later revokes its key and no cut of that key's entries keeps the hail (define.revocation); or where its key was a key of the person's own and, the fallen SELF-GOVERNANCE hails taken out (define.falls), the person's standing hail before the hail does not give that key for the namespace of the hail. A signature that did not count where the hail landed never counts. The last signatures of a hail that counted go where one governing hail lands. Where that governing hail revoked the key of one of them and no cut of that key keeps the hail, it is the hail that made the hail fall. Otherwise it is the SELF-GOVERNANCE hail that gave their keys until then and fell there: of the SELF-GOVERNANCE hails of the person that landed before the hail and stood where they landed, the last that had not fallen before that governing hail landed. A fallen hail is void from there on. A hail that was void where it landed stays void, whatever lands later.
  - Why: A stolen key is distrusted for what it signed before the theft was seen, and so is a key that only a stolen key had given. What was never trusted does not become so because something else fell.
  - Cases (19): `bot-hail-signed-by-a-key-revoked-later`, `cut-keeps-a-hail-from-the-revocation-and-not-from-the-fall`, `cut-names-a-hail-and-not-the-own-hail-that-gave-its-key`, `hail-by-a-key-of-an-own-hail-that-falls`, `hail-by-a-key-the-own-hail-before-also-gave`, `hail-by-a-key-whose-namespace-a-fallen-own-hail-gave`, `hail-kept-by-the-cut`, `hail-whose-own-hail-the-cut-keeps`, `hail-whose-two-keys-are-revoked-one-after-the-other`, `hail-with-a-second-signature-that-counts`, `hails-fall-with-the-second-own-hail-that-falls`, `hails-kept-as-ancestors-of-the-cut`, `hails-signed-by-a-key-revoked-later`, `hails-stand-by-the-own-hail-before-when-the-later-falls`, `key-of-a-former-filer-revoked`, `revocation-takes-a-first-key-and-the-key-of-an-own-hail`, `revocation-takes-one-key-and-fells-the-own-hail-of-the-other`, `revocation-takes-the-key-and-fells-the-own-hail-that-gave-it`, `unsigned-hail-does-not-fall`
- **`define.matter`.** A matter is a unit of work of a record. A hail of the pass matters that carries matter-name and matter-title and no matter opens one. The matter is named as another hail names that hail: by its id and the hash of its file. Its short name is the six characters that end the id. The opening hail is of its own matter; every other hail of that pass that carries matter is of the matter it names. A GOVERNANCE and a SELF-GOVERNANCE hail are of no matter: the rules before this one judge them, and what such a hail names by matter is not asked for here. A matter has a name, a title, in an organisation's record a team, at most one parent, the matters it serves, its tags, and it is open or closed.
  - Why: Work is found by what it is called and by the hail that began it. The name of that hail never changes, whatever the matter is called later.
  - Cases (3): `governing-hail-is-of-no-matter`, `matter-opened-with-the-grant-of-its-team`, `matters-of-a-personal-record`
- **`define.matters-there`.** Which matters are there where a hail lands, and what each of them is, is worked out from the hails of the pass matters that landed before it, in the order of landing. A hail counts in this only where it stands there: the rule matter let it stand where it landed, and it has not fallen before this hail lands. A hail falls where the governing hail lands that leaves it no signature that counts; which hail is named as the one that made it fall, and where that one landed, is not asked here (define.cover-falls). A hail that counts and is of a matter that is not there does nothing. The matters of the record are those that are there after its last hail. Where a hail has fallen, the matters are what the hails that still count say, and none of those hails is judged again. A matter may then have a parent, or serve a matter, that is not there; two matters may bear one name; and the links may close a circle. Each stays so until a hail changes it; a served matter that is not there stays among those a matter serves, since no hail takes a link away (define.matter-does).
  - Why: What a hail did to a matter is as good as the hail. A matter that was opened, closed or tagged under a stolen key is undone where the revocation takes that hail. What was void where it landed stays void, whatever is undone later. And what stood where it landed is not voided because another hail fell: replay does not take back a link, a name or a matter that nobody is distrusted for. The facts of the rule ask only about what a hail itself does, so that what a fall leaves stops no other work and can be put right by one hail.
  - Cases (4): `circle-left-by-a-fall-stays-in-the-matters`, `links-left-by-a-fall`, `matter-falls-with-its-opening-hail`, `matter-falls-with-the-own-hail-that-gave-its-key`
- **`define.matter-does`.** A hail that the rule matter lets stand does this. One that opens a matter gives it its name, its title, its team, its parent, the matters it serves and its tags, and the matter is open. One that is of a matter and carries matter-status closed closes it; with open it opens it again. matter-title gives it another title, matter-name another name, matter-parent another parent, or with the word none no parent; each matter-serves adds a matter it serves, and each matter-tag adds a tag. Links and tags only grow: no hail takes one away. A hail that says what is so already changes nothing and asks no right.
  - Why: A tag such as security, once set, must not be taken off by a later hand; and a link that was followed must still be there.
  - Cases (3): `hanging-parent-taken-away`, `matter-changed`, `matter-closed-and-opened-again`
- **`define.grant-in-force`.** A grant that carries no until is in force. A grant that carries until is in force where a hail lands while the matter it names is there and has not been closed there: no hail that counts there has closed it (define.matters-there), whether or not another has opened it again. Where that matter is not there, the grant is not in force.
  - Why: A grant given for one piece of work ends with the work, for good: opening the matter again brings no grant back. It is read where the hail lands: a closing that lands later voids nothing that was rightly done before.
  - Cases (2): `grant-ends-with-its-matter`, `grant-until-a-matter-of-another-team`
- **`define.copy-asks-nothing`.** The key copy names who else is shown a hail. It asks nothing of them: one who is named in it owes no answer and no receipt. It keeps no ask open and closes none. A QUESTION is an ask for a decision by its to and its keys, never by its copy. Replay finds for a hail that carries the key what it finds for the same hail without it. Whether a name in it is a team of the record, and whether an address in it is of the record, is not asked here: the tool that sends holds both against the record.
  - Why: A copy is for the eye. Were it to oblige or to change what stands, a sender could bind those it merely told. By the Owner's word of 10 Dec 2026.
  - Cases (1): `copy-asks-nothing-of-replay`
- **`define.redaction-does`.** From where a REDACTION that stands lands, the hail it names is redacted. Where that hail stood until there, it is void from there on with the code of this entry, and the REDACTION is the hail that made it so. It is then as a hail that has fallen (define.cover-falls, define.matters-there, define.asks-there): it is there for no hail that lands after the REDACTION; what it did to a matter, an ask, a decision, a session or a checkpoint of usage counts no more from there on; nothing is judged again, and a hail that stood where it landed is not made void because a hail it names is redacted later. Where the hail had fallen before the REDACTION landed, or was void where it landed, it keeps that result. A redacted hail keeps its id and its place in the order of landing: its after lines are read, and a reference to it names it still. What a REDACTION took stays taken, whatever lands later: a REDACTION whose own signature counts no more gives nothing back. A REDACTION that names a picture takes that picture. What replay gives lists the redactions that stand. A redaction takes nothing from the id of a hail and from the name of its file: who sent it and when stays readable.
  - Code: `h-redacted`.
  - Why: One rule for every way a hail stops counting: what was done while it stood stays done, and nothing builds on it afterwards. The order of landing does not change, so no later hash breaks.
  - Cases (10): `ask-that-is-redacted-is-asked-no-more`, `redacted-opener-leaves-its-matter-not-there`, `redaction-by-the-root-key-takes-a-hail`, `redaction-in-a-channel-by-the-root-key-of-its-host`, `redaction-in-the-commit-of-the-hail-it-names`, `redaction-of-a-file-that-was-refused-in-its-own-reading`, `redaction-of-a-hail-that-had-fallen`, `redaction-of-a-hail-that-was-void-where-it-landed`, `revocation-after-a-redaction-names-the-redaction`, `what-named-a-hail-before-its-redaction-stands-and-what-names-it-after`
- **`define.tombstone`.** A tombstone is a file of the form tombstone, the one named form that this file of rules reads: its first line is the opening line of this edition, a space and the word tombstone, and its last line the closing line, a space and that word. Between them it holds, in this order and nothing else: one line id; one line original-sha256, with 64 lower-case hex digits; the lines of after, as a hail has them, the word none or one reference a line, none twice and no more of them than a hail may have (limit.after); and one line redacted-by, with a reference. It stands for the hail whose id it states. It holds that id (define.lands-once), and a reference names it by that id and the hash it states, whether or not it counts; its after lines are read for the order of landing. It counts where it lies at a path of a hail that is no GOVERNANCE, SELF-GOVERNANCE or REDACTION hail (define.path-of-a-hail), and a REDACTION that stands, wherever on the chain it lies, names its id and the hash it states and is the REDACTION that redacted-by names. A tombstone that counts is void with the code of a redacted hail (define.redaction-does), by that REDACTION; every other tombstone is refused with the code of this entry, wherever it lies: no fault of the layout is made of a tombstone. A tombstone does nothing. Where a later commit turns the file of a hail into the tombstone of that hail, the path is not named among the paths that were changed (define.never-changes): the tombstone states the id of that hail, the hash of its file and its after lines as the hail has them, and the REDACTION that it names stands by that commit and takes that hail. So the tombstone of a hail is one sequence of bytes, and a path that holds it is not changed again without being named. So too where a later commit takes a picture away that such a REDACTION names.
  - Code: `h-redaction-invalid`.
  - Why: After an erasure the bytes of the hail are gone from every commit. What the order of landing and the references of other hails need of it stays in the tombstone, and nothing else of it does.
  - Cases (18): `file-of-the-form-tombstone-with-more-after-lines-than-a-hail-may-have`, `picture-taken-away-before-its-redaction-lands`, `tombstone-alone-on-the-chain`, `tombstone-in-a-channel`, `tombstone-in-place-of-a-redacted-hail`, `tombstone-in-place-that-is-changed-again`, `tombstone-in-place-that-states-another-hash`, `tombstone-in-place-that-states-other-after-lines`, `tombstone-of-a-checkpoint-of-usage`, `tombstone-of-a-profile`, `tombstone-on-the-chain-that-names-another-redaction-than-its-own`, `tombstone-put-in-place-before-its-redaction-lands`, `tombstone-put-in-place-by-the-commit-of-its-redaction`, `tombstone-that-names-another-redaction-than-its-own`, `tombstone-that-no-redaction-allows`, `tombstone-under-the-folder-of-governing-hails`, `two-tombstones-in-a-personal-record`, `two-tombstones-in-a-personal-record-that-name-each-other-s-redaction`
- **`define.ask-for-a-decision`.** In a record an ask for a decision is a QUESTION of the pass asks that the rules of one hail read as one (define.decision-ask): its to is the word owner, or its to is one person and it carries kind. It is named as another hail names that hail: by its id and the hash of its file. It is open from where it lands until a hail closes it.
  - Cases (1): `question-to-one-person-is-an-ask`
- **`define.asks-there`.** Which asks are there where a hail lands, and how each of them stands, is worked out from the hails of the pass asks that count for it, commit by commit and, within each commit, turn by turn (define.turns): first the commits before its own, each with all its turns; then the earlier turns of its own commit. In every commit, the earlier ones too, a hail of a later turn comes after the hails of the earlier turns, wherever its file lies; the hails of one turn are taken in the order of landing. A hail counts in this only where it stands there: the rules of this pass let it stand, and it has not fallen for this hail. A hail has fallen for another hail where the governing hail that made it fall is of a commit before that other hail's own, or of an earlier turn of its commit (define.matters-there says where a hail falls). Of the hails of its own turn, and of the later turns of its commit, a hail finds nothing, wherever their files lie: what it names of them is not there for it, and it does nothing to them. So a hail that answers, decides, claims, takes up, hands back, expires or withdraws a hail of its own commit names that hail in after. The hails of one turn that stand can be read in any order, and what is there after them is the same: no two of them change one ask, one decision or one other hail (define.close-tie); two that speak of the principal say the same; and what an answer closes stays closed, whichever comes first. The asks of the record are those that are there after its last hail.
  - Why: What a hail did to an ask is as good as the hail. A decision signed with a stolen key is undone where the revocation takes that hail, and the ask stands as the hails that still count leave it.
  - Cases (2): `decision-falls-with-its-key`, `talk-of-a-later-turn-that-lies-before-the-take-up-and-a-decision-in-the-next-commit`
- **`define.turns`.** In the pass asks the hails of one commit are read in turns. A hail is of the first turn where none of its parents landed in its own commit (define.ancestors), and else of the turn after the last turn among those parents. The turns are read off the files as they landed, whatever stands and whatever is void. The hails of one turn are read as sent at once: each is held against what the commits before and the turns before have left (define.asks-there), none of them finds what another of them does, and the bytes of their paths decide nothing between them. The turns, and not the place of a file among the files of its commit, say what a hail finds: of the asks, and likewise of the governing state, of the matters and of which hails have fallen. Where a rule or a fact of this pass asks what is so where a hail lands, and where an entry says what a hail of this pass does where it lands, it asks what the commits before its own and the turns before its own have left: a governing hail, a hail that changes a matter, and a governing hail that makes a hail fall, of its own turn or of a later one, are not there for it, wherever their files lie. The turns say which of these are there for a hail, and nothing more. Of the GOVERNANCE hails that stand and are there for it, the one that landed last gives the governing state (define.governing-state), whatever the turns of the others. The matters are worked out from the hails that count and are there for it, in the order of landing (define.matters-there), whatever their turns; a hail of a matter that is not there for it does nothing. None of them is judged again. The passes before this one are not read in turns: each of them judges a hail by the place of its file (define.landing), and gives what it gives so.
  - Why: Nothing in a record says which of two files of one commit was meant to come first, but an after line: there every hail names what its sender knew when writing it. A hail that builds on a hail of its own commit names it, and is read after it. Where neither names the other, neither came first, and the names of two files must not choose between them. Read by the order of paths alone, a third file between two hails could change which of the two stands.
  - Cases (21): `ask-decision-and-claim-in-one-commit`, `away-of-a-later-turn-is-the-last-word`, `checkpoints-beside-the-governing-hail-that-takes-the-team-from-their-sender`, `claims-beside-the-governing-hail-that-makes-the-start-of-their-session-fall`, `decision-beside-the-governing-hail-that-makes-its-sender-an-owner`, `decision-beside-the-governing-hail-that-makes-the-decision-in-force-fall`, `decisions-of-three-turns-beside-a-key-revoked-in-the-commit`, `forced-ends-beside-the-governing-hail-that-makes-their-stops-fall`, `governing-hails-of-two-turns-that-landed-in-another-order`, `grant-in-force-again-when-the-hail-that-closed-its-matter-falls`, `hail-finds-nothing-of-its-own-turn`, `hail-of-a-later-turn-finds-what-the-earlier-did`, `hails-of-one-matter-of-two-turns-that-landed-in-another-order`, `receipt-beside-the-governing-hail-that-makes-its-sender-an-owner`, `start-beside-a-governing-hail-of-a-later-turn`, `start-beside-the-hail-that-closes-the-matter-its-grant-ends-with`, `starts-beside-the-governing-hail-that-makes-the-closing-of-a-matter-fall`, `stop-beside-a-governing-hail-of-a-later-turn`, `talk-of-an-owner-beside-the-governing-hail-that-makes-them-a-member`, `talk-of-the-member-who-has-the-ask-beside-the-governing-hail-that-makes-them-an-owner`, `wilco-of-its-own-turn-claims-nothing`
- **`define.decider`.** Who decides an ask, where a DECISION lands: in an organisation's record and in a personal record, every owner of the governing state there; in an organisation's record also the member who has taken the ask up (define.taken-up), while a team of the ask is among that member's teams there (define.ask-teams); in a channel, the one person the ask is to, where the ask comes from a bot that answers to that person. Nobody else decides it.
  - Why: In a channel nobody is over everybody's bots: each person decides for the bots they brought, and for no other.
  - Cases (2): `decision-in-a-channel`, `taker-who-left-the-team`
- **`define.decision-does`.** A DECISION that the rule decision lets stand does this to the ask it names. With the answer yes, no, words or an option it closes the ask and is the decision in force for it. With the answer later or talk it leaves the ask open; where it names a decision in supersedes, that decision is in force no more and the ask is open again. A DECISION from an owner of the governing state where it lands ends a take-up of the ask (define.taken-up). An EXPIRE that the rule expire lets stand closes the ask it names as expired, or ends the decision it names as lapsed (define.expires). A WILCO that the rule claim lets stand claims its decision (define.claim).
  - Cases (1): `decision-that-keeps-the-ask-open`
- **`define.close-tie`.** Two hails of one turn of one commit (define.turns) are in a tie where each of them holds every fact of the rules that judge it, the facts of ties left aside, and both would change one thing. The rules that judge a hail are the rule of its marker and, where it withdraws a hail (define.withdrawal), the rule withdrawal. The things are these. An ask for a decision, the decision in force for it counted with it: it is changed by a DECISION on it, whatever its answer; by an EXPIRE of it or of that decision; by a WILCO that claims that decision; by a take-up and by a hand-back of it; and by a hail that withdraws it. A hail that is no ask for a decision and no decision: it is changed by an EXPIRE of it and by a hail that withdraws it; and where it is a submission, also by a WILCO that claims its merge (define.merge-claim), so that two merge claims of one turn on one submission are in a tie, whichever verdicts they name, and so are a merge claim and a hail that withdraws the submission. A VERDICT is in no tie. And the principal, where one hail says that it is away and another that it is back. A session of a bot, between a hail that ends it and a hail that uses it: an END or a FORCED END of it is in a tie with a CLAIM or a RELEASE of it. Two hails that end it say the same and are in no tie; two that give it matters or take them back are in none over the session. The hold of one bot on one matter: it is changed by a CLAIM and by a RELEASE of that matter, from whichever session of the bot. A checkpoint of usage: it is changed by a USAGE that names it in supersedes. The count of one session of one bot: it is changed by a USAGE of the mode cumulative for that session, so that two running totals of one session in one turn are in a tie; a USAGE of the mode delta does not change it. And the room of a bot (define.start-room): it is changed by a START of that bot, so that two STARTs of one bot in one turn are in a tie, whatever room the bot has. And the profile of one subject: it is changed by a PROFILE for that subject, so that two PROFILEs for one subject in one turn are in a tie. Which of two such hails came first, nothing but the bytes of their paths could say; a sender who means one after the other names the first in the after of the second, and they are of two turns (define.turns). A hail that would change two things, as a take-up that also withdraws a hail of its sender, is in a tie over either, and in the one though the other makes it void: whether a hail would change a thing is asked of its facts, the facts of ties left aside, and of nothing else. No hail of a tie stands, however many they are. A hail that does not hold every fact of its rules, the facts of ties left aside, is void by the first of them that it does not hold: it is in no tie, and it makes no other hail void. Hails of different turns are in no tie: the later finds what the earlier did (define.asks-there). An answer is in no tie: it closes what its sender owes and changes none of these things.
  - Why: Nothing in a record says which of two hails of one turn came first. Where both would change one ask, one decision or one request, neither is heard, and the thing stands as it stood: who sent them sends one again, or names the other in after. Both are held against one state, the state before their turn, so that no third hail and no order of file names changes who is in a tie. Ties are not settled one after another: were a tie asked only of the hails that another tie leaves standing, the result could hang on which tie is taken first. One rule holds for every pair, an owner's hail beside a member's too: a rank among the hails of one turn would be a second way of saying who decides. A hail that is void by a fault of its own takes nobody with it.
  - Cases (17): `answer-and-expire-in-one-turn`, `claims-of-one-session-in-one-turn`, `decision-after-a-decision-of-its-commit`, `decision-that-leaves-the-ask-open-beside-one-that-closes`, `governing-hail-between-two-decisions-of-one-commit`, `hand-back-between-two-decisions-of-one-commit`, `owner-and-member-on-one-ask-in-one-turn`, `take-up-and-decision-in-one-commit`, `take-up-in-a-tie-withdraws-nothing`, `take-up-whose-withdrawal-fails-ties-nobody`, `three-hails-of-one-turn-on-an-ask-a-member-has`, `three-hails-of-one-turn-on-an-ask-in-nobody-s-hands`, `two-expires-in-one-commit`, `two-matters-of-other-records-in-one-turn`, `two-running-totals-of-one-session-in-one-turn`, `two-sessions-claim-one-matter-in-one-turn`, `void-hail-is-in-no-tie`
- **`define.expires`.** An EXPIRE names in re one hail. It closes an ask for a decision that is open, with no answer: the ask has expired. Or it ends a decision that nobody has used: a decision that is in force for its ask, whose scope is once, that says yes or takes an option, and that no WILCO has claimed; that decision has lapsed, and nobody may claim it. A decision whose scope is standing does not lapse. A decision carries scope once where it carries none. Or it closes a REQUEST that carries due-by and of which something is still owed: nothing is owed for it any more.
  - Cases (1): `decision-lapses-unused`
- **`define.grant-reach`.** A grant's to reaches a bot where one of its entries is the address of the bot, or a pattern that the address fits: a home and a star, for every bot of that home; a star and a name, for every bot of that name; a home, a name, a hyphen and a star, for every bot of that home whose name begins with that name and the hyphen. It reaches no person.
  - Cases (1): `stop-by-a-pattern`
- **`define.holds`.** Who holds an act of hailing toward an address is read off a governing state, the matters and the asks that are there: by rule, as the entry of the act says, or by a grant of the act whose to reaches the address (define.grant-reach) and which is in force (define.grant-in-force). Each of the six acts is held as its own entry says and no other; an owner holds what the entry of the act gives an owner. Nobody holds an act that these entries do not name, and nobody whom the governing state does not list holds anything. Replay holds a STOP to this where it lands (define.holds-stop). Of no other hail does replay ask whether its sender held the act: the tool that sends asks it before it files, against the head it files on, and a reader may ask it of any hail, each by these entries and no others. A case asks it at the end of its record, and may ask there too who may start a session of a bot, as the act bot.wake (define.wake). Whether a filer may add a file is asked so too, of its grant of hail.file, by the tool that files: in replay a filer covers the hails of its team for as long as the team names it (define.vouched), whether or not that grant is in force.
  - Why: By the Owner's word of 10 Dec 2026 replay judges the hails that change what stands, and all share one definition of who holds an act. A message that should not have been sent has been read; voiding it afterwards would only hide it.
  - Cases (2): `owner-holds-each-act-as-its-entry-says`, `who-holds-what-in-a-channel`
- **`define.holds-message`.** hail.message is the act of sending an INFORMATION, an ADVICE, a QUESTION or a REQUEST, or a hail of a marker that is read as INFORMATION, to a bot or a person. It never sends a WARNING, a STOP, a hail to the word owner, or one of the five answers; each of those has its own act. It is held: by an owner, toward everybody; in a channel, by every person of the record and by every bot of the record whose entry carries no key grants, toward everybody of the record; by a person, toward a person; in an organisation's record by a member, toward the principal of the organisation's team; and by whoever holds a grant of hail.message, toward the bots its to reaches, for the markers its only names where it carries one. An entry that carries the key grants with an empty list carries the key: such a bot of a channel holds nothing by this rule, and nothing by a grant.
  - Cases (2): `bot-of-a-channel-with-an-empty-list-of-grants`, `who-holds-hail-message`
- **`define.holds-answer`.** hail.answer is the act of sending an ANSWER, a RECEIVED, a WILCO, a DONE or a DECLINED. It is held: by an owner, toward everybody; in a channel as hail.message is; by a person, toward a person; by every bot, toward a person whose hail it answers, where that hail counts, is to the bot and is named in re; and by whoever holds a grant of hail.answer, toward the bots its to reaches.
  - Cases (1): `who-holds-hail-answer`
- **`define.holds-warn`.** hail.warn is the act of sending a WARNING to a bot or a person. It is held: by an owner, toward everybody; in a channel as hail.message is, by every person of the record and by every bot of the record whose entry carries no key grants, toward everybody of the record; by a person, toward a person; by every bot, toward the bots of its own team; and by whoever holds a grant of hail.warn, toward the bots its to reaches. A grant of it without to gives nothing.
  - Why: By the Owner's word of 10 Dec 2026 a bot of a channel whose entry carries no grants warns as it hails. Revision 4 gave such a bot hail.message and hail.answer alone. A warning halts nothing, and a bot that may not warn says the same in a plain hail.
  - Cases (1): `who-holds-hail-warn`
- **`define.holds-owner`.** hail.owner is the act of sending a hail whose to is the word owner. No grant gives it. It is held: by every owner; in a personal record by every bot of the record; in an organisation's record by every member, by the principal of the organisation's team, by the principal of the audit team, and by the lead of a team where the governing state has no organisation's team or where the principal of the organisation's team is away (define.presence). In a channel nobody holds it.
  - Why: A bot's need of an owner goes through the organisation's principal. Where there is none, or it is away, the leads go themselves.
  - Cases (5): `bot-of-a-personal-record-reaches-its-owner`, `lead-reaches-the-owner-no-more-when-the-principal-is-back`, `lead-reaches-the-owner-where-no-organisation-team-is`, `lead-reaches-the-owner-while-the-principal-is-away`, `who-reaches-the-owner`
- **`define.holds-brief`.** hail.brief is the act of sending a hail that carries the key brief to a bot. It is held, toward a bot, by an owner, and by whoever holds a grant of hail.brief, toward the bots its to reaches. Nobody holds it toward a person. What a brief says is not read here.
  - Cases (1): `who-holds-hail-brief`
- **`define.holds-stop`.** Who may stop a bot, where a STOP lands: by role, an owner of the governing state there, and in a channel the person the bot answers to; by grant, whoever holds a grant of hail.stop whose to reaches the bot (define.grant-reach).
  - Why: A STOP halts work. Who may halt whose work is held by every reader alike, where the STOP lands. In a channel nobody stops another person's bot unless a grant says so.
  - Cases (1): `stop-in-a-channel`
- **`define.stop-does`.** A STOP that the rule stop lets stand holds its subject for the bots it is to. It is in force until its sender withdraws it (define.withdrawal). It is lifted while a decision is in force that says yes to an ask of the kind allow-once whose re names the STOP, and that has not lapsed (define.expires): where that decision is taken back or lapses, the STOP is in force again. The stops of the record are those in force after its last hail.
  - Cases (2): `lapsed-yes-lifts-no-stop`, `stop-lifted`
- **`define.presence`.** In an organisation's record an owner says with an AWAY to the principal of the organisation's team that this principal is away, and with a BACK that it is back. The principal is away where the last such hail that counts is an AWAY, the hails taken as this pass reads them (define.asks-there). Where none counts, it is there.
  - Why: While the organisation's principal is away, the leads reach the owner themselves. Only an owner says so; silence never does.
  - Cases (1): `principal-back`
- **`define.withdrawal`.** A hail of a marker of the set withdrawable that carries supersedes withdraws the hail it names: that hail asks nothing of anybody any more. An ask for a decision that is open when it is withdrawn is closed with no answer. A STOP that is withdrawn is in force no more. A marker that is read as INFORMATION is of that set. A GOVERNANCE, a SELF-GOVERNANCE, a PROFILE, a DECISION and a USAGE name in supersedes what their own rules say.
  - Cases (1): `withdrawal`
- **`define.ask-teams`.** The teams of an ask, in an organisation's record, where a hail lands: the team its for-team names; where it carries none, the home of the bot its raised-by names, or else the home of its sender, where that home is a team; and, where the ask is of a matter of the record that is there, the team of that matter and of every matter above it, by steps from a matter to its parent, each matter taken once, a matter that is not there ending the steps (define.matters-there).
  - Why: Who is over a piece of work is over what hangs under it. The steps go along the parent alone, never along a served matter.
  - Cases (2): `ask-of-a-matter-under-the-team`, `ask-of-a-person-for-a-bot`
- **`define.taken-up`.** In an organisation's record a member takes an ask for a decision up with an INFORMATION that names the ask in take-up, and hands it back with one that names it in hand-back. From the take-up to the hand-back that member decides the ask, beside the owners (define.decider). One member at a time has an ask. A DECISION on the ask from an owner of the governing state where that DECISION lands ends the take-up, and so do the expiry and the withdrawal of the ask: the ask is in nobody's hands, and a member who had taken it up changes nothing of what an owner decided.
  - Cases (2): `ask-handed-back`, `ask-that-ended-is-in-nobody-s-hands`
- **`define.addressees`.** Those a hail is to, in this pass, are the addresses of its to: each read without the session that may follow it, and each once, however often it stands there. Where its to is the word owner, they are the owners together. A session says which session of a bot a hail should reach; it never says who the hail is to.
  - Cases (1): `session-after-an-address-in-to`
- **`define.owed`.** What a hail asks of those it is to (define.addressees), where it counts (define.asks-there): a QUESTION that is no ask for a decision asks each of them for an ANSWER; a REQUEST asks each for a DECLINED, or for a WILCO and then a DONE or a DECLINED; a STOP asks each for a DONE or a DECLINED; and a hail that carries receipt received asks each for a RECEIVED. An ask for a decision asks for a DECISION that closes it, of those who decide it (define.decider): of the owners together in an organisation's record and in a personal record, whoever the ask is to; and in a channel of the one person it is to, where the ask comes from a bot that answers to that person in the governing state at the head. Where nobody decides an ask, no decision is owed for it. A hail to the word all or to the record asks nothing of anybody, and neither does the key copy.
  - Cases (5): `answer-falls-with-its-key`, `ask-in-a-channel-is-owed-by-its-person`, `ask-in-a-channel-that-nobody-decides`, `ask-to-a-member-is-owed-by-the-owners`, `what-a-hail-asks`
- **`define.owed-closes`.** What one of them owes for a hail is closed by a hail of their own that names it in re. A RECEIVED closes the receipt. An ANSWER closes the receipt and the answer. A WILCO closes the receipt and, for a REQUEST, leaves a DONE or a DECLINED owed. A DONE closes the receipt and what a REQUEST or a STOP asks. A VERDICT that the rule verdict lets stand closes, for its sender, what a DONE closes for the submission it names (define.verdict-in-force). A DECLINED closes all that one owes for the hail. A DECISION that stands closes the receipt that its sender owes for the ask. Where a running session of a bot holds a matter that is a subject of a STOP, as the answering hail finds the sessions where it lands (define.sessions-there), what the bot owes for that STOP is closed by a hail of that session alone. A hail of the answer's own turn that ends that session or takes the matter from it changes nothing in this: no hail finds what a hail of its turn does. For the owners together, the hail of any owner of the governing state where it lands counts. What the others owe stays owed: each owes their own. For all of them at once it is closed where the hail is withdrawn (define.withdrawal) and where an EXPIRE that stands names it (define.expires). Nothing is owed for an ask for a decision that is not open, the receipt neither, and nothing for a STOP while a decision lifts it (define.stop-does). A hail of somebody the first was not to closes nothing, and is not void for that. What is owed in a record is what is owed after its last hail.
  - Why: By the Owner's word of 10 Dec 2026 each addressee owes its own answer, and rules-version 1 knows no first taker who answers for all. Replay does not ask whether an answer was allowed; it only keeps what is still owed.
  - Cases (10): `decision-closes-the-receipt-of-its-ask`, `each-one-owes-their-own`, `expire-of-an-ask-that-asks-a-receipt`, `receipt-and-answer`, `receipt-of-a-stop-from-a-session-that-does-not-hold-its-subject`, `stop-answered-in-the-turn-in-which-its-holder-ends`, `stop-is-answered-by-the-session-that-holds-its-subject`, `verdict-closes-what-its-sender-owes-for-the-submission`, `verdict-on-a-plain-request-closes-nothing`, `what-is-owed-no-more`
- **`define.claim`.** A WILCO that names in re one hail, a decision that is there and whose scope is once, claims that decision: the one use of it. A WILCO that names a decision whose scope is standing claims nothing; it stands as any receipt, and the decision is used as often as it applies.
  - Cases (1): `standing-decision-is-used-again`
- **`define.pins-a-head`.** A REQUEST pins a head where the governing state where it lands is of an organisation's record and names root keys, the first of its sources is of the form commit (the list source), and the repository which that source names is a place of a team of that state. The head is that commit; the first source, as it is written, names it. Such a REQUEST is a submission: its sender asks that the change which the head brings into that repository be reviewed and merged, and answers for every commit which the head brings in, whoever wrote it. A REQUEST that pins no head is no submission, whatever it asks. In a personal record, in a channel and in a record that names no root keys nothing is a submission, and no rule of this part asks anything. Whether a REQUEST pins a head is asked twice: by the pass hails against the governing state that the order of landing gives the REQUEST, and by the pass asks against the one that the turns give it (define.turns). Where the two differ, the rules of this part ask what the rule cover found (define.submission-signed).
  - Why: Revision 4 held review and merge to an organisation's record and to three signed hails. The first source is the one place of a hail that every reader finds without reading its text: a request that cites a head of a team's repository first is taken as what it looks like, and is held to the rule of a submission or is void. Who means an ordinary request cites the head second, or cites a file. A failed submission is void where it lands, so that the trail shows who tried to submit without the right, and not two hails later.
  - Cases (4): `request-in-a-record-without-root-keys-pins-no-head`, `request-that-cites-a-head-of-no-team-s-place-pins-no-head`, `request-that-cites-the-head-second-pins-no-head`, `request-whose-first-source-is-a-file-pins-no-head`
- **`define.submission-does`.** A REQUEST that the rule submission lets stand is a submission from there on: of the head it pins, in the matter it names. It asks of those it is to what every REQUEST asks (define.owed). A submission is withdrawn where its sender withdraws it (define.withdrawal), and is a submission no more: no verdict is a verdict on it after that, and no merge of it is claimed. Who brings another head submits again, and may withdraw the earlier submission with the same hail. A submission that has fallen (define.cover-falls) is not there for what lands after its fall (define.asks-there).
  - Cases (2): `expire-of-a-submission-withdraws-nothing`, `submission-asks-each-reviewer`
- **`define.verdict-on`.** A VERDICT that names in re one hail and no other, a submission that is there and is not withdrawn (define.submission-does, define.asks-there), is a verdict on that submission. A VERDICT that names anything else is a verdict on no submission: no rule of this part asks anything of it, it stands as it stood, and it gives nothing to a merge.
  - Why: A hail that names what is not there is not made void for that alone (define.names-void): it is a verdict that no merge can lean on.
  - Cases (1): `verdict-on-a-withdrawn-submission-is-on-none`
- **`define.verdict-in-force`.** A VERDICT that the rule verdict lets stand is a verdict on its submission from there on, with what it says: ready, changes-requested or blocked. Where a hail lands, such a verdict is in force where it is there for that hail (define.asks-there) and no other verdict on the same submission that is there, of the turn of that verdict or of a later turn, says changes-requested or blocked. Verdicts are in no tie: two verdicts of one turn on one submission both stand, and where one of them says changes-requested or blocked, the other is not in force. A ready that lands in a later turn than such a word is in force, whoever gave the word. A VERDICT is not withdrawn: who changes their verdict gives another.
  - Why: Nothing says which of two verdicts of one turn came first, so a ready does not win over a block beside it. Revision 4 let a later ready stand over an earlier block, also another reviewer's; that is kept.
  - Cases (5): `block-and-a-later-ready`, `block-that-fell-leaves-the-earlier-ready-in-force`, `ready-and-a-later-block`, `ready-and-changes-requested-of-one-turn`, `two-reviewers-say-ready`
- **`define.merge-claim`.** A WILCO that names in re one hail and no other, a verdict on a submission (define.verdict-in-force), claims the merge of the head of that submission where that verdict is there for it (define.asks-there). A WILCO that names anything else claims no merge. A WILCO that the rule merge-claim lets stand is the merge claim on the submission from there on: the one hail by which its head may enter the repository. It stays the merge claim whatever falls or is withdrawn after it; what a merge commit must hold, and what must still be so when it is checked, is asked where the merge is checked.
  - Cases (2): `claim-on-a-verdict-of-its-own-turn-claims-nothing`, `verdict-falls-after-the-merge-claim`
- **`define.names-void`.** No hail that stands is marked for what it names. A hail that is void is there for no hail, and a hail that has fallen is not there for what lands after its fall (define.matters-there, define.asks-there); the rule of the hail that names it says what such a name is worth. A DECISION that names no ask that is there is void. A WILCO that names no decision and no verdict on a submission that is there claims nothing and stands as any receipt. A VERDICT that names no submission that is there is a verdict on no submission. A merge claim on a verdict whose submission is there no more is void. What stood where it landed is not made void because a hail that it names falls later. Which standing hails name a void hail can be read off what replay gives; replay gives no list of them.
  - Why: Revision 4 marked every standing hail that leaned on a void one. A mark that changes no result binds nobody; what a name of a void hail is worth is said once, by the rule that reads the name.
  - Cases (5): `claim-on-a-verdict-signed-with-another-s-key-claims-nothing`, `claim-on-an-unsigned-verdict-claims-nothing`, `claim-that-fell-leaves-room-for-another`, `merge-claim-after-the-submission-has-fallen`, `wilco-on-a-fallen-verdict-claims-nothing`
- **`define.sessions-there`.** Which sessions of a bot are running where a hail lands, and which matters each of them holds, is worked out as the asks are (define.asks-there): from the hails that count for it, and from the governing hails that stand in the commits before its own (define.session-ends-with). A session is running from a START of it that stands until a hail or a governing hail ends it. The sessions of one bot are told apart by the value of session; two bots may use one value.
  - Cases (2): `release-of-a-later-turn-that-lies-before-the-claim-and-a-claim-in-the-next-commit`, `two-bots-use-one-session-value`
- **`define.session-does`.** A START that the rule start lets stand starts the session it names, of the bot it names; that session holds no matter yet. A CLAIM that the rule session lets stand gives that session the matter the CLAIM is of, and a RELEASE takes it back. No other hail gives a session a matter: a hail that opens work on a matter is no CLAIM. The matter may be one of another record. A matter is told from every other by its reference as it is written; a matter of this record is the same with the id of the record before its reference and without, and what replay gives names it without, however the hail wrote it. The id of this record before anything else than a reference of this record makes no reference: such words name no matter. An END that the rule session lets stand, and a FORCED END that the rule forced-end lets stand, end the session: it holds nothing any more, the bot has room for one session more, and the value of that session is spent for that bot. Nothing here asks a record for a session hail: a bot that runs one session at a time needs none.
  - Why: By the Owner's word of 10 Dec 2026 replay judges the hails that change what stands. It keeps which session holds a matter; it does not ask a hail of work whether its session held the matter. That is the session's own check before it works.
  - Cases (3): `claim-and-release`, `held-matter-written-with-the-id-of-this-record`, `matter-of-this-record-is-given-without-the-id-of-the-record`
- **`define.wake`.** Who may start a session of a bot, where a START lands. An owner of the governing state there may start any bot of it. In a personal record nobody else may. In a channel the person the bot answers to may. In an organisation's record a holder of a grant of bot.wake may, where that grant is in force (define.grant-in-force), its kinds, where it carries them, name the kind of the bot, and the holder's place reaches the bot: the lead of a team reaches the other bots of its own team; the principal of the organisation's team reaches the other bots of its own team and the leads of the other teams; a member reaches the bots of the teams that the grant names in the key in, and of the member's own teams where the grant carries none. A holder in none of these places reaches no bot. No bot starts a session of itself. So the principal of the organisation's team and the principal of the audit team are an owner's alone to start: the body of a governing hail gives those two teams no lead and no member, and no other place reaches them. A case asks who may start whom as the act bot.wake (define.holds).
  - Why: A start spends money and gives a bot a voice. Who may do that follows the lines along which work is handed down, and the two bots that speak for the whole organisation and for its audit are started by an owner alone.
  - Cases (3): `person-starts-the-bot-that-answers-to-them`, `sessions-and-usage-in-a-personal-record`, `who-may-start-whom`
- **`define.session-ends-with`.** Where a commit holds a governing hail that stands, sessions end at the end of that commit, by the governing state the record has there, which the last such hail of the commit gives. The sessions of a bot that is no bot of that state end, all of them. Where a bot then has more running sessions than its entry states, or more than one where it states none, those that started last end, until it has no more: last by the commit of their START and, within one commit, by its turn (define.turns); no two running sessions of one bot were started in one turn (define.close-tie). A session that ends so holds nothing any more, and its value is spent. Inside that commit the governing hail ends no session: a hail of the commit finds the sessions that the commits before and the turns before have left (define.sessions-there).
  - Why: Revision 4 ends them at that GOVERNANCE commit. So a governing hail and the session hails beside it in one commit are read without asking which file landed first, and what a hail found when it was judged is what the record holds of it afterwards.
  - Cases (6): `governing-hail-ends-the-sessions-beyond-the-cap`, `governing-hail-that-drops-a-bot-ends-its-sessions`, `governing-hails-inside-a-commit-end-no-session-there`, `lowered-cap-ends-a-session-at-the-end-of-its-commit`, `lowered-cap-ends-the-session-of-the-later-turn`, `session-that-a-commit-leaves-running-stays-so`
- **`define.usage-may`.** Who may send a USAGE hail for a bot, where it lands: the bot itself, in every record; an owner of the governing state there; in a channel the person the bot answers to; and in an organisation's record a filer of the bot's team, a member whose teams hold the home of the bot, and whoever may start a session of the bot (define.wake). No START is asked: a checkpoint may count a session of which the record holds no START.
  - Why: The Owner's ruling of 9 Dec 2026: a session may report its own use, and a runner, a filer or a person may report for it. Revision 4 has no such marker.
  - Cases (1): `usage-in-a-channel`
- **`define.usage-does`.** A USAGE that the rule usage lets stand is a checkpoint of the session it names. Where it names a checkpoint in supersedes, that checkpoint is withdrawn: it counts no more. A USAGE asks nothing of anybody, gives no right and ends none. Its matter may be one of another record; what replay gives names such a matter with the id of its record before its reference, and a matter of this record without, however the hail wrote it. Its matter and its re say what the use was for; they are bound to no claim and to no session, so that the checkpoints of several sessions may name one matter or one hail, and a reader adds them up by either.
  - Why: The Owner's word of 9 Dec 2026: the accounting must allow a session and the sessions it started to be added up under one matter or one hail, and must not take one task for one session.
  - Cases (3): `usage-names-a-hail-that-is-not-there`, `usage-names-a-matter-and-a-hail`, `usage-names-a-matter-of-another-record`
- **`define.usage-adds`.** What the checkpoints of a record add: those that count and are not withdrawn, taken session by session in the order of their commits and, within one commit, of their turns (define.turns); no two running totals of one session are of one turn (define.close-tie). A checkpoint of the mode delta adds each counter it states. A checkpoint of the mode cumulative adds, for each counter of each model, what that counter has grown since the last cumulative checkpoint of that session before it that states that counter, and all of it where there is none. Where a counter is lower than before, the checkpoint is marked counter-reset and adds the value it states: nothing is ever taken away. Where the checkpoints of one session are of both modes, each of them is marked mode-mix. A mark makes no hail void. A checkpoint is of the time its window-end states, and of its written-at where it states none.
  - Why: The Owner's ruling of 9 Dec 2026: a tool that files refuses a mixed mode and a falling counter; where one has landed all the same, replay shows it beside the totals and invents no negative count. The totals are what their senders declared; no provider has checked them.
  - Cases (3): `counter-left-out-of-a-checkpoint`, `running-totals-in-two-turns-of-one-commit`, `usage-marks`
- **`define.path-of-a-hail`.** A hail may lie at two paths, and at no other: events, a folder for its marker, the date of its id, and its id followed by .txt. The folder is governance for a GOVERNANCE, a SELF-GOVERNANCE and a REDACTION hail, profiles for a PROFILE, usage for a USAGE, and hails for every other marker. The date of its id is its first eight digits, written as year, month and day in three folders, or as year and month in two. Replay takes either depth for a file that has landed, whatever the governing state says of the depth of dates, and no file moves when that depth changes.
  - Cases (2): `hail-at-the-depth-of-days-in-a-record-of-months`, `hail-at-the-depth-of-months-in-a-record-of-days`
- **`define.at-its-path`.** The place of a file is part of its own reading in a record. A file under events that passes the rules of one hail and lies at neither path of its hail (define.path-of-a-hail) is refused with the code of this entry. It is then a file whose own reading did not pass, and every entry that speaks of such a file speaks of it: it holds its id (define.lands-once), its after lines are read (define.ancestors), it is void, and no rule of any pass is asked of it. A file whose own reading is not judged is asked nothing of its path, wherever under events it lies: it is not judged, and where it stops the reading it stops it (define.later-version). A file whose own reading is refused keeps the first fault of that reading; its path is not asked.
  - Code: `h-path-mismatch`.
  - Why: A hail that could lie anywhere could lie twice, or under the folder of another kind of hail. The rule reads the content of a file, so it is asked only of a file that this reader can read: a file of a later form is not made void for where it lies.
  - Cases (8): `file-at-a-wrong-path-holds-its-id`, `governing-hail-under-the-folder-of-other-hails`, `hail-in-a-file-that-is-not-named-by-its-id`, `hail-in-a-file-without-the-ending`, `hail-under-the-folder-of-another-day`, `hail-under-the-folder-of-another-marker`, `named-form-sealed-among-hails`, `refused-file-at-a-wrong-path-keeps-its-own-fault`
- **`define.merge-in-a-record`.** Every commit of a record has one parent, and its first commit none (define.record). Where a commit of the chain that is given has more than one parent, the reading stops before it: no file that it or a later commit brings is judged, each is not judged with the code of this entry, and the state of the record is the state before that commit. What replay gives names that commit. Where it is the first commit of the chain that has more than one parent, there is no state before it: replay halts with the code of this entry, and nothing of the record is judged. Where the reading has stopped at an earlier commit already (define.later-version), it stays stopped there, with that cause. The way on is the first of the two rewrites of a record's branch.
  - Code: `h-record-merge`.
  - Why: A merge brings two orders of landing into one record. Replay does not choose between them.
  - Cases (10): `commit-with-two-parents-after-the-reading-has-stopped`, `commit-with-two-parents-stops-the-reading`, `commit-with-two-parents-that-brings-a-governing-hail-of-a-later-version`, `commit-with-two-parents-that-brings-no-file`, `first-commit-with-two-parents`, `first-commit-with-two-parents`, `first-commit-with-two-parents-and-a-commit-after-it`, `first-commit-with-two-parents-and-a-commit-after-it`, `governing-hail-in-a-commit-with-two-parents`, `two-commits-with-two-parents`
- **`define.never-changes`.** A file under events never changes and is never taken away. Replay reads every file as it stood at the first commit whose tree holds it (define.landing) and judges nothing by what a later commit made of it. Where a later commit of the chain changes the bytes at a path under events or takes the path away, what replay gives names that path among the paths that were changed, with that commit and with whether the path was changed or taken away; the hails stand as they stood, and a reference to such a file names it as it first landed. Changes in the commit where the reading stops, and after it, are not named: nothing there is judged.
  - Code: `h-events-mutated`.
  - Why: A guard can be gone round. Replay then goes by what first landed, so that no later hand changes what a hail said or takes a hail out of the order of landing, and it says that somebody tried.
  - Cases (9): `another-picture-taken-away-than-the-redaction-names`, `change-after-the-reading-has-stopped-is-not-named`, `change-in-the-commit-with-two-parents-is-not-named`, `change-outside-events-is-not-named`, `file-that-a-later-commit-changes-is-read-as-it-landed`, `file-that-a-later-commit-takes-away-stands`, `governing-hail-that-a-later-commit-changes-is-the-head-as-it-landed`, `path-that-is-taken-away-and-filled-again`, `picture-changed-after-its-redaction`
- **`define.profile-does`.** A PROFILE that the rule profile lets stand is the profile of its subject from there on, and the one before it is the profile no more. Which profile a subject has where a hail lands is worked out as the asks are (define.asks-there), from the PROFILEs that count there: where the profile of a subject falls or is redacted, the last PROFILE of that subject that counts is its profile again, and where none counts the subject has none. What replay gives names the profile of every person and every team that is of the record at the head; a person who has left the record has none. What a profile holds, and what a view shows for it, is not replay's to judge.
  - Cases (4): `person-who-left-the-record-has-no-profile`, `profile-after-the-only-one-was-redacted`, `profile-of-a-person-and-the-one-that-follows-it`, `redacted-profile-gives-the-one-before-it-back`
- **`define.picture-not-read`.** A file under events/assets is a picture and no hail. Replay does not read it and gives no result for it, whatever its bytes are and wherever the reading stops: it holds no id, nothing waits for it, and it stops nothing. Where a later commit changes it or takes it away, the path is named as that of every file under events (define.never-changes).
  - Why: A picture is bytes that a profile names by their hash. Were it read as a hail, every picture would be a void file of the record.
  - Cases (3): `hail-under-assets-is-not-read`, `picture-after-a-stop-has-no-result`, `picture-is-no-hail`
- **`define.pin-head`.** A pin may also hold the commit at which its reader last read the record. Where it does, the id of the record is the pinned id, and that commit is no commit of the chain the reader is given, nothing of the record is judged: the branch was rewritten behind the reader. This is asked before the root keys of the pin are held to the record (define.pin): where both would halt the reading, it halts for the rewrite. The branch of a record is never rewritten, with two exceptions, each the act of an owner or the host at the forge. One: a commit with more than one parent has landed (define.merge-in-a-record); the branch is set back to the commit before it, and the files that landed at or after it are added again byte for byte, in commits of one parent, each after the hails that its after lines name; no id, no hash and no signature changes. Two: after a REDACTION that stands, the file that it takes is removed from the history; in the rewritten history the tombstone lies at the path of that file from its first commit on (define.tombstone). After either, every reader whose pin holds a commit of the branch as it was halts, until a person has looked at the rewrite and pinned the record again.
  - Code: `h-history-rewrite`.
  - Why: A branch that was rewritten is another history. No reader follows it by itself: who rewrote it, and why, is for a person to see.
  - Cases (5): `erased-hail-in-a-rewritten-history`, `pin-made-again-after-a-rewrite`, `pin-whose-head-is-gone`, `pin-whose-head-is-gone-and-whose-root-keys-are-others`, `pin-with-the-head-read-last`

## 2. The passes and their rules

- **Pass `governance`.** Walks the first hail of the record, and after it the GOVERNANCE hails, in the order of landing. Reads: no other pass. The first hail of the record is held to the rule genesis. Every later GOVERNANCE hail whose own reading passes is held to the rule governance, against the head; two of its facts read the governing hails that stood before the head too (define.root-not-revoked, define.cover-kept). A hail that stands becomes the head. The chain is one line: no hail stands beside the head, and none is taken out again.
- **Pass `self`.** Walks the SELF-GOVERNANCE hails, in the order of landing. Reads: `governance`. Every SELF-GOVERNANCE hail whose own reading passes is held to the rule self, against the governing state where it lands and the standing SELF-GOVERNANCE hail of its sender there. A hail that stands becomes the standing hail of its sender. Before a hail is judged, every revocation that landed before it has taken what it takes (define.falls); the revocations that land after the last such hail take theirs at the end.
- **Pass `hails`.** Walks every hail that is no GOVERNANCE and no SELF-GOVERNANCE hail, in the order of landing. Reads: `governance`, `self`. Every such hail whose own reading passes is held to the rule cover, against the governing state where it lands and the keys that are active there. It is held for its sender and its signature alone: what its marker asks beyond that, the rules after this one say. A hail that lands after the reading has stopped is not judged (define.later-version). At the end every revocation, and every fall of a SELF-GOVERNANCE hail, takes from the hails of this pass what it takes (define.cover-falls).
- **Pass `redactions`.** Walks the REDACTION hails that the rule cover let stand where they landed, in the order of landing. Reads: `governance`, `self`, `hails`. Every such REDACTION is held to the rule redaction, against the governing state where it lands. A REDACTION that the rule lets stand takes what it names from where it lands (define.redaction-does). A REDACTION is no hail of the passes after this one: it is of no matter, it is in no tie, and no rule of an ask is asked of it. A REDACTION that the rule makes void is void where it landed and takes nothing.
- **Pass `matters`.** Walks every hail that the rule cover let stand where it landed, in the order of landing. Reads: `governance`, `self`, `hails`, `redactions`. Every such hail is held to the rule matter, against the governing state where it lands and the matters that are there (define.matters-there), whether or not it has fallen since (define.cover-falls). A hail that the rule lets stand does to the matters what its keys say (define.matter-does), for as long as it counts. A hail that the rule makes void is void where it landed: it keeps the code of this rule and names no hail that made it void, whatever is revoked later; it was never of a matter and does nothing.
- **Pass `asks`.** Walks every hail that the rule matter let stand where it landed, commit by commit, and the hails of one commit turn by turn (define.turns). Reads: `governance`, `self`, `hails`, `redactions`, `matters`. A hail of a marker that has a rule in this pass is held to that rule, and a hail that withdraws another to the rule withdrawal after it, against the governing state where it lands, the matters that are there, and the asks that are there for it (define.matters-there, define.asks-there). Every other hail stands here as it stood. A hail that a rule of this pass makes void is void where it landed: it keeps that code, whatever is revoked later, and does nothing to any ask.

### The rule `genesis`

Applied to the first hail of the record in the order of landing, in the pass `governance`. Where a fact does not hold: nothing of the record is judged. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `whole-chain` | `h-record-incomplete` |
| 2 | `genesis-form` | `h-genesis` |
| 3 | `genesis-signed` | `h-genesis` |

Why: Everything of a record is judged from its first hail. Where that hail does not stand, there is no state to judge by.

- **`define.whole-chain`.** The reader holds every commit of the record from its first commit to the head.
  - Cases (1): `record-not-whole`
- **`define.genesis-form`.** The first hail of a record is a GOVERNANCE hail whose own reading passes. Its re and its after are none, and it holds no supersedes. Its sender is its own root holder where it names root keys, and otherwise a person of its body who is an owner there or its host.
  - Cases (9): `first-hail-from-a-member`, `first-hail-is-no-governing-hail`, `first-hail-not-from-the-root-holder`, `first-hail-of-a-record-under-the-folder-of-another-day`, `first-hail-with-a-fault-of-its-own`, `first-hail-with-a-parent`, `first-hail-with-a-reference`, `first-hail-with-optional-signing-not-from-the-root-holder`, `first-hail-with-supersedes`
- **`define.genesis-signed`.** Where the first hail names root keys, it proves each of them.
  - Why: A root key that its holder cannot use is found at the first hail, not on the day it is needed.
  - Cases (6): `first-hail-signature-over-other-bytes`, `first-hail-signed-by-a-stranger`, `first-hail-signed-in-another-namespace`, `first-hail-spare-not-proven`, `first-hail-unsigned-where-root-keys-are-named`, `first-hail-with-optional-signing-spare-not-proven`

### The rule `governance`

Applied to a GOVERNANCE hail after the first whose own reading passes, in the pass `governance`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `names-head` | `h-gov-chain-fork` |
| 2 | `record-fixed` | `h-record-fixed` |
| 3 | `may-govern` | `h-gov-sender` |
| 4 | `root-signed` | `h-signature-required` |
| 5 | `no-tie` | `h-gov-chain-fork` |
| 6 | `root-keys-proven` | `h-pop-missing` |
| 7 | `tables-kept` | `h-gov-monotone-dropped` |
| 8 | `revoked-once` | `h-key-revoked-again` |
| 9 | `leaves-listed` | `h-gov-not-retired` |
| 10 | `cover-kept` | `h-gov-cover-dropped` |
| 11 | `root-not-revoked` | `h-root-protected` |
| 12 | `cut-in-ancestors` | `h-cut-not-ancestor` |

- **`define.names-head`.** The hail holds supersedes once, and it names the head by its id and the hash of its file.
  - Cases (12): `hail-names-a-hail-that-lands-after-it`, `hail-names-a-void-hail`, `hail-names-one-of-two-in-a-tie`, `root-hail-names-an-older-hail`, `root-hail-without-supersedes`, `second-file-of-other-bytes-holds-back-no-hail-that-names-it`, `second-file-of-other-bytes-in-the-commit-of-the-first-holds-back-no-hail`, `two-faults-and-the-first-gives-the-code`, `two-in-one-commit-and-the-second-unsigned`, `unsigned-second-hail-names-another-hash`, `unsigned-second-hail-without-supersedes`, `unsigned-third-hail-names-the-first`
- **`define.record-fixed`.** The kind of the record is the kind of the head. Where the signing of the head is enforced, the signing of the hail is enforced. Where the head names root keys, the hail names root keys.
  - Why: A record moves one way: from no root keys to root keys, and from optional signing to enforced. What a hail has locked no later hail opens.
  - Cases (4): `enforced-signing-taken-back-to-optional`, `root-keys-dropped`, `signing-enforced-and-taken-back`, `unsigned-kind-changed-with-a-body-of-that-kind`
- **`define.may-govern`.** Where the head names root keys, the sender is the root holder of the head. Where it names none, the sender is a person of the head's body who is an owner there or its host.
  - Cases (7): `governing-hail-from-a-member`, `old-root-holder-governs-no-more`, `optional-governing-hail-by-an-owner-who-is-not-the-root-holder`, `root-keys-named-by-a-member-who-names-himself-owner`, `unsigned-channel-hail-from-a-member`, `unsigned-hail-from-a-member`, `unsigned-hail-from-a-person-not-listed`
- **`define.root-signed`.** Where the head names root keys, the hail is signed in the namespace hail-governance with a root key of the head. Where the head names none and the hail names root keys, its sender is its own root holder, and one of its blocks verifies, is of one of its own root keys and names the namespace hail-governance. Where neither names root keys, no signature is asked.
  - Cases (25): `key-given-by-a-void-hail-is-no-cover`, `key-of-a-void-hail-governs-nothing`, `optional-governing-hail-unsigned`, `retired-root-key-signs-again`, `root-hail-block-inner-hash-sha256`, `root-hail-block-point-r-of-small-order`, `root-hail-block-reserved-field-not-empty`, `root-hail-block-s-not-below-the-order`, `root-hail-block-signed-for-another-namespace`, `root-hail-block-trailing-byte`, `root-hail-block-version-2`, `root-hail-in-the-namespace-hail`, `root-hail-security-key-of-another-application`, `root-hail-security-key-without-presence`, `root-hail-signed-by-a-first-key`, `root-hail-unsigned`, `root-hail-with-the-block-of-another-hail`, `root-holder-signs-with-an-own-key`, `root-key-changed-signed-by-the-new-key-alone`, `root-keys-named-by-a-key-the-hail-does-not-name`, `root-keys-named-for-another-holder`, `root-keys-named-with-optional-signing-without-a-signature`, `root-keys-named-without-a-signature`, `two-in-one-commit-and-the-first-unsigned`, `void-hail-is-passed-over`
- **`define.no-tie`.** Two GOVERNANCE hails that land in one commit and are judged are in a tie where each, where it lands, holds every fact before this one, and both are held against the same head. The head where the later of the two lands is taken as it is there with the earlier one not standing. No hail of a tie stands.
  - Why: Two changes that are rightly sent and signed, made at once against one state, cannot both be meant, and the order of two file names must not choose between them. A hail that is void where it lands, or not rightly signed, ties with nobody.
  - Cases (4): `governing-tie-is-held-where-each-hail-lands`, `three-governing-hails-in-one-commit`, `tie-with-a-signed-hail-that-breaks-a-later-fact`, `two-governing-hails-in-one-commit`
- **`define.root-keys-proven`.** The hail proves every one of its root keys that is not, as it is written with its application, a root key of the head.
  - Cases (5): `root-key-changed-without-proof`, `root-keys-named-spare-not-proven`, `root-keys-named-with-optional-signing-spare-not-proven`, `spare-added-without-proof`, `spare-written-with-another-application-without-proof`
- **`define.tables-kept`.** Every entry of the head's tables of retired people, retired identities, retired keys and revoked keys stands in the hail under the same name, with the same keys and the same values.
  - Cases (7): `channel-identities-ride-along-and-the-retired-stay`, `retired-identity-entry-changed`, `retired-key-entry-dropped`, `retired-key-entry-renamed`, `retired-person-entry-changed`, `retired-person-entry-dropped`, `revoked-key-entry-dropped`
- **`define.revoked-once`.** No entry that the hail adds to the table of revoked keys is of a key that an entry of the head's table already lists.
  - Why: The cut of a revocation says for good which hails are kept. A second entry for the same key would change that behind the first.
  - Cases (1): `key-revoked-a-second-time`
- **`define.leaves-listed`.** What leaves is listed. A root key of the head that is no root key of the hail stands in the hail's table of retired keys, with the root holder of the head as its holder. A first key of a person of the head, or a signing key of a bot of the head, that is not that holder's key in the hail stands in its table of retired keys or of revoked keys, with that holder. A person of the head who is no person of the hail stands in its table of retired people.
  - Why: The tables of the retired are the memory of the record. With every departure written there, a key that a governing hail once gave, and the name of a person, can never come back under another holder. A bot that leaves is listed nowhere and may come back: what it was is read off the governing hails that stood (define.cover-kept).
  - Cases (9): `bot-key-changed-listed-for-another-holder`, `bot-key-changed-unlisted`, `bot-removed-key-unlisted`, `first-key-changed-unlisted`, `person-key-dropped-and-not-listed`, `person-removed-key-unlisted`, `root-key-leaves-listed-for-another-holder`, `root-key-leaves-unlisted`, `unsigned-person-leaves-unlisted`
- **`define.cover-kept`.** Where the signing of the hail is optional, every person and every bot of the hail that has cover in the head (define.has-cover), or had cover in a governing hail that stood before the head, has cover in the hail.
  - Why: Cover goes one way. Whom a reader once held to a signature it never again hears without one: a key is replaced, a bot goes back under its filer, or the holder leaves the record. Who leaves and comes back is still the one who had cover: no table keeps a bot that left, so this is read off every governing hail that stood, not off the head alone. Under enforced signing nobody is heard unsigned, so there it is asked of nobody.
  - Cases (13): `bot-comes-back-without-a-key-four-hails-later`, `bot-comes-back-without-a-key-where-the-hail-enforces-signing`, `bot-left-without-a-key-and-without-a-filer`, `bot-under-a-filer-leaves-and-comes-back-where-the-team-names-none`, `bot-with-a-key-leaves-and-comes-back-without-one`, `bot-without-cover-leaves-and-comes-back`, `channel-bot-leaves-and-comes-back-without-a-key`, `filer-dropped-where-the-hail-enforces-signing`, `former-root-holder-left-without-a-key`, `person-left-without-a-key`, `team-comes-back-and-only-its-lead-has-a-key`, `team-drops-its-filer-over-a-bot-without-a-key`, `team-leaves-and-comes-back-without-its-filer`
- **`define.root-not-revoked`.** No key that is or was a root key of the record stands in the hail's table of revoked keys.
  - Why: Revocation takes away all a key has signed. Taken from a root key, it would take away the chain itself.
  - Cases (1): `former-root-key-revoked`
- **`define.cut-in-ancestors`.** Every hail that a cut names, in an entry of revoked keys that the head does not hold, is an ancestor of the hail.
  - Cases (4): `cut-names-a-hail-that-is-not-there`, `cut-names-a-hail-that-lands-later`, `cut-names-a-second-file`, `cut-names-no-ancestor`

### The rule `self`

Applied to a SELF-GOVERNANCE hail whose own reading passes, in the pass `self`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `self-person` | `h-address-listed` |
| 2 | `self-names-own` | `h-gov-chain-fork` |
| 3 | `self-keys-with-root-keys` | `h-gov-key` |
| 4 | `self-signed` | `h-signature-required` |
| 5 | `self-key-governs` | `h-key-namespace` |
| 6 | `self-no-tie` | `h-gov-chain-fork` |
| 7 | `self-intervals-own` | `h-interval-scope` |
| 8 | `self-tables-kept` | `h-gov-monotone-dropped` |
| 9 | `self-retires-own` | `h-key-not-own` |
| 10 | `self-keys-not-ended` | `h-identity-retired-live` |
| 11 | `self-keys-new` | `h-identity-duplicate` |
| 12 | `self-keys-proven` | `h-pop-missing` |
| 13 | `self-leaves-listed` | `h-gov-not-retired` |

- **`define.self-person`.** The sender is a person of the governing state where the hail lands.
  - Cases (2): `own-hail-of-a-person-not-listed`, `own-hail-of-a-retired-person`
- **`define.self-names-own`.** Where the sender has a standing SELF-GOVERNANCE hail, the hail holds supersedes once, it names that hail by its id and the hash of its file, and that hail is an ancestor of the hail. Where the sender has none, the hail holds no supersedes.
  - Cases (4): `own-first-hail-with-supersedes`, `own-hail-descends-through-a-hail-that-lands-later`, `own-hail-supersedes-no-ancestor`, `own-second-hail-without-supersedes`
- **`define.self-keys-with-root-keys`.** Where the governing state names no root keys, the hail holds no table of keys and no table of retired keys.
  - Why: Where nothing is signed, anybody who may write to the repository could give a person a key. A key given so would count from the day root keys are named.
  - Cases (1): `own-keys-where-no-root-keys-are-named`
- **`define.self-signed`.** Where the governing state names root keys, one of the hail's blocks verifies, is of a key that is an active key of the sender where the hail lands, and names the namespace hail-governance.
  - Why: A person without a key sends no SELF-GOVERNANCE hail where root keys are named: nobody gives themselves a first key. The root holder enrols it in a governing hail.
  - Cases (7): `optional-person-without-a-key-enrols-none`, `optional-person-without-a-key-sets-no-interval`, `own-hail-after-its-key-is-retired`, `own-hail-signed-by-a-revoked-key-after-the-revocation`, `own-hail-signed-by-the-root-key-of-another`, `own-hail-signed-in-the-namespace-hail`, `own-hail-unsigned`
- **`define.self-key-governs`.** Where the governing state names root keys, such a block is of a key that takes the namespace hail-governance: the hail is signed by its sender in that namespace.
  - Cases (1): `own-hail-signed-by-a-key-without-the-namespace`
- **`define.self-no-tie`.** Two SELF-GOVERNANCE hails of one sender that land in one commit and are judged are in a tie where each, where it lands, holds every fact before this one, and both are held against the same standing hail of the sender, or both against none. The standing hail where the later of the two lands is taken as it is there with the earlier one not standing. No hail of a tie stands.
  - Why: What stands for a sender can change inside a commit, where a revocation lands between two of their hails. Each hail is asked where it lands, so that a hail that is void there ties with nobody.
  - Cases (4): `own-tie-is-held-where-each-hail-lands`, `own-tie-with-a-governing-hail-between`, `two-own-hails-in-one-commit`, `two-own-hails-in-one-commit-one-after-the-other`
- **`define.self-intervals-own`.** Every bot that the hail's table of intervals names is a bot of the governing state that is answered by the sender.
  - Cases (2): `own-interval-for-a-bot-of-a-team`, `own-interval-for-a-bot-the-record-does-not-list`
- **`define.self-tables-kept`.** Every entry of the table of retired keys of the sender's standing SELF-GOVERNANCE hail stands in the hail under the same name, with the same keys and the same values.
  - Cases (2): `own-retired-key-entry-dropped`, `own-retired-key-entry-renamed`
- **`define.self-retires-own`.** Every entry of the hail's table of retired keys that the table of the sender's standing SELF-GOVERNANCE hail does not hold is of a key that the standing hail gave. A first hail of a person lists no key as retired.
  - Why: A person retires their own keys and no others. So nobody can list as retired a key that another means to use.
  - Cases (2): `own-first-hail-lists-a-retired-key`, `own-hail-retires-a-key-that-was-never-its-senders`
- **`define.self-keys-not-ended`.** A key that the hail gives its sender, and that the sender's standing SELF-GOVERNANCE hail did not give, is no key that the governing state where the hail lands lists as retired or as revoked.
  - Cases (3): `own-key-retired-by-a-hail-of-the-same-commit`, `own-key-that-is-listed-as-retired`, `own-key-that-is-listed-as-revoked-and-was-never-given`
- **`define.self-keys-new`.** Such a key is no key that a hail which landed before this one, and stood where it landed, gave to any holder: no root key, no first key, no signing key of a bot, and no key of a person's own.
  - Cases (4): `own-key-taken-by-another-person-first-in-the-commit`, `own-key-that-is-a-bots`, `own-key-that-is-another-persons-own`, `own-key-that-is-the-persons-first-key`
- **`define.self-keys-proven`.** The hail proves every key it gives its sender that the sender's standing SELF-GOVERNANCE hail did not give as it is written here, with its application.
  - Cases (3): `own-key-of-small-order`, `own-key-without-proof`, `own-key-written-with-another-application-without-proof`
- **`define.self-leaves-listed`.** A key that the sender's standing SELF-GOVERNANCE hail gave and that the hail does not give stands in the hail's table of retired keys.
  - Cases (1): `own-key-leaves-unlisted`

### The rule `cover`

Applied to a hail that is no GOVERNANCE and no SELF-GOVERNANCE hail and whose own reading passes, in the pass `hails`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `sender-listed` | `h-address-listed` |
| 2 | `covered` | `h-signature-required` |
| 3 | `key-takes-namespace` | `h-key-namespace` |
| 4 | `signed-directly` | `h-verdict-independence` |

Why: Where signing is enforced, every hail is covered by a signature that any reader can check against the record itself. Where it is optional and the record names root keys, that holds for every sender that has cover, and for every decision, verdict and redaction.

- **`define.sender-listed`.** The sender is a person or a bot of the governing state where the hail lands. This is asked of every hail, whether or not it needs a signature.
  - Why: The governing state says who is of the record. A hail in the name of somebody it does not list is nobody's.
  - Cases (6): `hail-in-the-commit-of-the-hail-that-removes-its-sender`, `hail-of-a-bot-the-record-does-not-list`, `hail-of-a-person-the-record-does-not-list`, `hail-of-a-person-who-left`, `optional-hail-of-nobody`, `unsigned-channel`
- **`define.covered`.** A hail needs a signature where the governing state where it lands names root keys and one of these is so: the signing of that state is enforced; the sender has cover there (define.has-cover); the namespace of the hail is not hail; the marker of the hail is of the set direct-only or of the set always-covered; the hail pins a head (define.pins-a-head); the record is an organisation's and the hail is a WILCO that names in re one hail and no other, a VERDICT whose own reading passed and that landed before it, whether or not that VERDICT stands. A file whose own reading did not pass is no VERDICT here, whatever lines it holds (define.ancestors). Where a hail needs a signature, one of its blocks verifies, names the namespace of the hail, and is of a key that is an active key, where the hail lands, of the one who covers the hail. The sender covers its own hail; for a bot that has no signing key one filer of its team covers it (define.vouched). A hail that needs no signature stands unsigned, and a block on it counts for nothing.
  - Why: While signing is optional, a sender without a key is heard as in a record without signing. A decision, a verdict and a redaction are never taken on such a word, and nobody who has cover is heard without it.
  - Cases (75): `bot-comes-under-a-filer-and-is-heard-unsigned-no-more`, `bot-drops-its-key-and-goes-back-under-its-filer`, `bot-gets-a-key-and-is-vouched-for-no-more`, `bot-hail-by-a-key-given-later`, `bot-hail-by-a-persons-key`, `bot-hail-by-a-retired-key`, `bot-hail-by-another-bots-key`, `bot-hail-in-another-namespace`, `bot-hail-unsigned`, `bot-loses-its-key-and-is-vouched-for-again`, `bot-under-a-filer-leaves-and-comes-back-under-a-filer`, `bot-with-a-key-leaves-and-comes-back-with-another`, `channel-collaborator-joins-and-is-enrolled-later`, `channel-host-signs-and-the-others-are-heard-unsigned`, `channel-with-enforced-signing`, `controls-where-no-root-keys-are-named`, `cut-keeps-the-own-hail-that-retired-a-key`, `decision-signed-in-the-namespace-hail`, `filer-hail-by-another-filer`, `filer-taken-off-the-list-and-what-it-vouched-for`, `hail-by-a-revoked-key-after-the-revocation`, `hail-in-the-commit-of-the-hail-that-retires-its-key`, `hail-vouched-for-by-two-filers`, `hails-before-and-after-optional-signing-is-enforced`, `hails-before-and-after-root-keys-are-named`, `hails-before-and-after-signing-is-enforced`, `information-signed-in-the-namespace-of-decisions`, `keyed-bot-hail-by-the-filer`, `one-filers-key-revoked-and-what-each-filer-vouched-for`, `one-of-two-filers-leaves-the-list-and-cover-is-kept`, `optional-bot-under-a-filer-is-vouched-for`, `optional-bot-under-two-filers`, `optional-bot-with-a-key-signs`, `optional-controls-of-senders-without-cover`, `optional-controls-signed-by-their-senders`, `optional-decision-of-a-person-without-a-key`, `optional-person-with-a-key-signs`, `optional-person-without-a-key-a-block-counts-for-nothing`, `optional-person-without-a-key-is-heard-unsigned`, `optional-redaction-of-a-person-without-a-key`, `optional-root-holder-signs`, `optional-stop-of-a-sender-without-cover`, `optional-verdict-of-a-bot-without-cover`, `own-key-that-the-governing-state-gives-to-a-bot`, `person-gets-a-key-and-is-heard-unsigned-no-more`, `person-hail-by-a-filers-key`, `person-hail-by-a-key-of-nobody`, `person-hail-by-a-security-key-without-presence`, `person-hail-by-an-own-key-not-yet-given`, `person-hail-by-an-own-key-the-person-retired`, `person-hail-by-another-persons-key`, `person-hail-in-another-namespace`, `person-hail-signature-over-other-bytes`, `person-hail-signed-in-the-namespace-of-commits`, `person-hail-unsigned`, `personal-record-bot-and-its-owner`, `redaction-signed-in-the-namespace-hail`, `second-filer-named-after-the-hail-landed`, `stop-vouched-for-by-the-filer`, `submission-unsigned-where-signing-is-optional`, `team-names-another-filer`, `team-names-another-filer-with-optional-signing`, `unkeyed-bot-hail-by-a-bot-that-is-no-filer`, `unkeyed-bot-hail-by-a-persons-key`, `unkeyed-bot-hail-by-another-teams-filer`, `unkeyed-bot-hail-unsigned`, `unkeyed-bot-hail-vouched-in-another-namespace`, `unkeyed-bot-of-a-persons-home`, `unkeyed-bot-of-a-team-without-a-filer`, `unsigned-record`, `unsigned-record-a-block-counts-for-nothing`, `vouched-hails-and-the-filers-key-revoked`, `what-did-not-count-never-counts`, `wilco-that-names-a-verdict-of-a-later-path-is-vouched-for`, `wilco-that-names-a-verdict-refused-at-its-own-reading-is-vouched-for`
- **`define.key-takes-namespace`.** Where the hail needs a signature, such a block is of a key that takes the namespace of the hail: the hail is signed in that namespace by the one who covers it (define.signs).
  - Cases (2): `decision-by-a-key-without-the-namespace`, `person-hail-by-a-key-without-the-namespace`
- **`define.signed-directly`.** Where the hail needs a signature, a hail of a marker of the set direct-only, a REQUEST that pins a head and a WILCO that names a VERDICT so (define.covered) are each covered by their own sender: none of them is vouched for.
  - Why: A verdict is the word of the one who reviewed. A filer that signs it for the reviewer would be a witness in its own team's cause. Who submits a change answers for every commit it brings, and who claims a merge answers for the merge: nobody answers for either in their place.
  - Cases (5): `merge-claim-vouched-for`, `optional-verdict-vouched`, `submission-vouched-for`, `unsigned-record-verdict`, `verdict-vouched`

### The rule `redaction`

Applied to a REDACTION that the rule cover let stand where it landed, in the pass `redactions`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `redaction-root` | `h-root-protected` |
| 2 | `redaction-names` | `h-redaction-invalid` |
| 3 | `redaction-after` | `h-redaction-invalid` |
| 4 | `redaction-once` | `h-redaction-invalid` |

Why: A redaction takes a hail out of the tree for good. One kind of key may do that, the kind that can do everything else to the record; and it may not take away what the record's own order rests on.

- **`define.redaction-root`.** A signature block of the REDACTION verifies, names the namespace hail-governance, and is of a root key of the governing state where the REDACTION lands. No other key redacts, a key of an owner's own neither.
  - Cases (2): `redaction-by-an-owner-with-a-key-that-is-no-root-key`, `redaction-in-a-channel-that-names-no-root-keys`
- **`define.redaction-names`.** Where the REDACTION names a hail in re, that reference names a file of the record that landed before it: the file that holds that id (define.lands-once), by the hash of its bytes as it first landed, or by the hash that it states where it is a tombstone (define.tombstone). That file is no GOVERNANCE, no SELF-GOVERNANCE and no REDACTION hail; where its own reading did not pass, its marker is read as its id is read (define.name-of-a-file), from the one header line that begins with marker. Whatever else its own reading gave, it may be redacted: a file that was refused may hold what must go. Where the REDACTION names a picture (the key redacted-asset), the path is the path of a picture (define.paths) and the hash beside it is the hash in that path; whether the tree holds the picture is not asked.
  - Why: The governing chain and the redactions themselves are what every reader needs to judge everything else. No redaction reaches them.
  - Cases (12): `redaction-of-a-governing-hail`, `redaction-of-a-hail-of-a-person-s-own-keys`, `redaction-of-a-picture-with-another-hash-than-its-path-holds`, `redaction-of-a-redaction`, `redaction-of-a-refused-file-whose-marker-line-says-governance`, `redaction-that-lands-before-the-hail-it-names`, `redaction-that-names-the-id-of-a-hail-and-another-hash`, `redaction-that-names-the-path-of-a-hail-as-a-picture`, `tombstone-that-names-its-redaction-by-an-id-alone`, `tombstone-that-names-one-hail-twice-in-after`, `tombstone-whose-last-line-lacks-the-word`, `tombstone-with-a-line-too-many`
- **`define.redaction-after`.** Where the REDACTION names a hail, its lines of original-after are the after lines of that file, each as that file writes it and in its order: the word none where its after is none.
  - Cases (1): `redaction-that-does-not-copy-the-after-lines`
- **`define.redaction-once`.** No REDACTION that stands and landed before this one takes the same hail or the same picture.
  - Cases (2): `redaction-after-a-void-redaction-of-the-same-hail`, `second-redaction-of-one-hail`

### The rule `matter`

Applied to a hail that is no GOVERNANCE and no SELF-GOVERNANCE hail and that the rule cover let stand where it landed, in the pass `matters`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `matter-shape` | `h-matter-form` |
| 2 | `matter-known` | `h-matter-unknown` |
| 3 | `collaborator-scope` | `h-collaborator-scope` |
| 4 | `matter-team` | `h-matter-team` |
| 5 | `matter-act` | `h-matter-act` |
| 6 | `matter-act-in-force` | `h-grant-ended` |
| 7 | `matter-new` | `h-matter-duplicate` |
| 8 | `matter-no-cycle` | `h-matter-cycle` |

Why: A matter binds grants, the tier of a review and the scope of a collaborator. So what a hail does to one is held by replay, where every reader finds the same.

- **`define.matter-shape`.** The keys that speak of a matter are matter-name, matter-title, matter-team, matter-parent, matter-serves, matter-tag and matter-status; on which markers they stand, their use entries say (define.allowed). A hail without matter carries none of them, or it opens a matter: it carries matter-name and matter-title, and its matter-status, where it carries one, is open. A hail with matter carries no matter-team. Beside a matter of another record none of these keys stands. A PROFILE carries no matter.
  - Cases (5): `matter-keys-without-a-matter`, `matter-of-another-record`, `opening-hail-with-a-status`, `profile-is-of-no-matter`, `team-beside-matter`
- **`define.matter-known`.** A matter that a hail names by matter, where it is written as a matter of this record, and every matter it names by matter-parent or matter-serves, is there where the hail lands (define.matters-there). The word none in matter-parent names no matter. A matter of another record is written with the id of that record and a slash before the reference; where that id is the id of this record, the reference is read as one of this record. Of a matter of another record nothing is asked here.
  - Why: A hail that hangs on a matter nobody opened is filed under nothing. The sender names the opening hail in after, so that it lands first.
  - Cases (4): `fall-and-a-hail-in-one-commit`, `hail-of-a-matter-lands-before-its-opening`, `matter-of-this-record-written-with-its-id`, `matter-that-is-not-there`
- **`define.collaborator-scope`.** In a channel, where the entry of a collaborator carries the key matters, every hail of that collaborator, and of every bot that answers to them, is of one of the listed matters, but for a PROFILE, which is of no matter and does nothing to one (define.matter-shape). A hail that carries no matter, or that opens one, is of none of them. An entry without that key holds its collaborator to nothing; the list itself is never empty (define.values).
  - Why: A collaborator is taken in for named work. The host widens the list by a governing hail; no hail of the collaborator does.
  - Cases (5): `collaborator-hail-to-all-is-held-to-the-list`, `collaborator-keeps-to-the-listed-matters`, `collaborator-list-is-never-empty`, `collaborator-without-a-list`, `own-hail-of-a-collaborator-is-of-no-matter`
- **`define.matter-team`.** In an organisation's record the matter that a hail opens has one team, a team of the governing state where the hail lands: the team that matter-team names, or, where the hail carries none, the home of its sender, where the sender is a bot and its home a team. An opening hail of a person, or of a bot whose home is a person, carries matter-team. In a personal record and in a channel no matter has a team, and no hail carries matter-team.
  - Cases (5): `matter-for-a-team-the-record-does-not-have`, `matter-keeps-its-team-when-the-team-leaves`, `matter-opened-by-an-owner`, `matter-opened-by-the-bot-of-a-person`, `matters-of-a-channel`
- **`define.matter-act`.** The sender may do what the hail does to a matter (define.matter-does). To open one in an organisation's record: an owner, or a holder of a grant of matter.open that reaches the matter's team; in a personal record and in a channel everybody of the record opens matters. To close one or open it again: an owner, in a channel the host, or a holder of a grant of matter.close that reaches its team. To give it another title, name or parent, to take its parent away, to add a matter it serves or a tag: an owner, in a channel the host, or a holder of a grant of matter.triage that reaches its team. The tag security, on an opening hail too, is set by one of those who may so change the matter, or by the principal of the audit team, and by nobody else. A grant reaches the teams its key in names; without that key it reaches, for a bot, the team that is its home, for a person who is no owner that person's teams, and in a personal record or a channel every matter. A DECISION is held to this as any hail; what more a decision may do, the rules of asks say. Whether a grant is in force, the next fact asks.
  - Why: Who may close a matter decides when the grants that hang on it end, and who may tag it decides how its code is reviewed. So both are held where the hail lands, by every reader alike.
  - Cases (14): `decision-of-a-member-closes-no-matter`, `link-added-without-the-right`, `matter-changed`, `matter-closed-and-opened-again`, `matter-of-a-channel-changed-by-grant`, `matter-of-a-channel-closed-by-the-host`, `matter-of-a-personal-record-closed-by-its-owner`, `matter-opened-by-a-bot-without-the-grant`, `matter-opened-by-a-member`, `matter-opened-for-another-team-than-the-grant-reaches`, `matter-opened-where-the-grant-names-teams`, `matter-short-name-taken`, `parent-taken-away`, `tag-security`
- **`define.matter-act-in-force`.** Where the sender may do it by grants alone, one of those grants is in force where the hail lands (define.grant-in-force).
  - Cases (3): `grant-ends-with-its-matter`, `grant-until-a-matter-that-is-not-there`, `one-grant-ended-and-one-in-force`
- **`define.matter-new`.** Where a hail opens a matter, or gives a matter another name than it bears, no other matter that is there bears that name. No matter that is there has the short name of a matter that the hail opens.
  - Why: People speak of a matter by its name or its six characters. Two matters that answer to one of them would be one too many.
  - Cases (5): `matter-falls-with-its-opening-hail`, `matter-name-taken`, `matter-short-name-taken-by-one-who-may-open`, `name-left-twice-by-a-fall`, `two-openings-under-one-name-in-one-commit`
- **`define.matter-no-cycle`.** Where a hail gives a matter another parent than it has, or adds a matter that it serves, that parent or served matter is not the matter itself, and no steps from it lead to the matter: steps from a matter to its parent or to a matter it serves, each matter taken once, a matter that is not there leading nowhere. To take a parent away sets no link. A hail that sets no such link is not held to this, whatever circle a fall has left (define.matters-there).
  - Why: A circle is refused where a hail would close one. It is never a reason to void a hail that had no part in it.
  - Cases (3): `circle-ended-by-taking-the-parent-away`, `circle-left-by-a-fall`, `matter-cycle`

### The rule `decision`

Applied to a DECISION that the rule matter let stand where it landed, in the pass `asks`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `decision-names-ask` | `h-decision-ask` |
| 2 | `decision-decider` | `h-decider` |
| 3 | `decision-open` | `h-decision-closed` |
| 4 | `decision-fits` | `h-decision-fit` |
| 5 | `decision-no-tie` | `h-close-tie` |

- **`define.decision-names-ask`.** A DECISION names in re one ask for a decision that is there where it lands (define.asks-there).
  - Cases (1): `decision-that-names-no-ask`
- **`define.decision-decider`.** Its sender decides that ask (define.decider).
  - Cases (5): `decision-of-nobody-who-decides`, `governing-hails-of-two-turns-that-landed-in-another-order`, `member-does-not-overrule-an-owner`, `taken-up-ask-is-decided-by-its-taker`, `talk-of-a-later-turn-that-lies-before-the-take-up-and-a-decision-in-the-next-commit`
- **`define.decision-open`.** The ask has not expired and has not been withdrawn. Where a decision is in force for the ask, the hail names that decision in supersedes and no other hail; where none is in force, it carries no supersedes.
  - Why: The first decision that closes an ask stands. Who changes their mind says which decision they take back, so that two decisions never stand side by side.
  - Cases (1): `second-decision-names-the-first`
- **`define.decision-fits`.** The hail is to the sender of the ask. An answer that is an option names an option the ask carries. The scope standing stands only on a decision of an ask of the kind decide.
  - Cases (1): `decision-fits-its-ask`
- **`define.decision-no-tie`.** The DECISION is in no tie (define.close-tie).
  - Cases (2): `two-decisions-in-one-commit`, `two-that-supersede-one-decision`

### The rule `expire`

Applied to an EXPIRE that the rule matter let stand where it landed, in the pass `asks`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `expire-open` | `h-expire-closed` |
| 2 | `expire-may` | `h-expire` |
| 3 | `expire-no-tie` | `h-close-tie` |

- **`define.expire-open`.** What the EXPIRE names is there where it lands and can still expire: an ask for a decision that is open, a decision that can lapse, or a REQUEST that carries due-by, has not expired and of which something is still owed (define.expires, define.owed).
  - Cases (1): `expire-of-what-cannot-expire`
- **`define.expire-may`.** The sender may expire it. An ask: its sender; the address its raised-by names; the person it is to; an owner; in a channel the host; and the written-at of the EXPIRE is not earlier than the decide-by of the ask, the two compared as times. A decision: the person who sent it; an owner; in a channel the host. No bot expires a decision. A REQUEST: its sender; an owner; in a channel the host; and the written-at of the EXPIRE is not earlier than the due-by of the REQUEST.
  - Why: Whether the time has come is read off two values that the two hails state. Replay reads no clock; that a day has passed before an unused decision is ended is held by the tools that send.
  - Cases (4): `ask-expired-by-its-parties`, `ask-expires`, `ask-of-a-channel-expired-by-the-host`, `request-expires`
- **`define.expire-no-tie`.** The EXPIRE is in no tie (define.close-tie).
  - Cases (2): `decision-and-expire-in-one-commit`, `two-that-end-one-request`

### The rule `claim`

Applied to a WILCO that the rule matter let stand where it landed and that claims a decision (define.claim), in the pass `asks`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `claim-open` | `h-claim-spent` |
| 2 | `claim-by` | `h-claim` |
| 3 | `claim-no-tie` | `h-close-tie` |

- **`define.claim-open`.** The decision that the WILCO claims can be used: it is in force for its ask, it says yes or takes an option, it has not lapsed, and no WILCO has claimed it.
  - Cases (1): `claim-of-a-decision-that-is-spent`
- **`define.claim-by`.** The WILCO comes from the one the decision is to.
  - Cases (1): `decision-claimed-by-the-one-it-is-to`
- **`define.claim-no-tie`.** The WILCO is in no tie (define.close-tie).
  - Cases (2): `claim-and-expire-in-one-commit`, `decision-taken-back-and-used-in-one-commit`

### The rule `submission`

Applied to a REQUEST that the rule matter let stand where it landed and that pins a head (define.pins-a-head), in the pass `asks`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `submission-signed` | `h-submission` |
| 2 | `submission-matter` | `h-submission` |
| 3 | `submission-by` | `h-submission` |
| 4 | `submission-by-in-force` | `h-grant-ended` |

Why: A change is asked into a repository by one who answers for all of it, under a matter that this record can read.

- **`define.submission-signed`.** The REQUEST stood signed by its own sender where it landed: the rule cover held it as a hail that needs a signature and found it covered by a key of its sender (define.covered, define.signed-directly).
  - Why: The pass hails reads the governing state by the order of landing, this pass by turns. Within one commit the two can differ, so that a request stood unsigned there and pins a head here. What was not signed where it landed is not made good by a later reading.
  - Cases (2): `submission-that-stood-unsigned-where-it-landed`, `submission-that-stood-vouched-for-where-it-landed`
- **`define.submission-matter`.** The REQUEST names a matter, and that matter is of this record; the rule matter found it there.
  - Why: The tags and the team of the matter of a change are read in the record that judges the change. A matter of another record cannot be read here.
  - Cases (2): `submission-that-names-no-matter`, `submission-under-a-matter-of-another-record`
- **`define.submission-by`.** Its sender may submit to the repository of the head. An owner of the governing state where the REQUEST lands may. A member may where one of that member's teams there names the repository among its places. A bot may where it holds a grant of forge.push whose key in names a team that names the repository among its places. Nobody else may. Which branches a grant of forge.push names is not asked here: a submission names a head and no branch. Whether a grant is in force, the next fact asks.
  - Cases (3): `submission-by-a-bot-without-the-grant`, `submission-by-a-member-of-another-team`, `submission-under-a-grant-for-another-team`
- **`define.submission-by-in-force`.** Where the sender may submit by grants alone, one of those grants is in force where the REQUEST lands (define.grant-in-force).
  - Why: A right that was taken away before the hail lands works no more; one taken away later voids nothing that was rightly done.
  - Cases (1): `submission-under-a-grant-that-has-ended`

### The rule `verdict`

Applied to a VERDICT that the rule matter let stand where it landed and that is a verdict on a submission (define.verdict-on), in the pass `asks`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `verdict-signed` | `h-verdict` |
| 2 | `verdict-fits` | `h-verdict` |
| 3 | `verdict-by` | `h-verdict` |
| 4 | `verdict-by-in-force` | `h-grant-ended` |
| 5 | `verdict-independent` | `h-verdict-independence` |

Why: A merge leans on the word of a reviewer whom the record names, on the very head that was submitted.

- **`define.verdict-signed`.** The VERDICT stood signed by its own sender where it landed: the rule cover found it covered by a key of its sender (define.signed-directly).
  - Cases (1): `verdict-that-stood-unsigned-where-it-landed`
- **`define.verdict-fits`.** The VERDICT names the matter that the submission names, and its first source is the first source of the submission, character for character.
  - Cases (3): `verdict-of-another-head`, `verdict-of-another-matter`, `verdict-of-another-repository`
- **`define.verdict-by`.** Its sender may review for the repository of the head. An owner of the governing state where the VERDICT lands may. The principal of the audit team may. A bot may where it holds a grant of forge.review whose key in names a team that names the repository among its places. Nobody else may. Whether a grant is in force, the next fact asks.
  - Cases (3): `verdict-by-a-bot-without-the-grant`, `verdict-by-a-member`, `verdict-under-a-grant-for-another-team`
- **`define.verdict-by-in-force`.** Where the sender may review by grants alone, one of those grants is in force where the VERDICT lands (define.grant-in-force).
  - Cases (1): `verdict-under-a-grant-that-has-ended`
- **`define.verdict-independent`.** The sender of the VERDICT is not the sender of the submission.
  - Why: Nobody reviews their own change. What of independence is read off the commits of the change, and off who started whose session, is asked where the merge is checked.
  - Cases (1): `verdict-by-the-submitter`

### The rule `merge-claim`

Applied to a WILCO that the rule matter let stand where it landed and that claims a merge (define.merge-claim), in the pass `asks`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `merge-claim-signed` | `h-merge-claim` |
| 2 | `merge-claim-fits` | `h-merge-claim` |
| 3 | `merge-claim-open` | `h-merge-claim-spent` |
| 4 | `merge-claim-by` | `h-merge-claim` |
| 5 | `merge-claim-by-in-force` | `h-grant-ended` |
| 6 | `merge-claim-independent` | `h-verdict-independence` |
| 7 | `merge-claim-no-tie` | `h-close-tie` |

Why: The order of landing decides whether the merger held the right, whether the verdict was in force and whether the matter was open. A verdict that lands after the claim does not cover it, and a right that was taken away before the claim lands works no more.

- **`define.merge-claim-signed`.** The WILCO stood signed by its own sender where it landed: the rule cover found it covered by a key of its sender (define.signed-directly).
  - Cases (2): `merge-claim-that-stood-unsigned-where-it-landed`, `merge-claim-that-stood-vouched-for-where-it-landed`
- **`define.merge-claim-fits`.** The WILCO names the matter that the verdict names, and its first source is the first source of the verdict, character for character.
  - Cases (2): `matter-named-with-the-id-of-its-own-record`, `merge-claim-of-another-head`
- **`define.merge-claim-open`.** The merge can be claimed where the WILCO lands: the submission is there and is not withdrawn; the verdict that the WILCO names is in force and says ready (define.verdict-in-force); the matter of the submission is open (define.matters-there); and no merge claim on that submission is there, whichever verdict on it that claim named.
  - Why: The first claim wins. Revision 4 counted claims by the verdict; two reviewers who each say ready would then let two claims stand for one head. A head is merged once, so claims are counted by the submission.
  - Cases (11): `claim-whose-verdict-fell-still-bars-a-second-claim`, `claim-whose-verdict-fell-still-bars-a-second-claim`, `merge-claim-after-a-block`, `merge-claim-after-the-submission-has-fallen`, `merge-claim-and-a-block-of-one-turn`, `merge-claim-on-a-verdict-that-does-not-say-ready`, `merge-claim-on-a-withdrawn-submission`, `merge-claim-where-the-matter-is-closed`, `second-merge-claim`, `second-merge-claim-on-another-verdict-of-the-submission`, `turns-run-through-a-file-void-by-its-own-reading`
- **`define.merge-claim-by`.** Its sender may merge into the repository of the head. An owner of the governing state where the WILCO lands may. A bot or a person may that holds a grant of forge.merge whose key in names a team that names the repository among its places. Nobody else may. Whether a grant is in force, the next fact asks.
  - Cases (2): `merge-claim-by-one-without-the-grant`, `merge-claim-under-a-grant-for-another-team`
- **`define.merge-claim-by-in-force`.** Where the sender may merge by grants alone, one of those grants is in force where the WILCO lands (define.grant-in-force).
  - Cases (1): `merge-claim-under-a-grant-that-has-ended`
- **`define.merge-claim-independent`.** The sender of the WILCO is not the sender of the verdict it names.
  - Cases (1): `merge-claim-by-the-reviewer`
- **`define.merge-claim-no-tie`.** The WILCO is in no tie (define.close-tie).
  - Cases (4): `merge-claim-and-expire-of-the-submission-of-one-turn`, `merge-claim-and-withdrawal-of-one-turn`, `two-merge-claims-of-one-turn`, `two-merge-claims-of-one-turn-on-two-verdicts`

### The rule `stop`

Applied to a STOP that the rule matter let stand where it landed, in the pass `asks`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `stop-act` | `h-stop` |
| 2 | `stop-act-in-force` | `h-grant-ended` |

- **`define.stop-act`.** Every address the STOP is to (define.addressees) is a bot of the governing state where it lands, and the sender may stop each of them, by role or by grant (define.holds-stop).
  - Cases (1): `stop-by-role-and-by-grant`
- **`define.stop-act-in-force`.** For each bot that the sender may stop by grants alone, one of those grants is in force where the STOP lands (define.grant-in-force).
  - Cases (3): `stop-by-a-grant-in-the-commit-of-the-hail-that-ends-it-landing-after-it`, `stop-by-a-grant-in-the-commit-of-the-hail-that-ends-it-landing-before-it`, `stop-by-a-grant-that-ended`

### The rule `presence`

Applied to an AWAY or a BACK that the rule matter let stand where it landed, in the pass `asks`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `presence-may` | `h-presence` |
| 2 | `presence-no-tie` | `h-close-tie` |

- **`define.presence-may`.** The AWAY or the BACK lands in an organisation's record, its sender is an owner of the governing state there, and it is to the principal of the organisation's team of that state and to nobody else (define.addressees).
  - Cases (2): `away-where-no-organisation-is`, `principal-away`
- **`define.presence-no-tie`.** The AWAY or the BACK is in no tie (define.close-tie): no other hail of its turn that holds the fact before this one says the other of the two.
  - Cases (1): `away-and-back-in-one-commit`

### The rule `withdrawal`

Applied to a hail of a marker of the set withdrawable that carries supersedes, that the rule matter let stand where it landed, and that the rule of its marker in this pass, where it has one, lets stand, in the pass `asks`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `withdraws-own` | `h-withdrawal` |
| 2 | `withdrawal-no-tie` | `h-close-tie` |

- **`define.withdraws-own`.** The hail names in supersedes one hail that is there where it lands (define.asks-there): a hail of the same sender, of a marker of the set withdrawable, that has not been withdrawn. An ask for a decision is withdrawn only while it is open.
  - Cases (2): `closed-ask-is-not-withdrawn`, `withdrawal-by-its-sender`
- **`define.withdrawal-no-tie`.** The hail is in no tie (define.close-tie).
  - Cases (1): `withdrawal-and-decision-in-one-commit`

### The rule `take-up`

Applied to an INFORMATION that carries take-up or hand-back and that the rule matter let stand where it landed, in the pass `asks`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `take-up-open` | `h-take-up-closed` |
| 2 | `take-up-scope` | `h-take-up` |
| 3 | `take-up-no-tie` | `h-close-tie` |

- **`define.take-up-open`.** The ask that the hail names in take-up or in hand-back is there where it lands and is open. A take-up finds it in nobody's hands; a hand-back comes from the member who has taken it up.
  - Cases (1): `take-up-of-an-ask-that-is-closed`
- **`define.take-up-scope`.** A take-up lands in an organisation's record, and its sender is a member of the governing state there whose teams hold a team of the ask (define.ask-teams). Where the sender of the ask is a person, the member oversees that person, directly or through others.
  - Cases (2): `owner-takes-nothing-up`, `take-up-outside-the-teams`
- **`define.take-up-no-tie`.** The take-up or the hand-back is in no tie (define.close-tie).
  - Cases (2): `two-hand-backs-in-one-commit`, `two-take-ups-in-one-commit`

### The rule `start`

Applied to a START that the rule matter let stand where it landed, in the pass `asks`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `start-bot` | `h-session-bot` |
| 2 | `start-may` | `h-wake` |
| 3 | `start-new` | `h-session-reused` |
| 4 | `start-room` | `h-session-cap` |
| 5 | `start-skills` | `h-start-skills` |
| 6 | `start-no-tie` | `h-session-tie` |

- **`define.start-bot`.** The bot that the START names is a bot of the governing state where it lands.
  - Cases (1): `start-of-no-bot`
- **`define.start-may`.** Its sender may start a session of that bot (define.wake).
  - Cases (8): `grant-that-has-ended-starts-and-stops-nothing`, `grant-to-wake-names-kinds`, `lead-starts-no-bot-of-another-team-and-not-itself`, `member-starts-the-bots-of-its-teams`, `organisation-s-principal-starts-a-lead`, `principals-are-an-owner-s-to-start`, `start-without-a-grant`, `starts-beside-the-governing-hail-that-makes-the-closing-of-a-matter-fall`
- **`define.start-new`.** The value of session is new for that bot: no session of that value is running, and none ran before (define.sessions-there).
  - Cases (2): `session-that-runs-is-not-started-again`, `session-value-is-spent`
- **`define.start-room`.** The bot has room: its running sessions are fewer than the sessions its entry states, and fewer than one where it states none.
  - Cases (4): `bot-has-room-for-one-session`, `room-after-a-governing-hail-lowers-it`, `room-after-a-governing-hail-raises-it`, `room-for-two-sessions-fills-and-frees`
- **`define.start-skills`.** Where the kind of the bot names skills, the START carries the key skills with one line for each of them, written as its repository, a colon and its path, and no other line. Where the kind names none, the START carries none.
  - Why: The record says which skills a session was given, and a reader can hold that list to the kind. That the starter loaded them from the tree as committed is the starter's own duty.
  - Cases (1): `start-names-the-skills-of-its-kind`
- **`define.start-no-tie`.** The START is in no tie (define.close-tie).
  - Cases (1): `two-starts-of-one-bot-in-one-turn`

### The rule `session`

Applied to an END, a CLAIM or a RELEASE that the rule matter let stand where it landed, in the pass `asks`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `session-own` | `h-session-sender` |
| 2 | `session-runs` | `h-session-ended` |
| 3 | `session-matter` | `h-session-matter` |
| 4 | `session-no-tie` | `h-session-tie` |

- **`define.session-own`.** The END, the CLAIM or the RELEASE comes from the session it names: its sender is the bot in the key bot, and the session in its from is the value of session.
  - Cases (1): `session-hails-come-from-the-session`
- **`define.session-runs`.** That session of that bot is running where the hail lands (define.sessions-there).
  - Cases (2): `claims-beside-the-governing-hail-that-makes-the-start-of-their-session-fall`, `hail-of-a-session-that-is-not-running`
- **`define.session-matter`.** A CLAIM is of a matter that no other running session of that bot holds; a CLAIM of a matter that the session holds already changes nothing. A RELEASE is of a matter that the session holds. Several bots may hold one matter, each with one session.
  - Cases (2): `sessions-hold-matters-of-other-records`, `two-sessions-of-one-bot`
- **`define.session-no-tie`.** The END, the CLAIM or the RELEASE is in no tie (define.close-tie).
  - Cases (1): `end-beside-a-claim-in-one-turn`

### The rule `forced-end`

Applied to a FORCED END that the rule matter let stand where it landed, in the pass `asks`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `forced-may` | `h-forced-end` |
| 2 | `forced-runs` | `h-session-ended` |
| 3 | `forced-stop` | `h-forced-stop` |
| 4 | `forced-no-tie` | `h-session-tie` |

- **`define.forced-may`.** The FORCED END names a bot of the governing state where it lands, and its sender may stop that bot: by role, or by a grant of hail.stop that is in force (define.holds-stop, define.grant-in-force).
  - Cases (2): `forced-end-of-a-session-that-holds-nothing`, `forced-end-of-no-bot`
- **`define.forced-runs`.** The session it names, of that bot, is running where it lands (define.sessions-there).
  - Cases (1): `forced-end-of-a-session-that-is-not-running`
- **`define.forced-stop`.** Where the session holds matters, the FORCED END names in re STOPs alone, each of them in force where it lands and to that bot (define.stop-does), and every matter the session holds is a subject of one of them: a subject is that matter where it is its reference (define.session-does), and plain words are the subject of no matter. Where the session holds no matter, its re is none.
  - Why: A session that holds work is ended by force only over a STOP it was sent and did not obey. Replay reads no clock: that the session was given its time to answer is held live by whoever files the FORCED END, before filing.
  - Cases (5): `forced-end-needs-a-stop-over-what-is-held`, `forced-ends-beside-the-governing-hail-that-makes-their-stops-fall`, `id-of-this-record-before-a-matter-of-another-record-is-no-reference`, `lifted-stop-serves-no-forced-end`, `stop-over-plain-words-is-over-no-held-matter`
- **`define.forced-no-tie`.** The FORCED END is in no tie (define.close-tie).
  - Cases (1): `forced-end-beside-a-claim-in-one-turn`

### The rule `usage`

Applied to a USAGE that the rule matter let stand where it landed, in the pass `asks`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `usage-bot` | `h-session-bot` |
| 2 | `usage-sender` | `h-usage` |
| 3 | `usage-names` | `h-usage-withdrawal` |
| 4 | `usage-no-tie` | `h-session-tie` |

- **`define.usage-bot`.** The bot that the USAGE names is a bot of the governing state where it lands.
  - Cases (1): `usage-of-no-bot`
- **`define.usage-sender`.** Its sender may send it for that bot (define.usage-may).
  - Cases (3): `checkpoints-beside-the-governing-hail-that-takes-the-team-from-their-sender`, `usage-from-each-filer-of-the-team`, `who-may-send-a-usage`
- **`define.usage-names`.** Where the USAGE carries supersedes, it names one USAGE hail that is there and counts (define.asks-there), of the same bot and the same session, that no hail has withdrawn; and its sender sent that hail, or is an owner of the governing state where it lands, or in a channel is the person the bot answers to. The host of a channel withdraws so for the bots that answer to the host and for no other, since who may send a USAGE for a bot is asked first (define.usage-may).
  - Cases (1): `usage-withdrawn`
- **`define.usage-no-tie`.** The USAGE is in no tie (define.close-tie).
  - Cases (1): `two-usages-withdraw-one-checkpoint`

### The rule `profile`

Applied to a PROFILE that the rule matter let stand where it landed, in the pass `asks`. Where a fact does not hold: the hail is void. The facts, in the order in which they are tried:

| | Fact | Code where it is the first not to hold |
|---|---|---|
| 1 | `profile-by` | `h-profile` |
| 2 | `profile-chain` | `h-profile` |
| 3 | `profile-no-tie` | `h-close-tie` |

Why: A profile is what a person says of themselves and of the bots they answer for, and what an owner says of a team. Nobody writes another's.

- **`define.profile-by`.** The subject of a PROFILE is what its key profile-for names: a person or a team of the governing state where the PROFILE lands. The profile of a person is sent by that person. The profile of a team is sent by an owner, in an organisation's record alone. Where the body speaks of bots, each of them answers to the subject in that governing state: a person speaks of the bots that answer to that person, an owner of the bots that answer to the team, and of no other.
  - Cases (6): `profile-of-a-team-by-an-owner-and-by-a-member`, `profile-of-a-team-in-a-channel`, `profile-of-a-team-that-speaks-of-bots`, `profile-of-a-team-that-the-record-does-not-have`, `profile-of-another-person`, `profile-that-speaks-of-a-bot`
- **`define.profile-chain`.** Where the subject has a profile that is there for this hail (define.profile-does), the PROFILE names that one in supersedes and no other hail. Where it has none, the PROFILE carries no supersedes.
  - Cases (3): `first-profile-that-names-the-profile-of-another`, `profile-that-names-a-profile-that-is-the-profile-no-more`, `second-profile-that-does-not-name-the-first`
- **`define.profile-no-tie`.** No other PROFILE of its turn that holds the facts before this one is for the same subject (define.close-tie).
  - Cases (1): `two-profiles-of-one-turn-for-one-subject`

## 3. Codes of this part

| Code | Exit | Meaning | Since |
|---|---|---|---|
| `h-record-incomplete` | 2 | the reader does not hold the record back to its first commit | hail/2 |
| `h-genesis` | 1 | the record does not begin with a governing hail that stands | hail/2 |
| `h-record-pin` | 1 | the record is not the one the reader pinned | hail/2 |
| `h-gov-chain-fork` | 1 | a governing hail does not name the head of its chain, or two were made at once against one head | hail/2 |
| `h-record-fixed` | 1 | a governing hail changes the kind of the record, takes signing back from enforced, or names no root keys where the head names them | hail/2 |
| `h-gov-sender` | 1 | a governing hail from a sender who may not govern the record | hail/2 |
| `h-address-listed` | 1 | an address the record does not list | hail/2 |
| `h-signature-required` | 1 | the signature the hail needs is missing or does not count | hail/2 |
| `h-key-namespace` | 1 | the key that signed does not take the namespace the hail needs | hail/2 |
| `h-key-revoked` | 1 | the key that signed was revoked later, and no cut keeps the hail | hail/2 |
| `h-pop-missing` | 1 | a key is added without the proof that its holder has it | hail/2 |
| `h-gov-monotone-dropped` | 1 | an entry of a table of the retired or revoked is gone or changed | hail/2 |
| `h-gov-not-retired` | 1 | a key or a person leaves the record and is not listed as retired | hail/2 |
| `h-key-revoked-again` | 1 | a key that is listed as revoked is listed as revoked a second time | hail/2 |
| `h-interval-scope` | 1 | an interval for a bot that the sender does not answer for | hail/2 |
| `h-key-not-own` | 1 | a person lists as retired a key that was not a key of their own | hail/2 |
| `h-root-protected` | 1 | a root key, present or former, is listed as revoked | hail/2 |
| `h-cut-not-ancestor` | 1 | a cut names a hail that is no ancestor of the hail that revokes | hail/2 |
| `h-gov-cover-dropped` | 1 | a governing hail leaves a person or a bot that had cover in the record without it | hail/2 |
| `h-id-duplicate-path` | 1 | a second file with the id of a file of the record | hail/2 |
| `h-verdict-independence` | 1 | a verdict, a submission or a claim on a verdict that is vouched for; or a reviewer or a merger who is not independent | hail/2 |
| `h-matter-form` | 1 | keys of a matter that fit no shape: a title without a name, a status on a hail of no matter, a team beside matter, a key that would change a matter of another record, matter on a PROFILE | hail/2 |
| `h-matter-unknown` | 1 | a hail names a matter, a parent or a served matter that is not there where it lands | hail/2 |
| `h-collaborator-scope` | 1 | a hail of a collaborator, or of a collaborator's bot, that is of none of the matters the collaborator's entry lists | hail/2 |
| `h-matter-team` | 1 | an opening hail without a team where the record asks one, with a team the record does not have, or with a team where no matter has one | hail/2 |
| `h-matter-act` | 1 | the sender may not do to the matter what the hail does | hail/2 |
| `h-grant-ended` | 1 | an act under a grant that is not in force: the matter its until names is closed, or is not there | hail/2 |
| `h-matter-duplicate` | 1 | a name or a short name that another matter of the record bears | hail/2 |
| `h-matter-cycle` | 1 | a matter that would reach itself along parents and served matters | hail/2 |
| `h-decision-ask` | 1 | a decision that names no ask for a decision of the record | hail/2 |
| `h-decider` | 1 | a decision from somebody who does not decide the ask | hail/2 |
| `h-decision-closed` | 1 | a decision of an ask that has expired, or one that does not name the decision in force and no other | hail/2 |
| `h-decision-fit` | 1 | a decision that is not to the sender of its ask, an option the ask does not carry, or a standing decision of an ask that is no choice | hail/2 |
| `h-close-tie` | 1 | two hails of one turn of one commit of which only one can be meant: both would change one ask for a decision or its decision, both would end one hail, both would claim the merge of one submission or one would claim it and one withdraw the submission, or one says away and one back | hail/2 |
| `h-expire-closed` | 1 | an EXPIRE of what is not there or cannot expire: an ask that is closed or has expired, a decision that is used, has lapsed, is standing or is in force no more | hail/2 |
| `h-expire` | 1 | an EXPIRE from one who may not expire it, or one written before the time the ask gives | hail/2 |
| `h-claim-spent` | 1 | a WILCO that claims a decision which cannot be used: it is in force no more, allows nothing, has lapsed or is claimed | hail/2 |
| `h-claim` | 1 | a WILCO that claims a decision which is to another | hail/2 |
| `h-submission` | 1 | a REQUEST that pins a head and is no submission: its sender did not sign it, it names no matter of this record, or its sender may not submit to that repository | hail/2 |
| `h-verdict` | 1 | a VERDICT on a submission that its sender did not sign, that is of another matter or another head, or whose sender may not review for that repository | hail/2 |
| `h-merge-claim` | 1 | a WILCO that claims a merge and that its sender did not sign, that is of another matter or another head, or whose sender may not merge into that repository | hail/2 |
| `h-merge-claim-spent` | 1 | a WILCO that claims a merge which cannot be claimed: the submission is withdrawn or there no more, the verdict is not in force or does not say ready, the matter is closed, or the merge is claimed | hail/2 |
| `h-stop` | 1 | a STOP to an address that is no bot of the record, or from one who may not stop that bot | hail/2 |
| `h-presence` | 1 | an AWAY or a BACK that is not an owner's word to the principal of the organisation's team | hail/2 |
| `h-withdrawal` | 1 | a hail that withdraws what is not there, is another sender's, cannot be withdrawn, is withdrawn already, or is an ask for a decision that is open no more | hail/2 |
| `h-take-up-closed` | 1 | a take-up of what is no open ask or is in another's hands, or a hand-back from one who has not taken the ask up | hail/2 |
| `h-take-up` | 1 | a take-up from one who is no member over a team of the ask | hail/2 |
| `h-session-bot` | 1 | a START or a USAGE that names no bot of the record | hail/2 |
| `h-wake` | 1 | a START from one who may not start a session of that bot | hail/2 |
| `h-session-reused` | 1 | a START of a session that is running or has run before | hail/2 |
| `h-session-cap` | 1 | a START of a bot that has no room for one session more | hail/2 |
| `h-start-skills` | 1 | a START that does not name the skills of its bot's kind, each and no other | hail/2 |
| `h-session-sender` | 1 | an END, a CLAIM or a RELEASE that does not come from the session it names | hail/2 |
| `h-session-ended` | 1 | a hail of a session that is not running | hail/2 |
| `h-session-matter` | 1 | a CLAIM of a matter that another session of the bot holds, or a RELEASE of a matter the session does not hold | hail/2 |
| `h-forced-end` | 1 | a FORCED END that names no bot of the record, or comes from one who may not stop that bot | hail/2 |
| `h-forced-stop` | 1 | a FORCED END of a session that holds matters without the STOPs in force that cover them, or with a re where it holds none | hail/2 |
| `h-usage` | 1 | a USAGE from one who may not send it for that bot | hail/2 |
| `h-usage-withdrawal` | 1 | a USAGE that names in supersedes what is no checkpoint of that session, is withdrawn already, or is another sender's | hail/2 |
| `h-session-tie` | 1 | hails of one turn of one commit of which not all can be meant, or whose order nothing tells: two starts of one bot, an end beside a claim or a release of one session, two hails on one bot's hold of one matter, two running totals of one session, or two that withdraw one checkpoint | hail/2 |
| `h-path-mismatch` | 1 | a hail that lies at no path of its marker, the date of its id and its id | hail/2 |
| `h-profile` | 1 | a PROFILE that its sender may not send for that subject, that speaks of a bot of another, or that does not follow the profile its subject has | hail/2 |
| `h-history-rewrite` | 1 | the commit at which this reader last read the record is no commit of its branch | hail/2 |
| `h-redaction-invalid` | 1 | a REDACTION that names no file it may take, or not its after lines, or one that is taken already; or a tombstone that no standing REDACTION allows | hail/2 |
| `h-redacted` | 1 | a hail that a REDACTION took | hail/2 |
| `h-record-merge` | 2 | a file that a commit with more than one parent brings to a record, or that lands after such a commit | hail/2 |
| `h-events-mutated` | 1 | a path under events that a later commit changed or took away | hail/2 |

## 4. Sets of this part

| Set | Holds |
|---|---|
| `namespace-decision` | `DECISION` |
| `namespace-governance` | `GOVERNANCE`, `SELF-GOVERNANCE`, `REDACTION` |
| `direct-only` | `VERDICT` |
| `always-covered` | `AWAY`, `BACK`, `EXPIRE`, `FORCED END`, `STOP` |
| `withdrawable` | `INFORMATION`, `ADVICE`, `WARNING`, `QUESTION`, `ANSWER`, `REQUEST`, `STOP` |

## 5. What revision 4 held here and this part does not

- Lines 745-746, 752-753 of revision 4, dropped: The root cut, the hails it removed, and a root hail built on a voided base. The Owner's ruling of 8 Dec 2026: the chain is one line, and every governing hail names the head.
- Lines 750, 754, 756-762 of revision 4, dropped: GOVERNANCE hails signed by a key that is no root key. The Owner's ruling of 8 Dec 2026: under rules-version 1 the root keys alone govern.
- Lines 714 of revision 4, dropped: That a block must verify where its key is declared, in a record without signing. A record that names no root keys declares no key, so there is nothing to hold a block to; a block there counts for nothing.
- Lines 564-566 of revision 4, dropped: The bridge to hail/1: answering an ask of the old edition and carrying old rulings forward. By the Owner's ruling of 8 Dec 2026 every existing hail is archived, and hail/2 reads and names no earlier edition.
- Lines 380 of revision 4, to the rules of the body, earlier in this file: Who the people of a channel are is a rule of one governing hail.
- Lines 441 of revision 4, to the table of fields, earlier in this file: Which tables a person's own part holds is a rule of one hail.
- Lines 433, 716 of revision 4, to the duties of tools: What a tool shows a signer before a root key signs, and the labels a view gives a hail, bind tools while they run; replay gives the facts they show.
- Lines 710, 828 of revision 4, to the rules of the record's layout, later in this file: That a filed file never changes, and over which bytes a hash is taken, are rules of the tree of a record.
- Lines 790 of revision 4, to the rules of each marker and of redaction, later in this file: Which standing hails name a void one is said in define.names-void. What a redaction takes from the hails that name a redacted hail is said with the rules of redaction.
- Lines 442 of revision 4, to the rules of each hail that a key signs, later in this file: A key may list any of the three namespaces. Whether its holder, by role or standing, may send a hail of that namespace is asked where that hail is judged.
- Lines 595-596, 699, 702, 709 of revision 4, to the duties of tools: What a tool asks before it files a hail for a sender, that every block of a hail it files verifies and none stands twice, that the tool which opens or joins a record makes each bot its key, the label a view gives a vouched hail, and the state of each single block. Replay gives how a hail is covered; a tool asks and shows.
- Lines 783 of revision 4, to the rules of each marker and of redaction, later in this file: What a marker asks where its hail lands beyond its signature, and what a redaction takes.
- Lines 346, 348-352, 898-899, 904 of revision 4, to the duties of tools: Clocks, rings, digests and what a screen shows are live: replay computes none of them. It gives what they need: what is owed and by whom (define.owed), and what was handed back.
- Lines 339 of revision 4, to the duties of tools: That an answer stops the clock of the bot that waits is live: replay runs no clock, and gives what is owed and what closed it (define.owed-closes).
- Lines 842, 844 of revision 4, to the duties of tools: What a session owes when it starts is what replay gives as owed (define.owed). That a session works that list out before it works, and that it does not take a record it cannot read for a record that owes nothing, is the session's.
- Lines 853 of revision 4, to the duties of tools: That the next hail filed tells of the sessions a lowered cap ended. Replay ends them where the governing hail stands (define.session-ends-with).
- Lines 340 of revision 4, to the duties of tools: Replay reads the commits and their files and no source (define.record): a hail that landed stands as it landed, whatever became of what it cites. That a source is gone is said by the tool that looks for it.
- Lines 341 of revision 4, to the duties of tools: In a record an id is of one file, and a second file that bears it counts for nothing (define.lands-once). What a bot does with a hail it is handed twice, with an id it has seen under other bytes, and when it cannot read its own history, is the bot's: replay sees none of it.
- Lines 896, 902 of revision 4, to the duties of tools: That a bot files a WILCO before it acts on what a gate answered from a standing decision: that WILCO names an ANSWER and claims nothing here (define.claim). That a change of what a decision cited stops the bot, and that a bot which fell after its WILCO does not try again: each is the bot's own check before it acts. Replay keeps the one claim.
- Lines 357, 359-361, 363-364, 601, 893 of revision 4, to the duties of tools: What a bot checks before it acts on a decision; what it does with a request from outside; that consent, a chat and a transport are no hails; what a carried hail is worth; and how the gate answers a bot's need of the owner. Each is asked by the bot or the tool that acts. Replay gives them what stands: the decision in force, whether it is claimed, whether it has lapsed.
- Lines 394-395, 557-561 of revision 4, to the duties of tools: That a view shows the host when a collaborator's stay is meant to end, and that an origin is a claim nobody checked. And the direction between records: which record may name a matter of which other is held by the tool that drafts and sends, against the records its user has pinned; replay reads one record and knows no other.
- Lines 548 of revision 4, to the rules of asks and decisions, later in this file: That deciding authority rolls up along matter-parent alone: who may decide for a matter is said with the rules of decisions. That counts roll up along it is a view of tools. This part holds the parent, the served matters and that no hail closes a circle.
- Lines 553 of revision 4, to the rules of the merge commit and of tiers, later in this file: That a matter tagged security raises a change to the critical tier is said with the tiers. This part holds who may set the tag, and that it stays; that every change of code is of a matter of the organisation's own record is held by the rule of a submission (define.submission-matter).
- Lines 607-608, 610-615, 617-619, 621-633, 635, 651-665 of revision 4, to the rules of the merge commit and of tiers, later in this file: How a code repository names its record, the tier of a change, the merge commit and its check are read off the code repository. This part holds what the record alone says: the submission, the verdicts on it and the merge claim.
- Lines 645 of revision 4, to the rules of the merge commit and of tiers, later in this file: That the reviewer wrote and signed no commit of the change, and who started whose session, are read off the commits of the change where the merge is checked. This part holds that the reviewer is not the submitter and not the merger.
