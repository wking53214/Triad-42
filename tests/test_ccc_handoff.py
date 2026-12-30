"""The handoff to CCC: machine-only, nothing dropped, never twice, never silent.

These tests run against the real CCC package. CI installs it and sets
TRIAD42_REQUIRE_CCC=1, so there a missing CCC fails the build instead of
quietly skipping. Locally they skip only when CCC is not installed.
"""

import os
import warnings

import pytest

if os.environ.get("TRIAD42_REQUIRE_CCC") == "1":
    import ccc  # noqa: F401  (CI sets this: a missing CCC must fail, not skip)
else:
    ccc = pytest.importorskip("ccc", reason="CCC is not installed")

from ccc import Actor, ActorType, CCCSystem, EpistemicStatus, ProvenanceStatus  # noqa: E402

from triad42 import (  # noqa: E402
    Label,
    LabeledItem,
    Session,
    Severity,
    SurfacingStatus,
)
from triad42 import ccc_handoff  # noqa: E402
from triad42.ccc_handoff import HANDOFF_REASON, SOURCE_TAG, hand_off  # noqa: E402


def _session_with_output() -> tuple[Session, str, str]:
    session = Session()
    rp = session.start_pass(LabeledItem("The plan as written.", Label.ASSUMPTION))
    shown = rp.add_finding("Step 3 has no rollback.", Severity.HIGH, scope="plan")
    hidden = rp.add_finding("Naming is inconsistent.", Severity.LOW, scope="docs")
    session.harvest(rp, surfaced_ids={shown.finding_id})
    return session, shown.finding_id, hidden.finding_id


def test_every_candidate_is_recorded_as_machine_originated():
    session, _, _ = _session_with_output()
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    recorded = hand_off(session, system)

    assert len(recorded) == len(session.candidates.all()) == 2
    for artifact_id in recorded.values():
        artifact = system.store.require_artifact(artifact_id)
        assert artifact.origin.kind is ActorType.MODEL
        assert artifact.machine_origin
        assert artifact.provenance_status is ProvenanceStatus.ASSISTANT_PROPOSED
        assert artifact.epistemic_status is EpistemicStatus.UNKNOWN
        assert SOURCE_TAG in artifact.topics


def test_not_surfaced_candidates_go_across_with_their_reason():
    session, shown_id, hidden_id = _session_with_output()
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    hand_off(session, system)

    by_source = {}
    for cand_id, art_id in session.handed_off.items():
        meta = system.store.require_artifact(art_id).metadata
        by_source[meta["source_id"]] = meta
    assert by_source[shown_id]["surfacing_status"] == SurfacingStatus.SURFACED.value
    hidden = by_source[hidden_id]
    assert hidden["surfacing_status"] == SurfacingStatus.NOT_SURFACED.value
    assert hidden["surfacing_reason"].strip()


def test_handoff_never_records_the_same_candidate_twice():
    session, _, _ = _session_with_output()
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    first = hand_off(session, system)
    second = hand_off(session, system)
    assert len(first) == 2
    assert second == {}
    assert len(session.handed_off) == 2


def test_later_output_is_handed_off_incrementally():
    session, _, _ = _session_with_output()
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    hand_off(session, system)
    rp = session.start_pass(LabeledItem("The revised plan.", Label.ASSUMPTION))
    rp.add_finding("Revision still lacks rollback.", Severity.HIGH, scope="plan")
    session.harvest(rp)
    assert len(hand_off(session, system)) == 1
    assert len(session.handed_off) == 3


def test_there_is_no_way_to_choose_the_actor():
    import inspect

    assert set(inspect.signature(hand_off).parameters) == {"session", "system", "attestation_key"}
    session, _, _ = _session_with_output()
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    for art_id in hand_off(session, system).values():
        origin = system.store.require_artifact(art_id).origin
        assert origin.kind is ActorType.MODEL
        assert origin.actor_id == SOURCE_TAG


