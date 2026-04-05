import json


def parse_json_response(content: str) -> dict:
    text = content.strip()
    if text.startswith("```json"):
        text = text[7:]
        text = text[: text.rfind("```")].strip()
    elif text.startswith("```"):
        text = text[3:]
        text = text[: text.rfind("```")].strip()
    return json.loads(text)
