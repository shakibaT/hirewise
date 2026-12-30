import json
import unittest
from types import SimpleNamespace

from core.models import InterviewSession, Topic
from core.tools import TOOLS, tool
from core.agents.interviewer_agent import run_topic, MAX_TURNS
from core.agents.plan_agent import create_plan
from core.orchestrator import run_interview


def tool_reply(name, args, call_id="call_1"):
    call = SimpleNamespace(id=call_id, function=SimpleNamespace(name=name, arguments=json.dumps(args)))
    message = SimpleNamespace(content=None, tool_calls=[call])
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def text_reply(content):
    message = SimpleNamespace(content=content, tool_calls=None)
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


class FakeClient:
    """Returns scripted responses in order and records every request."""

    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._create))

    def _create(self, **kwargs):
        self.requests.append(kwargs)
        return self.responses.pop(0)


TOPIC = Topic(name="Python", focus="Python basics", what_to_assess="real project experience")


class ToolSchemaTests(unittest.TestCase):
    def test_tool_builds_function_schema(self):
        schema = tool("give_hint", "Give a hint.", "hint")
        self.assertEqual(schema["type"], "function")
        self.assertEqual(schema["function"]["name"], "give_hint")
        self.assertEqual(schema["function"]["parameters"]["required"], ["hint"])

    def test_all_interviewer_tools_registered(self):
        names = {t["function"]["name"] for t in TOOLS}
        self.assertEqual(names, {"ask_question", "ask_followup", "simplify", "give_hint", "close_topic"})


class InterviewerTests(unittest.TestCase):
    def test_runs_tool_sequence_until_close_topic(self):
        client = FakeClient([
            tool_reply("ask_question", {"question": "Tell me about a Python project."}),
            tool_reply("ask_followup", {"question": "Which part did you own?"}, "call_2"),
            tool_reply("close_topic", {"reason": "enough evidence"}, "call_3"),
        ])
        answers = iter(["I built a scraper.", "The parser."])
        asked = []

        transcript = run_topic(TOPIC, "jd", "resume", lambda msg: asked.append(msg) or next(answers), client)

        self.assertEqual(asked, ["Tell me about a Python project.", "Which part did you own?"])
        self.assertEqual([t.tool for t in transcript.turns], ["ask_question", "ask_followup", "close_topic"])
        self.assertEqual(transcript.turns[0].answer, "I built a scraper.")
        self.assertIsNone(transcript.turns[-1].answer)

    def test_forces_close_at_turn_cap(self):
        client = FakeClient([tool_reply("ask_followup", {"question": "More?"}, f"call_{i}") for i in range(MAX_TURNS)])

        transcript = run_topic(TOPIC, "jd", "resume", lambda msg: "answer", client)

        self.assertEqual(len(client.requests), MAX_TURNS)
        self.assertEqual(transcript.turns[-1].tool, "close_topic")
        self.assertEqual(transcript.turns[-1].message, "Turn limit reached")

    def test_requires_a_tool_call_every_turn(self):
        client = FakeClient([tool_reply("close_topic", {"reason": "done"})])

        run_topic(TOPIC, "jd", "resume", lambda msg: "", client)

        self.assertEqual(client.requests[0]["tool_choice"], "required")

    def test_rejects_unknown_tool(self):
        client = FakeClient([tool_reply("make_coffee", {"question": "x"})])
        with self.assertRaises(ValueError):
            run_topic(TOPIC, "jd", "resume", lambda msg: "", client)


class PlanTests(unittest.TestCase):
    def test_accepts_three_to_five_topics(self):
        topics = [{"name": f"T{i}", "focus": "f", "what_to_assess": "a"} for i in range(4)]
        client = FakeClient([text_reply(json.dumps({"topics": topics}))])
        self.assertEqual(len(create_plan("jd", "resume", client)), 4)

    def test_rejects_too_few_topics(self):
        topics = [{"name": "T1", "focus": "f", "what_to_assess": "a"}]
        client = FakeClient([text_reply(json.dumps({"topics": topics}))])
        with self.assertRaises(ValueError):
            create_plan("jd", "resume", client)


class OrchestratorTests(unittest.TestCase):
    def test_full_pipeline(self):
        topics = [{"name": f"T{i}", "focus": "f", "what_to_assess": "a"} for i in range(3)]
        responses = [text_reply(json.dumps({"topics": topics}))]
        for _ in topics:
            responses += [
                tool_reply("ask_question", {"question": "Q?"}),
                tool_reply("close_topic", {"reason": "done"}, "call_2"),
                text_reply(json.dumps({"status": "assessed", "score": 7, "strengths": ["s"], "gaps": [], "notes": "ok"})),
            ]
        responses.append(text_reply(json.dumps({"role": "Engineer", "recommendation": "Yes",
                                                "overall_justification": "ok", "strengths": [],
                                                "weaknesses": [], "not_assessed_topics": []})))
        client = FakeClient(responses)
        session = InterviewSession(jd="jd", resume="resume", candidate_name="Jane")

        report = run_interview(session, lambda msg: "my answer", client)

        self.assertEqual(session.stage.value, "completed")
        self.assertEqual(len(session.transcripts), 3)
        self.assertEqual(report["overall_score"], 7.0)
        self.assertEqual(report["candidate_name"], "Jane")
        self.assertEqual(len(report["topic_evaluations"]), 3)


if __name__ == "__main__":
    unittest.main()
