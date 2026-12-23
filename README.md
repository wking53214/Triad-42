# Triad+42

An advisory cognitive review harness.

## What this is

Triad+42 is a review mechanism made of three lenses and one separate synthesis
step. Red attacks assumptions. Gray maps structure. Green tests the idea against
systems that actually exist. Then 42 looks for a genuinely new insight in what
the three of them turned up.

This package does not do any of that thinking. A human or a model does the
thinking. What the package does is hold the reviewer to the rules.

That split is deliberate. The framework says the mechanism is advisory and
carries no authority. Software that judged the content of findings would be
claiming exactly the authority the framework denies it. So the harness never
decides whether a finding is serious, whether an analogy is apt, or whether an
insight is novel. It only refuses records that break the framework's own rules.

## Role Within ≡TACK

≡TACK is the owner's whole library of repositories; STACK is the same family under another spelling (as declared in the CCC and experimental READMEs, not checked beyond that).

- **What it is.** An advisory review harness: it holds a reviewer (a person or a model) to the rules of the Red, Gray, Green and 42 stages. It does no thinking of its own.
- **Authority matrix.** Evaluation of the review's form only (stage order, labels, severity, novelty gate). It carries no authority over content. It enforces the framework's rules on its own records, and only for a caller that goes through the pass methods (see "What the enforcement does not cover"). It does not define policy beyond the framework's own rules, authorize, authenticate, or store durable evidence; a pass or a session exports to JSON and does not load back. Integrity manifests (`triad42.integrity`) attest content identity only.
- **Does not own.** Whether a finding is serious or an insight is real, the record of what a human adopted (CCC), or admission (CNS via link).
- **Depends on.** The standard library. CCC is an optional install for handing output off.
- **Depended on by.** Link imports `triad42.ccc_handoff` and `triad42.retrieval` (`link/admission.py`, `link/revocation.py`, `link/door.py`, `link/recurrence.py`, `link/calibration.py` at Link `a48734a`). Link's `pyproject.toml` pins Triad-42 at `e908e32`, 12 commits before `a9f2543`, so Link exercises that commit, not this head.
- **Fail behavior.** Closed on rule breaks made through the pass methods: out-of-order stages, label changes and re-declared verdicts are refused. It cannot judge the quality of the reviewer's thinking, so a wrong but well-formed review passes.
- **Bypass conditions.** The checks sit on the methods. A finding, a gate record and the verdict can no longer be changed in place, a hand-built 42 record is refused, and Red cannot be read while Gray's independent phase is open. One case is still open: a derived finding can be added by hand during Red (see "What the enforcement does not cover"). A finding added under an id already on the record is now refused. Treat the harness as a discipline for a cooperating reviewer, not as a barrier against code that holds the pass object.

EXECUTED 2026-12-09 at `fa91124`, Python 3.13, each run in its own fresh environment. With pytest only (the command under "Running it"): 78 passed, 3 skipped (the two CCC test files and the CNS one). With the `ccc` extra and `TRIAD42_REQUIRE_CCC=1`, as CI's first job runs: 105 passed, 1 skipped. With both extras and both switches, as CI's second job runs: 152 passed, 0 skipped, at the pins `pyproject.toml` had then (CCC `d133b81`, CNS v4.4.0). Both example scripts exit 0. Not run: GitHub CI, Python 3.11 and 3.12.

## What it enforces

**The stages run in order.** Red, then Gray, then Green, then 42. Trying to
ground an idea before anyone has attacked it is rejected. The order matters
because Green's job produces confidence, and if Green went first that confidence
would reach Red as a premise instead of a claim to be tested.

**Epistemic labels survive.** Everything entering or leaving a pass is marked as
a fact, an inference, an assumption, a decision, a recommendation, or unknown.
Those marks do not change on their own. A recommendation that survives ten
reviews is still a recommendation. Inside Triad+42 a label cannot change at all:
there is no relabel operation, and a labeled item is immutable. Changing what a
claim is, or recording that a human adopted it, happens in CCC, never here.
This is the rule that stops a suggestion from quietly becoming a premise three
passes later.