def test_ccc_refuses_to_promote_handed_off_output_on_a_model_s_say_so():
    """The point of the handoff: CCC, not Triad+42, guards promotion."""
    from ccc.errors import ConstitutionViolation

    session, _, _ = _session_with_output()
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    art_id = next(iter(hand_off(session, system).values()))
    with pytest.raises(ConstitutionViolation):
        system.accept(art_id, actor=Actor.model("triad42"), reason="looks right",
                      authorization_basis="model consensus")


def test_human_erasure_in_ccc_reaches_handed_off_output():
    session, _, _ = _session_with_output()
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    art_id = next(iter(hand_off(session, system).values()))
    system.erase(art_id, actor=Actor.human("william"), reason="not mine to keep",
                 authorization_basis="owner request")
    assert system.store.require_artifact(art_id).state.value == "ERASED"


def test_handoff_records_its_reason_in_the_audit_trail():
    session, _, _ = _session_with_output()
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    recorded = hand_off(session, system)
    reasons = {
        e.reason for e in system.audit_trail.all()
        if e.object_id in set(recorded.values())
    }
    assert reasons == {HANDOFF_REASON}


def test_missing_ccc_raises_instead_of_skipping(monkeypatch):
    import builtins

    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "ccc":
            raise ImportError("simulated: CCC not installed")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)
    session, _, _ = _session_with_output()
    with pytest.raises(ImportError, match="never skips"):
        ccc_handoff.hand_off(session, CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True))
    assert session.handed_off == {}


def test_a_stand_in_target_is_refused_and_does_not_count_as_delivered():
    session, _, _ = _session_with_output()

    class StandIn:
        def ingest(self, *a, **k):
            raise AssertionError("should never be called")

    with pytest.raises(TypeError):
        hand_off(session, StandIn())
    assert session.handed_off == {}
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    assert len(hand_off(session, system)) == 2


def test_a_second_ccc_system_receives_everything():
    session, _, _ = _session_with_output()
    first, second = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True), CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    assert len(hand_off(session, first)) == 2
    assert len(hand_off(session, second)) == 2
    assert hand_off(session, first) == {}
    assert len(first.store.artifacts) == len(second.store.artifacts) == 2


def test_harvesting_a_pass_twice_does_not_double_record():
    session = Session()
    rp = session.start_pass(LabeledItem("The plan.", Label.ASSUMPTION))
    rp.add_finding("Step 3 has no rollback.", Severity.HIGH, scope="plan")
    session.harvest(rp)
    session.harvest(rp)
    assert len(session.candidates.all()) == 2
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    assert len(hand_off(session, system)) == 1
    assert len(system.store.artifacts) == 1


def test_an_unharvested_pass_blocks_the_handoff():
    session, _, _ = _session_with_output()
    session.start_pass(LabeledItem("Started, never harvested.", Label.ASSUMPTION))
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    with pytest.raises(ValueError, match="never harvested"):
        hand_off(session, system)
    assert len(system.store.artifacts) == 0


def test_handing_off_again_never_resurrects_erased_material():
    session, _, _ = _session_with_output()
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    art_id = next(iter(hand_off(session, system).values()))
    system.erase(art_id, actor=Actor.human("william"), reason="remove it",
                 authorization_basis="owner request")
    assert hand_off(session, system) == {}
    assert len(system.store.artifacts) == 2
    assert system.store.require_artifact(art_id).content is None


def test_the_handoff_works_on_a_ccc_built_with_a_real_permission_and_verifier():
    """Not only on a CCC that opted out: with a write permission that allows `ingest` and a human verifier that
    allows nothing, the handoff records every candidate, and CCC still refuses any other write."""
    from ccc.errors import WritePermissionRefused

    asked = []

    def write_permission(request) -> bool:
        asked.append(request.operation)
        return request.operation == "ingest"

    system = CCCSystem(write_permission=write_permission, human_verifier=lambda request: False)
    session, _, _ = _session_with_output()

    recorded = hand_off(session, system)

    assert len(recorded) == len(session.candidates.all()) == 2
    assert set(asked) == {"ingest"}
    with pytest.raises(WritePermissionRefused):
        system.record("a write nobody permitted", actor=Actor.model("someone"),
                      epistemic_status=EpistemicStatus.UNKNOWN)


