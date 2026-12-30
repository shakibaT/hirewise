# Splits the job into 3-5 topics to interview about.

from core.llm import chat, parse_json
from core.models import Topic

MIN_TOPICS = 3
MAX_TOPICS = 5

SYSTEM_PROMPT = """You are an expert technical interviewer planning an interview.
Split the job description into distinct topics that test the skills the role needs.
Prefer topics where the resume gives evidence to probe. Keep topics non-overlapping.
Always respond with valid JSON only. No explanation, no markdown, no extra text.
Return ONLY this format: {"topics": [{"name": "short topic name", "focus": "what the topic covers", "what_to_assess": "evidence the interviewer should look for"}]}"""

def create_plan(jd: str, resume: str, client=None) -> list[Topic]:
    message = chat(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Job description:\n{jd}\n\nCandidate resume:\n{resume}\n\nReturn {MIN_TOPICS} to {MAX_TOPICS} topics."},
        ],
        client,
    )
    topics = [
        Topic(name=t["name"], focus=t["focus"], what_to_assess=t["what_to_assess"])
        for t in parse_json(message.content)["topics"]
    ]

    if not MIN_TOPICS <= len(topics) <= MAX_TOPICS:
        raise ValueError(f"Expected {MIN_TOPICS}-{MAX_TOPICS} topics, got {len(topics)}")

    return topics
