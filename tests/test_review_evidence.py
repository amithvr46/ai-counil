"""The reviewer and the corrector judge truth against the same evidence.

THE DEFECT THIS FIXES, from the real acceptance run of 2026-08-22.

`select()` and `draft()` were given the career sources. The mechanical checker
was given them and used `directly_supported()` to clear exactly this class of
finding. `review()` was given `confirmed.terms` — a flat list of technology and
domain names — and nothing else, so it could not verify an employer, a title, a
date or a degree, and said so. Nine of nine blocking findings were of that
shape. `correct()` had no sources either, so it could not challenge one, and it
obeyed them: the independent-project section was deleted outright, and true
scope, capability and outcome material was stripped from every role.

WHAT THESE TESTS CAN AND CANNOT ASSERT.

They assert the CAUSE is gone, deterministically: the evidence reaches both
stages, and the vocabulary list is labelled as an index rather than a boundary.
They cannot assert the reviewer's conclusions — that needs a paid call. So each
test below reproduces one real false finding by checking that the fact it
denied is now in front of the reviewer, which is the part that was actually
broken.
"""

from council.documents.discovery import DiscoveryResult
from council.documents.profile import NO_DENIALS, CareerProfile, assemble_confirmed
from council.documents.schemas import (
    ResumeDraft,
    ResumeRole,
    ReviewFinding,
    ReviewReport,
)
from council.documents.workflow import (
    JDAnalysis,
    ResumeWorkflow,
    review_user_message,
)
from council.engine.prompts import default_registry
from tests.fakes import FakeProvider

# A master resume of the shape the real one has: the biographical facts, role
# bullets, capability terms and independent project the reviewer denied.
MASTER = """AMITH B
SENIOR CLOUD / DEVOPS ENGINEER

TECHNICAL SKILLS
Infrastructure as Code: Terraform, reusable modules, ARM Templates
CI/CD: Azure DevOps, YAML pipelines, release orchestration, artifact promotion
Monitoring: Azure Monitor, Grafana, alerting, incident response

PROFESSIONAL EXPERIENCE
Senior Cloud Operations Engineer | Northwind Bank | Charlotte, NC | Nov 2024 - Present
- Support production services across multiple Azure subscriptions, handling
  release cutovers, alert triage and platform recovery.
- Run and review Terraform plans and investigate drift through Azure Activity Logs.

INDEPENDENT TECHNICAL PROJECT | 2026
AI Council - Multi-Model AI Orchestration Platform
- Built a multi-model orchestration platform with bounded execution, cost
  tracking, cancellation handling and persisted traces.

EDUCATION
Master of Science, Computer and Information Sciences | Example University | 2018
"""

SOURCES = [{"authority": "master_resume", "title": "Master.docx", "text": MASTER}]


def _confirmed():
    return assemble_confirmed(CareerProfile(), SOURCES, denials=NO_DENIALS)


def _draft():
    return ResumeDraft(
        headline="Senior Cloud / DevOps Engineer",
        summary="Cloud engineer across Azure infrastructure and delivery.",
        skills={"IaC": ["Terraform", "reusable modules"]},
        roles=[
            ResumeRole(
                title="Senior Cloud Operations Engineer",
                employer="Northwind Bank",
                dates="Nov 2024 - Present",
                bullets=[
                    "Support production services across multiple Azure "
                    "subscriptions, handling release cutovers and platform recovery.",
                ],
            )
        ],
        education=["Master of Science, Computer and Information Sciences | 2018"],
    )


def _analysis():
    return JDAnalysis("infrastructure", [], DiscoveryResult())


def _workflow(drafter, reviewer):
    return ResumeWorkflow(
        {"drafter": drafter, "reviewer": reviewer},
        default_registry(),
        draft_provider="drafter",
        review_provider="reviewer",
        flagship_models={"drafter": "fake", "reviewer": "fake"},
        cheap_models={"drafter": "fake", "reviewer": "fake"},
    )


def _review_prompt():
    from council.documents.workflow import _sources_blob

    return review_user_message(
        "Cloud role.", _analysis(), _draft(), _confirmed(), _sources_blob(SOURCES)
    )


# ------------------------------- the four false-blocking findings, reproduced


