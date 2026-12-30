# Writes the final report from the per-topic evaluations.

# Inputs:
# - job description and candidate resume (str)
# - topic evaluations (list[TopicEvaluation])

# Outputs:
# - report (dict)

import json
from dataclasses import asdict
from datetime import datetime
from core.llm import chat, parse_json
from core.models import TopicEvaluation

SYSTEM_PROMPT = """You are an expert technical interviewer writing a hiring report.
Base the report only on the topic evaluations provided. Do not invent evidence.
Topics with status "not_assessed" must not be scored. List them under "not_assessed_topics".
Always respond with valid JSON only. No explanation, no markdown, no extra text.
Return ONLY this format:
{"role": "string", "recommendation": "Strong Yes or Yes or Maybe or No", "overall_justification": "string",
 "strengths": ["string"], "weaknesses": ["string"], "not_assessed_topics": ["string"]}"""

def generate_report(jd: str, resume: str, evaluations: list[TopicEvaluation], candidate_name: str, client=None) -> dict:
    message = chat(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Job description:\n{jd}\n\nCandidate resume:\n{resume}\n\n"
                                        f"Topic evaluations:\n{json.dumps([asdict(e) for e in evaluations], indent=2)}"},
        ],
        client,
    )
    report = parse_json(message.content)

    # Computed in code, not by the LLM, so the numbers stay consistent
    scored = [e.score for e in evaluations if e.status == "assessed" and e.score is not None]
    report["candidate_name"] = candidate_name
    report["date"] = datetime.now().strftime("%Y-%m-%d")
    report["overall_score"] = round(sum(scored) / len(scored), 1) if scored else None
    report["topic_evaluations"] = [asdict(e) for e in evaluations]

    return report
