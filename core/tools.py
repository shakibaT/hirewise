def tool(name: str, description: str, param: str) -> dict:
    """Build an OpenAI-style function schema with one required string argument."""
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": {param: {"type": "string", "description": description}},
                "required": [param],
            },
        },
    }


TOOLS = [
    tool("ask_question", "Ask the opening question for the topic.", "question"),
    tool("ask_followup", "Ask about a point missing from a partial answer.", "question"),
    tool("simplify", "Ask an easier question when the candidate is stuck.", "question"),
    tool("give_hint", "Give a hint when the candidate asks for one.", "hint"),
    tool("close_topic", "Finish the topic when enough has been learned.", "reason"),
]

# Argument name for each tool, e.g. "ask_followup" -> "question"
TOOL_PARAMS = {t["function"]["name"]: t["function"]["parameters"]["required"][0] for t in TOOLS}
