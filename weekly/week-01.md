# Week 01 — Problem Discovery, 5 Real Notices & First Gemini Baseline

## Done
- **Day 1:** Set up public repo, `.gitignore`, `README.md`, `SYNKUP.md`, and smoke test (`2b1f024`).
- **Day 2:** Collected 5 real placement notices (SecPod, EPAM, Recruit CRM, AIHIFusion, Unlox), kept raw originals privately in `data/private/` (ignored by Git), created 5 anonymized copies in `01-inputs/`, wrote `docs/findings.md` with `Observed`, `Assumed`, `Questions`, and a 3-input 6-row field table (`22c996d`, `cfc3cfb`, `de16972`).
- **Day 3:** Built and ran `scripts/extract_v0.py` (`gemini-2.5-flash`) on 3 real anonymized inputs, committed raw JSON outputs (`outputs/extract_v0_raw.json`) and token/cost log (`outputs/extract_v0_usage.csv`, total est. ₹0.129461 on paid-tier reference rates; ₹0 actual on free tier), and labelled 5 errors with source-line quotes in `docs/d03_notes.md` (`0808c60`).
- **Day 4:** Created `DIFFERENCES.md` comparing all 5 inputs side by side (5 rows, 6 columns), with `Patterns`, 14 `Exceptions` citing exact `file:line`, and `Needs an owner decision` (`9e67ca0`).
- **Day 5:** Added 3 prioritized open questions (`QUESTION` / `ASSUMING` + who settles each) to `docs/findings.md`.
- **Owner's reply (provisional, self-decided):** No external Placement Cell coordinator was available today, so acting as project developer / individual contributor (`Vivek Shukla`), I provisionally decided: (1) split compensation into structured parts (`Stipend` \| `FTE/PPO CTC` + conditional/bond notes) rather than one flat text string, and (2) mark absent deadlines/formal eligibility as `not_provided` (separate from `EMPTY`). Updated `DIFFERENCES.md` based on this decision — open to revise once reviewed by a cohort member or Placement Cell coordinator.

## Broke
- On Day 3, `gemini-2.5-flash` wrapped all 3 replies in Markdown fences (```` ```json ... ``` ````) even though the prompt asked for ONLY valid JSON (`format drift`), which would break `json.loads()`.
- On `input_03_recruit_crm.txt`, the model dropped both pre-FTE stipends (`INR 7,500/month`, `INR 20,000/month`) and the conditional `"may be offered"` wording (`omission`).
- On `input_02_epam.txt`, the model treated skills bullets under `WHAT WE'RE LOOKING FOR` as formal `eligibility` instead of leaving it `null` (`overconfidence`).
- One uploaded PDF (`Z1_Tech-Associate-Ad_Operations_Campus.pdf`) arrived at 0 bytes, so I replaced it with the real Unlox Academy internship PDF instead of fabricating data.

## Blocked
- No hard blocker; decisions in `docs/findings.md` are provisional until a Placement Cell coordinator or cohort peer reviews them.

## Help I gave
- *(TODO — add a link to a cohort peer or post you helped, or write `None yet this week`.)*

## Growth
- Cohort posts made: *(TODO — update count after posting Day 3 find + Week 01 update)*
- People brought to synKup: *(TODO)*
- Bugs filed: *(TODO — or `None`)*

## Next
Write `docs/spec.md` (scope, boundaries, and 2 hand-checked golden examples in `evals/golden/`).

## Campus post
- *(TODO — paste the link to this week's synKup campus post here.)*