**Findings carry severity, and volume does not aggregate.** Every Red finding is
marked critical, high, medium, or low, by the reviewer. A failing verdict can
only rest on a critical or high finding. Fifty medium findings do not add up to
a failure. This closes off the review that looks rigorous because it is long.

**Three findings in one place force an examination.** One finding is an anomaly
and gets recorded. Two is a pattern, and the reviewer may look for a shared
cause. Three is a mandate: the examination is required, and escalation is
assumed to be the right answer.

Declining to escalate at that point is allowed, but it costs something. The
reviewer has to give a separate, distinct origin for each finding in the group.
Saying "these are unrelated" is not accepted. Giving the same explanation for
all three is not accepted either, because one explanation covering three
findings is a shared cause, which is an escalation rather than an exemption from
one.

Escalation moves exactly one step. Three low findings with a shared cause
produce one medium, never a high. That new finding can go on to join a group of
its own, so a real systemic problem can climb, but it climbs one rung at a time
with a named reason at each step.

If the reviewer senses something is wrong but cannot name what, the examination
can return "requires human decision." That result cannot be folded into any
other verdict.

**Gray works in two phases, and the second one is what catches cross-cutting
causes.** In the first phase Gray reads the architecture on its own, with no
access to what Red found. Asking for Red's findings is what seals that phase:
Gray cannot see them without first putting its own observations on the record.
That keeps Red's framing of the problem from shaping Gray's structural read,
which is the same reason Green runs after Red rather than before.

In the second phase Gray can record a cross-cutting observation, which is one
structural cause showing up in separate places. It has to name the cause, cite
the findings, and span at least two distinct scopes. One that stays inside a
single scope is same-scope accumulation, which is Red's clustering job.

That division is deliberate. Red's 1/2/3 rule measures accumulation inside one
scope, so unrelated findings that happen to sit near each other do not cluster.
A cause that spans scopes is invisible to that rule by design, and it is Gray's
to find.

A cross-cutting observation never changes severity. Gray does not hold severity,
because severity gates the failing verdict and holding it would give Gray a veto
it was not granted.

**Gray says what it concluded.** Before Gray closes it records whether the
structure holds, is compromised, or could not be assessed, with a reason. If it
closes without saying, the record says it could not assess rather than leaving a
blank. This matters because the disagreement check used to read Gray's silence
as agreement, which treated "looked and found nothing wrong" and "did not look"
as the same state. They are not.

**Green has to say where the analogy fails.** A grounding that only says where
the comparison holds is incomplete and gets rejected. Green also has to declare
whether an analogy is new or a repeat of one already used in this session, and
the harness checks that claim against the session's history. Using the same
comparison twice does not establish the point twice.

**42 runs a gate before anything is called an insight.** Five checks in order:
is it already stated, is it just a rename, is it an abstraction of something
that already exists, does it identify a genuinely new relationship, and does it
actually matter. Failing any of them ends the gate and produces "no 42
identified," with a record of which check failed. Being an abstraction is not a
failure, but it changes the label the result carries, so an abstraction cannot
be presented as a discovery.

"No 42 identified" is a complete and correct answer. The harness will produce it
by default rather than let the format pressure a reviewer into inventing
something.

**Verdicts are declared, then checked.** The reviewer states the verdict. The
harness only asks whether the record can carry it. Declaring failure with no
blocking findings is rejected. Declaring everything clear while blocking
findings sit on the record is rejected. If Red raised blocking findings while
Gray found nothing structurally wrong and Green established grounding, the
default is to route the disagreement to a human, and overriding that requires a
written reason.

## What the enforcement does not cover

The rules above are checked when a reviewer goes through the pass methods.
They are not a boundary against code that holds the pass object.