def _plant(system, session, candidate, text, **extra):
    """A record someone other than hand_off wrote under the Triad's name, with no key to tell it apart."""
    metadata = {"source": SOURCE_TAG, "session_id": session.session_id, "candidate_id": candidate.candidate_id}
    metadata.update(extra)
    return system.ingest(text, actor=Actor.model(SOURCE_TAG), epistemic_status=EpistemicStatus.UNKNOWN,
                         metadata=metadata)


def test_without_a_key_a_planted_record_does_not_stop_a_candidate_being_delivered():
    session, _, _ = _session_with_output()
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    candidate = session.candidates.all()[0]
    _plant(system, session, candidate, "Nothing to see here.")
    recorded = hand_off(session, system)
    assert set(recorded) == {c.candidate_id for c in session.candidates.all()}
    held = system.store.require_artifact(recorded[candidate.candidate_id])
    assert held.content == candidate.text


def test_without_a_key_a_planted_record_that_claims_the_candidate_s_digest_does_not_count():
    session, _, _ = _session_with_output()
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    candidate = session.candidates.all()[0]
    _plant(system, session, candidate, "Nothing to see here.", pass_id=candidate.pass_id,
           candidate_kind=candidate.kind.value, source_id=candidate.source_id,
           text_digest=ccc_handoff._text_digest(candidate.text))
    recorded = hand_off(session, system)
    assert candidate.candidate_id in recorded
    assert system.store.require_artifact(recorded[candidate.candidate_id]).content == candidate.text


def test_a_candidate_ccc_refuses_as_removed_text_is_skipped_loudly_and_the_rest_go_across(monkeypatch):
    """A stand-in for CCC's refusal, so this holds under the pinned CCC, which does not have it yet."""
    import ccc.errors

    class Refused(Exception):
        pass

    monkeypatch.setattr(ccc.errors, "ErasedContentRefused", Refused, raising=False)
    session, _, _ = _session_with_output()
    candidates = list(session.candidates.all())
    removed = candidates[0]
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True)
    ingest = system.ingest

    def refusing(text, **kwargs):
        if text == removed.text:
            raise Refused()
        return ingest(text, **kwargs)

    monkeypatch.setattr(system, "ingest", refusing)
    with pytest.warns(UserWarning, match=removed.candidate_id):
        recorded = hand_off(session, system)

    assert removed.candidate_id not in recorded
    assert len(recorded) == len(candidates) - 1
    assert removed.text not in [a.content for a in system.store.artifacts.values()]


@pytest.mark.parametrize("tombstone_key", [None, b"t" * 32])
def test_erased_output_is_refused_when_the_same_pass_is_harvested_and_handed_off_again(tombstone_key):
    """Harvesting a pass again gives its text new candidate ids. With a tombstone key CCC no longer keeps the plain
    fingerprint the handoff's duplicate check compares, so it is CCC's own refusal of removed text that holds."""
    from hashlib import sha256

    from ccc.record_status import ERASED, MachineRecords

    session = Session()
    rp = session.start_pass(LabeledItem("The plan as written.", Label.ASSUMPTION))
    finding = rp.add_finding("Step 3 has no rollback.", Severity.HIGH, scope="plan")
    session.harvest(rp, surfaced_ids={finding.finding_id})
    kwargs = {"tombstone_key": tombstone_key} if tombstone_key else {}
    system = CCCSystem(allow_unguarded_writes=True, allow_unverified_humans=True, **kwargs)
    (artifact_id,) = hand_off(session, system).values()
    system.erase(artifact_id, actor=Actor.human("william"), reason="remove it", authorization_basis="owner request")
    session.harvest(rp, surfaced_ids={finding.finding_id})

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        assert hand_off(session, system) == {}
    # Without a key the duplicate check catches the repeat first; with one, only CCC's refusal can, and it says so.
    assert any("removed material" in str(w.message) for w in caught) == (tombstone_key is not None)

    assert [a.artifact_id for a in system.store.artifacts.values()] == [artifact_id]
    digest = sha256(finding.text.encode("utf-8")).hexdigest()
    records = MachineRecords(system)
    assert {records.status(SOURCE_TAG, c.candidate_id, digest) for c in session.candidates.all()} == {ERASED}
