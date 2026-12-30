from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime
import uuid

class InterviewStage(Enum):
    NOT_STARTED = 'not_started'
    INTERVIEWING = 'interviewing'
    GENERATING_REPORT = 'generating_report'
    COMPLETED = 'completed'


@dataclass
class Topic:
    name: str
    focus: str # what the topic covers
    what_to_assess: str # what evidence the interviewer should look for


@dataclass
class InterviewTurn:
    tool: str # which interviewer tool produced this message
    message: str # what was shown to the candidate
    answer: str | None = None # candidate's reply, None for close_topic


@dataclass
class TopicTranscript:
    topic: Topic
    turns: list[InterviewTurn] = field(default_factory=list)


@dataclass
class TopicEvaluation:
    topic_name: str
    status: str # "assessed" or "not_assessed"
    score: float | None # 0-10, None when not_assessed
    strengths: list[str] = field(default_factory=list) # taken from the interview only
    gaps: list[str] = field(default_factory=list)
    notes: str = ""


@dataclass
class InterviewSession:
    jd: str
    resume: str
    candidate_name: str # who is being interviewed
    stage: InterviewStage = InterviewStage.NOT_STARTED # enum
    topics: list[Topic] = field(default_factory=list)
    transcripts: list[TopicTranscript] = field(default_factory=list)
    evaluations: list[TopicEvaluation] = field(default_factory=list)
    report: dict | None = None
    session_id: str = field(default_factory=lambda: str(uuid.uuid4())) # unique id per interview, needed when you add DB
    created_at: str = field(default_factory=lambda: datetime.now().isoformat()) # timestamp, useful for reports