Four cases were run on 2026-11-17 at `e908e32` (EXECUTED) and closed afterwards
(the first bullet below holds two of them).
Each now has a test in `tests/test_triad42.py`:

- **A sealed finding could be edited, and the verdict assigned directly.**
  Findings and 42 gate records are now frozen, and `verdict` and
  `verdict_reason` are read-only. To change a finding, add a new one: the old
  one stays on the record (an id already on the record is refused, see below).
- **The 42 gate could be skipped.** `record_42` now accepts only a record that
  `run_gate()` or `no_candidate()` produced, and only once. A caller who
  imports the private marker in `deepthought.py` can still forge one.
- **Gray could read Red before committing.** `rp.red` now raises while Gray's
  independent phase is open, and `to_dict()` withholds Red's findings then.
  `red_findings_for_gray()` ends that phase.

A fifth case was run on 2026-12-10 at `a9f2543` (EXECUTED, Python 3.13) and
closed afterwards, also with a test in `tests/test_triad42.py`:

- **A finding id could be reused during Red.** The Red ledger stores findings
  by `finding_id`, and `rp.red.add(Finding(..., finding_id=<an id already on
  the record>))` replaced the earlier finding and left no trace of it (a HIGH
  finding was replaced by a LOW one). `FindingLedger.add` now raises
  `EscalationError` for an id already on the record and records nothing, so
  the earlier finding stays as it was.

Still open (EXECUTED 2026-11-17 and not re-run here):

- **Escalation is one step only through an examination.** `rp.red.add(...)`
  accepts a hand-built finding marked as derived from three LOW findings at
  CRITICAL, during Red. Severity is the reviewer's to assign in any case; what
  is not held is the record that a derived finding came from an examination.

Bypass routes, in one place: (1) the open case above, a hand-built derived finding added during Red; (2) importing the private marker in `deepthought.py` to forge a 42 record; (3) any code that holds the pass object and goes around its methods.

The CCC handoff has limits of its own, set out under "Handing output to CCC".
Without `attestation_key`, a record that only names a candidate's id no longer
makes `hand_off` skip that candidate, but a record someone else wrote with the
candidate's exact text and metadata, or an erased one with its metadata, still
counts as delivered. With a key, an erased record is likewise not checked.

`DECISIONS_PENDING.md` names the shape behind the three defects fixed in 2.1.0:
a guard on the method while the object stays open. The open case is the same
shape.

## What comes out

Every pass produces a full record: the labelled inputs, every finding with its
severity, every examination and what it concluded, every grounding with its
break statement, the 42 gate result, and the verdict with its reason.

The record exports one way, to JSON. A pass or a session does not load back in
(single records can: `Finding.from_dict` and `LabeledItem.from_dict`). That is
intentional. A pass is a historical event, and rehydrating one so it could be
edited would make the history rewritable, which defeats the point of keeping it.

## Running it

`python3 example_pass.py` runs a complete worked pass, including a verdict that
gets rejected and then corrected.

`python3 example_cross_cutting.py` runs two-phase Gray against the three real
defects found in v2.0.0, showing why Red's clustering cannot connect them and
Gray can.

`python3 -m pytest tests/` runs the suite. The rules above have tests for the
accepted and the rejected case; the open cases under "What the enforcement does
not cover" have none.

No dependencies outside the standard library. Python 3.11 or newer. CCC is an
optional install, needed only to hand output off (below).

Install and extras, from a checkout:

```bash
pip install -e ".[dev]"            # pytest only
pip install -e ".[ccc]"            # adds CCC (pinned by commit), for ccc_handoff
pip install -e ".[ccc,cns]"        # adds CNS (pinned v4.5.1), for cns_connector
```

CI (`.github/workflows/tests.yml`) runs on Python 3.11, 3.12 and 3.13, in two jobs: the first installs the `ccc` extra and makes the CCC handoff tests mandatory (`TRIAD42_REQUIRE_CCC=1`) and runs both examples, the second adds the `cns` extra and makes the CNS tests mandatory.

