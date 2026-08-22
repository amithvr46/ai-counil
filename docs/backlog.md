# Backlog — recorded 2026-08-22, development paused

Resume V1 is usable. Further engineering here must be justified by real usage, a
demonstrated serious defect, or commercial value — not by the existence of an
open item on this list.

Employer names are replaced with role positions throughout. Nothing in this file
is career content.

---

## 1. The two unresolved checks from the final acceptance run

Read from the saved artifact trace (`council.db`, run of 2026-08-22 19:18,
4 model calls, $0.3214). No paid calls were made to obtain this.

```
SECTION_WRITING_ADVISORY   | previous role
  describe_the_work: 4 of 8 bullets report proximity to a technology
  rather than work done with it

UNEXPRESSED_PLATFORM_EXPERIENCE | current role
  gcp is established professional platform experience and this role
  emphasises it, but this section does not describe it.
```

Trace: `mechanical_check findings=3` → `resume_correction ok=true` →
`post_correction_check findings=2 corrected=true`. The correction pass ran,
resolved one finding, and left these two.

**`7fca5da` was live for this run.** Both findings are in the post-`7fca5da`
format, so the stale-server hypothesis from the previous investigation does not
apply here. (The launcher item in §4 still stands for future runs.)

## 2. Why the current role has no GCP — the gate worked

Not a defect in the recent-section logic. `_unexpressed_platforms` fired
correctly, named the current role, and gave the correct bounded instruction.
The correction pass received it and declined.

That is defensible behaviour, and possibly the right call:

- The correction prompt received **15 review findings (12 blocking, 3 major)**
  alongside 3 mechanical findings, under an explicit "do not lengthen the resume
  overall" constraint. The two advisory findings are the only two the corrector
  is *permitted* to decline, and they are exactly the two it dropped. Rational
  triage, not a bug.
- One of those blocking findings was a truthfulness objection covering the
  current role's bullets in their entirety. The corrector was simultaneously
  being told that section over-claims and being invited to add a platform to it.
  Restraint was the safe reading.

**Open question, not a defect:** whether a bounded single-pass correction should
prioritise findings when it cannot address them all, and whether "advisory"
should mean "drop first". Do not touch this without evidence from real usage
that the resume is materially worse for it.

## 3. The finding that matters more than either of the above

The same trace shows `would_submit: false` with **12 blocking review findings**,
most classed `Interview defensibility / truthfulness` and scoped to *entire
roles*, plus `Truthfulness / keyword stuffing — Skills, all categories`.

The reviewer runs on the opposite provider and has no stake in the draft. Either
it is over-firing, or the draft genuinely over-claims. Both matter and neither is
established — the resume text was deliberately not read during this
investigation.

**This is the highest-value open item.** Before the output is used for real
applications it is worth reading one generated resume against these findings by
hand, which costs nothing. Everything else on this list is polish by comparison.

## 4. Recorded but not done

- **`start.bat` runs uvicorn without `--reload`.** A pulled fix does not take
  effect until the API window is closed and reopened. One line; proposed and not
  approved, so not applied. Until then: restart the API window after every pull.
- **Section-lens threshold.** Every section came back `tells_the_story: true`
  with `missing: ['outcome']`, so `incoherent_sections()` was empty and the B2
  correction block never rendered. The reviewer was following its instructions —
  the bar is "a reader genuinely could not describe the work", and a dull
  section clears it. The deterministic rules added in `7fca5da` exist because of
  this; whether the model-side bar should also move is unmeasured.
- **`describe_the_work` threshold.** Fired at exactly `4 of 8`, its minimum
  (`max(3, len//2)`). One bullet either way changes the outcome. Tune only with
  evidence from more than one run.
- **Projects are unplanned.** `ExperienceSelection` has no `projects` field and
  `resume_select.v1` never mentions them, so whether a Technical Projects section
  appears is uncontrolled draft-stage variance. Closing it means a schema change.
- **`PLATFORM_TECHNOLOGIES` is a closed set of seven.** A user statement about a
  point tool ("I worked professionally on Snowflake") gets no equivalent
  intelligent expression. General across platforms, specific to platforms. Open
  design question, deliberately not decided.
- **`test_cancel_after_completion_is_404` is flaky.** Failed once in a full-suite
  run on 2026-08-22 and passed on three isolated re-runs and a full re-run
  immediately after. Timing-dependent, not a regression — recorded so the next
  person to see it does not go looking for a cause in unrelated work.
