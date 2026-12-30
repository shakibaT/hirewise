# Runs the full interview: PLAN → [INTERVIEWER → EVALUATOR] per topic → REPORT

from core.models import InterviewSession, InterviewStage
from core.agents.plan_agent import create_plan
from core.agents.interviewer_agent import run_topic
from core.agents.evaluator_agent import evaluate_topic
from core.agents.report_generator_agent import generate_report

def run_interview(session: InterviewSession, ask, client=None) -> dict:
    """ask(message) shows a message to the candidate and returns their reply."""
    session.stage = InterviewStage.INTERVIEWING
    session.topics = create_plan(session.jd, session.resume, client)

    for topic in session.topics:
        transcript = run_topic(topic, session.jd, session.resume, ask, client)
        session.transcripts.append(transcript)
        session.evaluations.append(evaluate_topic(transcript, client))

    session.stage = InterviewStage.GENERATING_REPORT
    session.report = generate_report(session.jd, session.resume, session.evaluations, session.candidate_name, client)
    session.stage = InterviewStage.COMPLETED

    return session.report