The public API is what `triad42/__init__.py` exports: the stage engines and `ReviewPass` and `Session`, the finding, grounding and 42 gate records and their ledgers, the `Label` and `LabeledItem` types, the error classes (all based on `Triad42Error`), the retrieval store, and the integrity, telemetry and observation helpers. `ccc_handoff` and `cns_connector` are imported as modules and are not re-exported. For a module by module account of what is implemented, see [CURRENT_ARCHITECTURE.md](CURRENT_ARCHITECTURE.md).

## Origin, promotion, and erasure belong to CCC

Earlier versions of this harness kept their own record of who originated each
claim, allowed a claim to be promoted to fact with a human authorization, and
handled erasure. As of 3.0.0 all of that is gone from Triad+42, on purpose.

A review tool that can certify facts is the authority creep the framework is
meant to prevent, and two separate copies of the same origin rules drift apart.
CCC (the Cognitive Continuity Constitution) is now the single owner of those
rules. The removed code is preserved in the Graveyard repository under
`triad-42/2026-10-06-origin-rules`.

What that leaves Triad+42 with is a clean division of labor: the Triad thinks,
CCC remembers and guards, humans decide.

## Handing output to CCC

`triad42.ccc_handoff.hand_off(session, ccc_system, *, attestation_key=None)`
records every candidate from a session into CCC. What it guarantees is fixed,
not configurable, except where the bullet on `attestation_key` says otherwise:

- **Always machine-originated, under one identity.** Every record arrives in CCC
  from the model actor `triad42`. There is no actor parameter, so Triad+42
  output can neither arrive as human-originated nor borrow a human-looking name.
  Records arrive at CCC standing `UNKNOWN`; the Triad's own label stays in
  topics and in metadata as `candidate_kind`.
- **A real CCC only.** The target must be a CCC system. Handing output to
  anything else is refused rather than counted as delivered.
- **Nothing dropped.** Candidates never shown to the human go across with their
  not-surfaced status and the reason, so "what did you not show me" still has an
  answer after the session ends. A pass that was started but never harvested
  blocks the handoff, since its output would otherwise go missing unnoticed.
- **Never twice, and erasure sticks.** What counts as already delivered is
  decided by what the target CCC holds for this session, including material a
  human erased. Handing off again never duplicates output and never brings
  erased material back. Which held records count is set out in the next two
  bullets.
- **Without a key, a record counts only if it holds the candidate's text.**
  Without `attestation_key` nothing authenticates a record in the target, so a
  record for this session stands for a candidate only if it carries that
  candidate's pass id, kind, source id and text digest, and its text (unless
  erased) has that digest. A record that merely names the session and the
  candidate's id no longer stops the candidate being recorded; `hand_off`
  delivers rather than skips (EXECUTED 2026-12-10 at `a9f2543`, before the fix:
  a record another actor wrote under those fields made `hand_off` record
  nothing; `tests/test_ccc_handoff.py` now covers it). Two limits stay without
  a key: a record someone else wrote with the candidate's exact text and those
  fields counts as delivered, so the text is in CCC but the surfacing status and
  reason on it are theirs; and an erased record carrying those fields counts,
  since erased text cannot be compared and erasure has to stick.
- **With a key, records are checked.** With `attestation_key` (the caller's
  bytes; there is no default, and nothing in Triad+42 stores it) every record is
  stamped with CCC's HMAC-SHA256 attestation, and a record for this session
  without a valid stamp makes `hand_off` raise `ValueError` and record nothing.
  The stamp is checked only on records whose text is still held: an erased
  record has no text to check, so it still counts as delivered and its
  candidate is skipped, whoever wrote it (EXECUTED 2026-12-10 at `a9f2543`: a
  record another actor wrote under those fields, then erased by a human, made
  `hand_off` with a key record nothing and raise nothing). Records handed off
  without a key carry no stamp, so a session handed off without a key and then
  with one is refused; hand it to a fresh CCC system instead.
