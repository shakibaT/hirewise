# Scores one topic from its interview transcript.

# Inputs:
# - TopicTranscript (the topic plus every turn and answer)

# Outputs:
# - TopicEvaluation

from core.llm import chat, parse_json
from core.models import TopicTranscript, TopicEvaluation

SYSTEM_PROMPT = """You are an expert technical interviewer scoring one topic of an interview.
Judge only what the candidate said during the interview. Ignore the resume.
Use this rubric for score (0-10):
- 0-2: the candidate could not answer or said they do not know
- 3-5: partial or vague answers with no concrete example
- 6-8: correct answers with at least one concrete example
- 9-10: deep, accurate answers with concrete examples and trade-offs
If the candidate gave no substantive answer on the topic, set status to "not_assessed" and score to null.
Always respond with valid JSON only. No explanation, no markdown, no extra text.
Return ONLY this format: {"status": "assessed" or "not_assessed", "score": number or null, "strengths": ["..."], "gaps": ["..."], "notes": "one short paragraph"}"""

def _serialize_transcript(transcript: TopicTranscript) -> str:
    lines = []
    for turn in transcript.turns:
        if turn.tool == "close_topic":
            continue
        lines.append(f"Interviewer ({turn.tool}): {turn.message}")
        lines.append(f"Candidate: {turn.answer}")
    return "\n".join(lines) or "(no answers recorded)"

def evaluate_topic(transcript: TopicTranscript, client=None) -> TopicEvaluation:
    message = chat(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Topic: {transcript.topic.name}\nAssess: {transcript.topic.what_to_assess}\n\n"
                                        f"Interview:\n{_serialize_transcript(transcript)}"},
        ],
        client,
    )
    parsed = parse_json(message.content)

    return TopicEvaluation(
        topic_name=transcript.topic.name,
        status=parsed["status"],
        score=parsed["score"],
        strengths=parsed.get("strengths", []),
        gaps=parsed.get("gaps", []),
        notes=parsed.get("notes", ""),
    )