def test_0_the_old_input_could_never_have_carried_these_facts():
    """The negative control, without which every test below is vacuous.

    This is exactly what `review()` used to be given. None of the facts the
    blocking findings denied is a technology, so no version of the vocabulary
    list could ever have contained them. The reviewer was not careless — it was
    answering honestly about the only input it had.
    """
    vocabulary = ", ".join(sorted(_confirmed().terms))
    for fact in [
        "Northwind Bank",
        "Senior Cloud Operations Engineer",
        "Nov 2024 - Present",
        "Master of Science",
        "AI Council",
        "release cutovers",
    ]:
        assert fact not in vocabulary


def test_1_employer_title_dates_and_degree_reach_the_reviewer():
    """Blocking finding 1: "does not establish the listed employers, job titles,
    dates, locations or degrees". None of those is a technology, so none of them
    could ever appear in the vocabulary list the reviewer used to have."""
    prompt = _review_prompt()
    for fact in [
        "Northwind Bank",
        "Senior Cloud Operations Engineer",
        "Nov 2024 - Present",
        "Charlotte, NC",
        "Master of Science",
    ]:
        assert fact in prompt


def test_2_verified_role_bullets_reach_the_reviewer():
    """Blocking finding 6: the current role's bullets called employer-specific
    ownership claims requiring "a defensible project history". They are
    near-verbatim from the master resume."""
    prompt = _review_prompt()
    assert "multiple Azure subscriptions" in prompt
    assert "release cutovers" in prompt
    assert "Azure Activity Logs" in prompt


def test_3_verified_capability_terms_reach_the_reviewer():
    """Blocking finding 5: skills called keyword stuffing. Every term was
    verbatim in the master resume's own skills section, and the correction pass
    deleted all of them — a direct ATS loss."""
    prompt = _review_prompt()
    for term in ["reusable modules", "YAML pipelines", "release orchestration",
                 "artifact promotion", "alerting", "incident response"]:
        assert term in prompt


def test_4_the_independent_project_reaches_the_reviewer():
    """Blocking finding 12: the project "is not established by the confirmed
    context". It is in the master resume, and the correction pass removed the
    whole section."""
    prompt = _review_prompt()
    assert "AI Council" in prompt
    assert "persisted traces" in prompt


# ------------------------------------------------- what must still be caught


def test_5_an_unsupported_relationship_is_not_established_by_the_sources():
    """A5, and the one finding on the real run that was CORRECT: every noun
    confirmed, no source joining them into the asserted history.

    The evidence fix must not launder this. The sources establish Terraform and
    Azure Monitor; they establish no cross-cloud access design, so a bullet
    asserting one is supported by nothing a reader can point at."""
    from council.documents.support import directly_supported

    invented = (
        "Applied comparable IAM and service-account patterns on GCP where "
        "workloads required cross-cloud access."
    )
    established = (
        "Run and review Terraform plans and investigate drift through Azure "
        "Activity Logs."
    )
    # Discriminating, not merely negative: the same function that clears the
    # verified bullet refuses the invented relationship.
    assert directly_supported(established, [MASTER]) is True
    assert directly_supported(invented, [MASTER]) is False


def test_6_a5_is_still_stated_in_both_prompts():
    """Truth outranks coherence, in the two places a model could trade one for
    the other. Carried forward from v2 — the evidence fix must not soften it."""
    review = default_registry().get("resume_review").text.lower()
    correct = default_registry().get("resume_correct").text.lower()
    assert "outranks narrative coherence" in review
    assert "it stays missing" in review
    assert "leave it missing" in correct
    assert correct.count("invent") >= 2


def test_6b_the_mechanical_truth_checks_are_untouched():
    """The evidence fix changes what the MODEL stages see. It must not relax a
    single pure function — those are the checks a model cannot argue with."""
    workflow = _workflow(FakeProvider("drafter"), FakeProvider("reviewer"))
    draft = _draft()
    draft.roles[0].bullets.append("Operated GKE clusters on GCP during releases.")
    analysis = JDAnalysis("infrastructure", [], DiscoveryResult(gaps=["gcp", "gke"]))

    findings = workflow.check(draft, analysis, _confirmed(), [MASTER])

    assert any(f["class"] == "GAP_TECHNOLOGY" for f in findings)


# ------------------------------------------------------------ shape and cost


def test_7_the_one_revision_maximum_is_unchanged():
    import inspect

    source = inspect.getsource(ResumeWorkflow.run)
    assert source.count("await self.correct(") == 1


