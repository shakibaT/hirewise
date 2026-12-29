* No follow-up on a non-answer
* Questions are too long and compound
* Its not like an agent. State machine is not enough for this step.
* Follow-up logic never fired: every answer was "no", yet needed_followup is false.
* Inconsistent scores: questions got 0.0, skills got 1.0, and one got 0.5.
* Untested skills are scored: they should say "not assessed".
* Strengths come from the resume, not from the interview.
* Wrong date: it says 2026-01-15. Set it in code, not through the LLM.