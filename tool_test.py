
import requests
import json

from datetime import datetime

from core.config import (
    OLLAMA_URL,
    OLLAMA_MODEL,
    OLLAMA_TIMEOUT
)


# Local tool

def get_current_datetime():

    now = datetime.now().astimezone()

    return {
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "timezone": str(now.tzinfo)
    }


# Tool definition for Ollama

tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_datetime",
            "description": (
                "Get the current local date "
                "and time from the user's computer."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    }
]


# Conversation

messages = [
    {
        "role": "system",
        "content": (
            "Eres Escoti, un asistente local. "
            "Utiliza las herramientas disponibles "
            "cuando necesites informacion real "
            "del ordenador. No inventes resultados."
        )
    },
    {
        "role": "user",
        "content": "Que fecha es hoy y que hora es?"
    }
]


# First request

payload = {
    "model": OLLAMA_MODEL,
    "messages": messages,
    "tools": tools,
    "stream": False,
    "think": False
}

print("\nEnviando petición a Ollama...")

response = requests.post(
    OLLAMA_URL,
    json=payload,
    timeout=OLLAMA_TIMEOUT
)

response.raise_for_status()

message = response.json()["message"]

messages.append(message)

tool_calls = message.get("tool_calls") or []


# Check tool requests

if not tool_calls:

    print("\nEl modelo no ha solicitado herramientas.")
    print(message.get("content", ""))

    raise SystemExit


# Execute authorized tools

for tool_call in tool_calls:

    function = tool_call["function"]

    name = function["name"]

    arguments = function.get("arguments", {})

    print(f"\n[TOOL REQUEST] {name}")
    print(f"Arguments: {arguments}")

    if name == "get_current_datetime" and arguments == {}:

        result = get_current_datetime()

    else:

        result = {
            "error": "Unauthorized tool or invalid arguments"
        }

    print(f"[TOOL RESULT] {result}")

    messages.append({
        "role": "tool",
        "tool_name": name,
        "content": json.dumps(
            result,
            ensure_ascii=False
        )
    })


# Second request with tool results

print("\nGenerando respuesta final...")

payload = {
    "model": OLLAMA_MODEL,
    "messages": messages,
    "stream": False,
    "think": False
}

response = requests.post(
    OLLAMA_URL,
    json=payload,
    timeout=OLLAMA_TIMEOUT
)

response.raise_for_status()

answer = response.json()["message"]["content"]

print(f"\nEscoti: {answer}")