def test_8_no_new_stage_provider_or_call_was_added():
    """The fix is evidence in an existing prompt, not a new model call."""
    import inspect

    from council.documents.workflow import MAX_WORKFLOW_CALLS

    assert MAX_WORKFLOW_CALLS == 5
    source = inspect.getsource(ResumeWorkflow)
    assert source.count("await self._call(") == 5  # discovery, select, draft, review, correct
    assert "self.review_provider" in source and "self.draft_provider" in source


# ------------------------------------------------- the framing that matters


def test_the_vocabulary_is_labelled_an_index_not_a_boundary():
    """The list itself was never the defect — reading it as the totality of the
    evidence was. Sources come first, and the list says what it is."""
    prompt = _review_prompt()
    assert prompt.index("CAREER SOURCE MATERIAL") < prompt.index(
        "CONFIRMED TECHNOLOGY VOCABULARY"
    )
    assert "NOT the boundary of what is established" in prompt
    assert "absence from this list is not" in prompt


def test_the_corrector_receives_the_same_evidence_block():
    """The second half of the asymmetry. A corrector that cannot check a finding
    has to obey it, which is how verified material got deleted."""
    import asyncio

    captured = {}

    class _Capture(FakeProvider):
        async def generate(self, *args, **kwargs):
            captured["messages"] = args[0] if args else kwargs.get("messages")
            raise RuntimeError("stop here — the prompt is what is under test")

    workflow = _workflow(_Capture("drafter"), FakeProvider("reviewer"))
    workflow._sources_blob = MASTER
    review = ReviewReport(
        findings=[
            ReviewFinding(
                lens="truthfulness",
                severity="blocking",
                location="Northwind Bank",
                problem="The confirmed context does not establish this employer.",
                fix="Remove it.",
            )
        ]
    )

    class _Trace:
        stages: list = []
        cost_usd = 0.0
        model_calls = 0

        def record(self, stage, **detail):
            pass

    try:
        asyncio.run(workflow.correct(_draft(), [], review, _confirmed(), _Trace()))
    except Exception:
        pass  # the call is expected to fail; the prompt it built is the subject

    assert captured, "the correction stage never reached the provider"
    text = "".join(m.get("content", "") for m in captured["messages"])
    assert "CAREER SOURCE MATERIAL" in text
    # The employer the finding calls unestablished is now in front of the
    # corrector, in the sources, where it can be checked and the finding declined.
    assert "Northwind Bank" in text


def test_the_corrector_is_told_a_finding_is_not_self_justifying():
    """Evidence without permission to act on it changes nothing. The corrector
    has to know it may decline a finding the sources contradict."""
    correct = default_registry().get("resume_correct").text
    assert "not self-justifying" in correct.lower()
    assert "flagged in error" in correct.lower()
    assert "Leave the text as it is" in correct


# ------------------------------------------------------ denials travel along


def test_9_a_denial_travels_with_the_sources():
    """A hole the evidence fix itself opened, closed in the same patch.

    While the judging stages were blind, a career source mentioning a denied
    technology could not reach them. Now the source text does — under a header
    saying everything in it may be relied on. Without the denial line that
    header reads as licensing the very thing the user ruled out.

    `_career_context` has always carried this for the writing stages. The
    judging stages never had it because they never had sources.
    """
    from council.documents.profile import Denied
    from council.documents.workflow import _evidence_block, _sources_blob

    mentions_harness = dict(SOURCES[0])
    mentions_harness["text"] = MASTER + "\n- Ran Harness delivery pipelines.\n"
    confirmed = assemble_confirmed(
        CareerProfile(),
        [mentions_harness],
        denials=[Denied(term="harness", kind="never_used", statement="")],
    )

    block = _evidence_block(_sources_blob([mentions_harness]), confirmed)

    # The source text is present, denial and all — it is evidence, not fiction.
    assert "Harness delivery pipelines" in block
    # And so is the one line that stops it reading as permission.
    assert "EXPLICITLY DENIED BY THE USER" in block
    assert "harness (never used)" in block
    assert "harness" not in confirmed.terms


def test_9b_no_denial_means_no_denial_line():
    """The block stays quiet when there is nothing to say. A standing warning
    about denials that do not exist is noise the model has to discount."""
    from council.documents.workflow import _evidence_block, _sources_blob

    block = _evidence_block(_sources_blob(SOURCES), _confirmed())
    assert "EXPLICITLY DENIED" not in block
