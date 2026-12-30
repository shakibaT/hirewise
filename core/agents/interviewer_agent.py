# Interviews the candidate on one topic. The LLM drives the topic by calling tools.

# Inputs:
# - topic (Topic)
# - job description and candidate resume (str)
# - ask: callable that shows a message to the candidate and returns their reply

# Outputs:
# - TopicTranscript with every tool call and the candidate's answers

import json
from core.llm import chat
from core.models import Topic, TopicTranscript, InterviewTurn
from core.tools import TOOLS, TOOL_PARAMS

MAX_TURNS = 4 # candidate-facing messages per topic, close_topic is forced after this

SYSTEM_PROMPT = """You are an expert technical interviewer covering one topic of a job interview.
Every reply must call exactly one of the provided tools:
- ask_question: the opening question. Use it first.
- ask_followup: ask about a point missing from a partial answer.
- simplify: ask an easier question when the candidate is stuck.
- give_hint: give a hint when the candidate asks for one.
- close_topic: finish the topic once enough has been learned.
Ask one thing at a time. Keep questions short and open-ended.
Do not ask about skills the resume does not mention unless the job needs them."""

def run_topic(topic: Topic, jd: str, resume: str, ask, client=None) -> TopicTranscript:
    transcript = TopicTranscript(topic=topic)
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Job description:\n{jd}\n\nCandidate resume:\n{resume}\n\n"
                                    f"Topic: {topic.name}\nFocus: {topic.focus}\nAssess: {topic.what_to_assess}"},
    ]
    asked = 0

    while True:
        if asked >= MAX_TURNS:
            transcript.turns.append(InterviewTurn(tool="close_topic", message="Turn limit reached"))
            break

        message = chat(messages, client, tools=TOOLS, tool_choice="required")
        call = message.tool_calls[0]
        name = call.function.name

        if name not in TOOL_PARAMS:
            raise ValueError(f"Interviewer called unknown tool: {name}")
        text = json.loads(call.function.arguments)[TOOL_PARAMS[name]]

        # Keep the tool call in history so the next request is valid for the API
        messages.append({
            "role": "assistant",
            "content": message.content or "",
            "tool_calls": [{"id": call.id, "type": "function",
                            "function": {"name": name, "arguments": call.function.arguments}}],
        })
        messages.append({"role": "tool", "tool_call_id": call.id, "content": "delivered"})

        if name == "close_topic":
            transcript.turns.append(InterviewTurn(tool=name, message=text))
            break

        answer = ask(text)
        asked += 1
        transcript.turns.append(InterviewTurn(tool=name, message=text, answer=answer))
        messages.append({"role": "user", "content": answer})

    return transcript