- **No silent skip.** If CCC is not installed and you ask for a handoff, it
  raises. A handoff that quietly did nothing would look like one that worked.

Install CCC with `pip install -e ".[ccc]"`. CI installs it and fails, rather
than skips, if the handoff tests cannot run.

Where Triad+42 output feeds a governed decision inside ≡TACK, the rule is "no
CCC record, no use": the integration point refuses output that was not handed
off. That check lives at the integration point, not here, so Triad+42 still runs
on its own for plain review work.

## Binding a CNS verdict (optional)

`triad42.cns_connector` lets a CNS verdict about one piece of review output be
tied to exactly that output. For a surfaced candidate it computes the CNS digest
of the same content CNS's admission gate already binds when Link hands Triad
output on (the source `triad42`, the candidate id, and the SHA-256 of the text),
under the subject `triad42:<candidate id>`, and `binds(result, candidate)` says
whether a `cns.gate.GateResult` was issued against it. It is binding only: it
judges nothing, and CNS judges nothing for Triad+42 through it. Nothing else in
the package imports CNS. Install it with `pip install -e ".[cns]"`; CI runs the
suite once without it and once with it, where the connector tests may not skip.

## The retrieval right

Everything a pass detects goes into the session's candidate store, whether or
not it was shown. Not surfacing something is a presentation decision and never a deletion,
so every candidate stays queryable by kind, scope, pass, and surfacing status,
along with the stated reason it was or was not shown.

Insights that fail the 42 gate are kept too. A rejected insight is still a
detected one, and the record of which check it failed is worth more later than
the insight would have been.

The store is append-only for the life of the session. There is no delete. It
is working memory, not the durable record: the durable copy, and the human's
right to erase it, live in CCC after a handoff. Keeping a long-lived copy here
instead would create a shadow record that an erasure in CCC could not reach.

## The reasoning layer is deliberately empty

An automated Red, Gray, and Green would make this a system that performs reviews
rather than one that governs them. The interfaces for that are written down and
nothing implements them.

The reason is not effort. If all three lenses are the same model wearing three
sets of instructions, there is currently no stated way to demonstrate they stayed
distinct, and three prompts that quietly collapse into one reviewer would produce
output that looks like a Triad without being one.

There is a second reason. Severity is what gates a failing verdict, so anything
that assigns severity holds veto power. The Red interface therefore returns
findings without severity, and four questions are written into that module that
have to be answered before anything fills the slot.

## Records are write-once

Ledgers seal when their stage closes, so nothing can be added to Red after Red
is done. Verdicts can be declared once. Every record carries the time it was
created, and a verdict carries the time it was declared.

None of this was true in 2.0.0. All of it came out of an adversarial pass that
found six ways to get around the rules, which are now regression tests. One
more of the same kind is open; see "What the enforcement does not cover".

## What is still open

Eight design questions were answered with defaults rather than decisions. They
are written up in [`DECISIONS_PENDING.md`](DECISIONS_PENDING.md) with the alternatives that were
considered. None of them should be treated as settled.

## Operational upgrades

Three non-authoritative facilities are available:

- `triad42.integrity` creates SHA-256 manifests for canonical exported
  representations. A digest attests only to content identity, not truth,
  provenance, or epistemic status.
- `triad42.telemetry` collects read-only pass counters for operations. The
  counters are never consulted by stage, severity, verdict, or novelty logic.
- `triad42.observations` detects surface linguistic patterns while preserving
  the exact original text. Signals are reviewer metadata only; they do not
  rewrite claims or determine their status.

These facilities are isolated from the constitutional decision path. They are
observability and boundary conveniences, not reasoning engines.

History: [ORIGIN.md](ORIGIN.md). License: Apache-2.0, see [LICENSE](LICENSE).
