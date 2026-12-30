from functools import lru_cache
from openai import OpenAI
from dotenv import load_dotenv
import json
import os

load_dotenv()

MODEL = "nvidia/nemotron-3.5-super-vl:free"

@lru_cache(maxsize=None)
def get_client() -> OpenAI:
    return OpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=os.getenv("OPENROUTER_API_KEY"),
    )

def chat(messages: list[dict], client=None, tools: list[dict] | None = None, tool_choice: str = "auto"):
    if client is None:
        client = get_client()

    kwargs = {}
    if tools:
        kwargs["tools"] = tools
        kwargs["tool_choice"] = tool_choice

    response = client.chat.completions.create(model=MODEL, messages=messages, **kwargs)
    return response.choices[0].message

def parse_json(raw: str) -> dict:
    # Strip markdown fences if the LLM adds them anyway
    raw = raw.strip().replace("```json", "").replace("```", "").strip()
    return json.loads(raw)
