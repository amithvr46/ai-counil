# The reviewer judges truthfulness without the evidence

Manual acceptance review, 2026-08-22. No model calls. Findings read from the
saved artifact trace; the draft and career sources read locally.

Career content is not reproduced here. Findings are described by what they
claimed, not by quoting the resume.

---

## The defect, in one line

`ResumeWorkflow.review()` builds its prompt from `confirmed.terms` — a flat list
of technology and domain names — and never receives `self._sources_blob`.

```
select()   line 522   SOURCE MATERIAL: {self._sources_blob}      <- has evidence
draft()    line 547   SOURCE MATERIAL: {self._sources_blob}      <- has evidence
check()               directly_supported(text, sources)          <- has evidence
review()              CONFIRMED CAREER CONTEXT: {terms}          <- NO evidence
correct()             draft + findings only                      <- NO evidence
```

The writer is given the master resume. The reviewer is given a word list and
asked whether the writing is defensible. It cannot verify that the candidate
worked anywhere, held any title, or holds any degree — and it says so, in
finding after finding, correctly describing its own inputs.

The mechanical checker already solves this exact problem: `directly_supported()`
clears a Tier 2B or Tier 3 finding when a career source asserts substantially the
same statement. The model reviewer has no equivalent and no way to acquire one.

`correct()` is the second-order half. It receives the findings but not the
sources, so it cannot check a claim that something is unsupported. It has to take
the reviewer's word, and it does.

## Classification of all 15 findings

Checked line by line against the master resume.

| # | Sev | Subject | Verdict |
|---|---|---|---|
| 1 | blocking | Employers, titles, dates, locations, degrees | **OVER-FIRED** — all verbatim in the master resume |
| 2 | blocking | Summary: years of experience, industries, regulated environments | **OVER-FIRED** — all verbatim in the master summary |
| 3 | major | JD is platform-primary; resume's detailed evidence is a different platform | **VALID** |
| 4 | minor | A must-have technology is confirmed but missing from Skills | **VALID** |
| 5 | blocking | Skills "keyword stuffing" — capability terms unconfirmed | **OVER-FIRED** — every term verbatim in the master skills section |
| 6 | blocking | Current role, all 9 bullets, "employer-specific ownership claims" | **OVER-FIRED** — near-verbatim from the master resume, 1:1 |
| 7 | major | JD mirroring and an unsupported importance adjective | **VALID** — and the correction pass fixed it |
| 8 | blocking | Previous role, all 8 bullets, "invents a transformation programme" | **OVER-FIRED** — the programme is verbatim in the master resume |
| 9 | major | A cross-cloud access relationship on the newly stated platform | **VALID** — see below |
| 10 | blocking | Third role, all 6 bullets | **OVER-FIRED** — verbatim |
| 11 | blocking | Fourth role, all 6 bullets | **OVER-FIRED** — verbatim |
| 12 | blocking | The independent technical project "is not established" | **OVER-FIRED** — in the master resume, and its repository is this one |
| 13 | major | Summary too dense, skills too generic for a 5-second scan | **VALID** |
| 14 | major | Seniority uneven; older bullets list exposure not work | **VALID** |
| 15 | blocking | Six "unsupported outcomes" | **OVER-FIRED** — all six verbatim in the master resume |

**9 of 9 blocking findings are over-fired. All six valid findings are major or
minor.** The severity signal is inverted: every false alarm outranks every real
concern.

## Was `would_submit: false` correct?

**No — not for any reason the reviewer gave.** The draft is overwhelmingly
faithful to the master resume. Eight of the nine blocking findings condemn text
the user wrote about himself.

The verdict happens to land on the right side of the line because of finding 9,
which is a real A5 violation — an invented relationship between two confirmed
technologies — and which survived into the downloadable artifact. But finding 9
was rated **major**, competed with 13 others, and was not fixed. The one true
defect was outranked by nine false ones.

## What the false findings cost

This is the part that matters. The correction pass behaved correctly given its
inputs, and therefore deleted true, verified, JD-relevant material:

- the entire independent-project section — removed outright
- years of experience, industry context and regulated-environment experience,
  from the summary
- every capability term from the skills section — a direct ATS keyword loss
- scope, delivery and compliance language across all four roles
- six outcome statements, each of which the master resume asserts

**The downloadable artifact is materially weaker than the user's own master
resume, and every deletion removed something true.** That is the under-claiming
failure class this contract has been fighting since Amendment A — arriving
through a channel nobody was watching, at a scale no single bullet-level defect
ever reached.

Amendment B4 says better writing is never permission to fabricate. The mirror
case was never written down: **a truthfulness finding is not self-justifying,
and a reviewer that cannot see the evidence is not entitled to a blocking
verdict.**

## Is the GCP advisory safe to leave in the backlog?

**Yes — and it should stay parked until this is fixed, not because the platform
failed to appear under both roles.**

Finding 9 establishes that the platform's *existing* expression in the previous
role already crosses the line: it asserts a cross-cloud access relationship that
no source establishes and that an interviewer would immediately probe. Pushing
the platform into the current role before fixing the evidence asymmetry would
risk propagating that same invention into the most-read section of the document.

Correct sequencing: fix the asymmetry, re-observe, then decide whether the
advisory still fires at all. Do not patch it on its own.

## Fixed — approved and implemented 2026-08-22

`_evidence_block()` is now the shared header for every stage that judges truth.
`review()` and `correct()` both receive it. Ordering is deliberate: sources
first, vocabulary second, with the vocabulary labelled an index rather than a
boundary — a reader given the list first treats it as the latter, which is the
whole failure in one sentence.

Prompts advanced to `resume_review.v3` and `resume_correct.v3`, so the step rows
attribute before and after to exact versions. The reviewer is told that
"unsupported" means unsupported *by the source material*, and that a blocking
finding it cannot substantiate costs the candidate verified experience. The
corrector is given the four-way distinction it previously could not make:
genuinely unsupported, supported-but-flagged-in-error, style, and invented
relationship — and explicit permission to decline a finding the sources
contradict.

No new stage, no new provider, no new call, one revision maximum unchanged.

### What is and is not deterministic

Deterministic, and asserted by test: the evidence reaches both stages, and the
vocabulary is labelled. `tests/test_review_evidence.py::test_0` is the negative
control — it proves none of the denied facts could ever have appeared in the old
input, without which the rest of the file would be vacuous.

**Not deterministic: the reviewer's conclusions.** It is still a model, and no
test here can prove it will now clear a verified bullet. What has been removed is
the *cause* — it was previously structurally incapable of doing anything else.

A deterministic backstop exists if a future real run still over-fires: reuse
`directly_supported()` to downgrade a blocking truthfulness finding whose
section's bullets the sources already establish. Not built — it needs
finding-location-to-section matching that is fuzzy on real reviewer output, and
the cause should be observed as fixed before a second mechanism is added on top
of it. Proposal only.
