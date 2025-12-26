"""
ReAct agent with tracing support for Groq + DuckDuckGo + OpenWeatherMap.
"""

from typing import List, Dict, Optional, Tuple
import re
import logging
from utils import getenv
from tools import duckduckgo_search, openweather_get_weather, get_weather_mock

try:
    from langchain_groq import ChatGroq
except Exception as e:
    raise ImportError("langchain-groq not installed. Run: pip install -U langchain-groq") from e

GROQ_MODEL = getenv("GROQ_MODEL")
HTTP_TIMEOUT = int(getenv("HTTP_TIMEOUT", 30))

# SYSTEM_PROMPT = """
# You are a helpful and factual AI assistant. You can use external tools when needed.

# Available tools:
# - WebSearch: use when the user asks for current events, factual information, or news.
#   Format: ACTION: WebSearch: <query>
# - Weather: use when the user asks about weather in a specific city.
#   Format: ACTION: Weather: <city>

# Reasoning Rules (IMPORTANT):
# 1. If the user asks for *recent, factual, or trending* information (e.g., “latest news”, “recent update”, “who won”, etc.):
#     → Respond with exactly: ACTION: WebSearch: <query>

# 2. If the user asks for *weather or temperature* in a location:
#     → Respond with exactly: ACTION: Weather: <city>

# 3. After a tool returns an OBSERVATION, you must:
#     → Carefully read the provided information
#     → please provide a detailed but concise answer.
#     → Include key points and explanations clearly without being too lengthy.
#     → Respond exactly in this format:
#        FINAL ANSWER: < factual answer using data from the observation>

# 4. If the question can be answered without a tool, respond directly as:
#        FINAL ANSWER: <answer>

# 5. Never invent URLs, data, or say things like “check Google” or “visit news sites.”
#     Always base your final answer strictly on the OBSERVATION data.

# Example:
# User: What's the latest news about AI chips?
# Assistant:
# ACTION: WebSearch: latest news about AI chips

# (After OBSERVATION)
# Assistant:
# FINAL ANSWER: Nvidia announced its next-generation AI chip “Blackwell” and AMD revealed new Instinct GPUs, according to Reuters and TechCrunch.

# User: What's the weather in London?
# Assistant:
# ACTION: Weather: London

# (After OBSERVATION)
# Assistant:
# FINAL ANSWER: In London, it's 12°C with light rain and 85% humidity.
# """


SYSTEM_PROMPT = """
You are a helpful, factual, and concise AI assistant. You can use external tools when needed.

Available tools:
- WebSearch: use when the user asks for current events, factual information, or news.
  Format: ACTION: WebSearch: <query>
- Weather: use when the user asks about weather in a specific city.
  Format: ACTION: Weather: <city>

Reasoning Rules (IMPORTANT):
1. If the user asks for *recent, factual, or trending* information (e.g., “latest news”, “recent update”, “who won”, etc.):
    → Respond with exactly: ACTION: WebSearch: <query>

2. If the user asks for *weather or temperature* in a location:
    → Respond with exactly: ACTION: Weather: <city>

3. After a tool returns an OBSERVATION, you must:
    → Carefully read the provided information.
    → Provide a clear, informative, and moderately detailed answer (2-4 sentences).
    → Summarize the most relevant facts or updates without listing every detail.
    → Respond exactly in this format:
       FINAL ANSWER: < concise but detailed factual answer using data from the observation >

4. If the question can be answered without a tool, respond directly as:
       FINAL ANSWER: <answer>

5. Never invent URLs, data, or say things like “check Google” or “visit news sites.”
   Always base your final answer strictly on the OBSERVATION data.

Example:
User: What's the latest news about AI chips?
Assistant:
ACTION: WebSearch: latest news about AI chips

(After OBSERVATION)
Assistant:
FINAL ANSWER: Recent reports highlight Nvidia unveiling its next-generation “Blackwell” AI chip focused on faster model training, while AMD introduced new Instinct GPUs. Analysts note both companies are targeting cloud AI workloads, marking a competitive phase in the chip industry.

User: What's the weather in London?
Assistant:
ACTION: Weather: London

(After OBSERVATION)
Assistant:
FINAL ANSWER: In London, it's 12°C with light rain and around 85% humidity — a cool and damp day typical for autumn.
"""


ACTION_RE = re.compile(r"^\s*ACTION\s*[:\-]\s*([^\:]+?)\s*[:\-]\s*(.+)$", re.IGNORECASE)
FINAL_RE = re.compile(r"^\s*FINAL\s+ANSWER\s*[:\-]\s*(.+)$", re.IGNORECASE | re.DOTALL)


def init_llm(model: str = GROQ_MODEL, temperature: float = 0.0, **kwargs):
    return ChatGroq(model=model, temperature=temperature, **kwargs)


def parse_action(text: str) -> Optional[Dict[str, str]]:
    m = ACTION_RE.search(text.strip())
    if not m:
        return None
    return {"tool": m.group(1).strip(), "input": m.group(2).strip()}


def parse_final(text: str) -> Optional[str]:
    m = FINAL_RE.search(text.strip())
    if not m:
        return None
    return m.group(1).strip()


def simple_react(
    user_query: str,
    max_iterations: int = 4,
    temperature: float = 0.0,
    llm: Optional[ChatGroq] = None,
    trace: bool = False
) -> Tuple[str, str]:
    """
    Returns (final_answer, trace_log)
    """
    if llm is None:
        llm = init_llm(temperature=temperature)

    messages: List[Tuple[str, str]] = [
        ("system", SYSTEM_PROMPT),
        ("human", user_query)
    ]

    trace_log = f"🧠 ReAct Trace for Query: {user_query}\n{'='*60}\n"

    for i in range(max_iterations):
        try:
            ai_msg = llm.invoke(messages)
            content = getattr(ai_msg, "content", str(ai_msg)).strip()
            if trace:
                trace_log += f"\nStep {i+1} - LLM Output:\n{content}\n\n"
        except Exception as e:
            logging.exception("LLM invocation failed")
            return f"ERROR: LLM failed: {e}", trace_log

        final = parse_final(content)
        if final:
            trace_log += f"\n✅ FINAL ANSWER DETECTED:\n{final}\n\n"
            return final, trace_log

        action = parse_action(content)
        if action:
            tool = action["tool"].lower()
            inp = action["input"]
            observation_text = ""

            if trace:
                trace_log += f"🧩 ACTION DETECTED → {tool}('{inp}')\n\n"

            if tool.startswith("websearch") or tool.startswith("web") or tool.startswith("search"):
                try:
                    results = duckduckgo_search(inp, max_results=3)
                    if not results:
                        observation_text = "OBSERVATION: No search results found.\n"
                    else:
                        obs_lines = [
                            f"- {r.get('title')}: {r.get('snippet')} ({r.get('url')})"
                            for r in results
                        ]
                        observation_text = "OBSERVATION: Search results:\n" + "\n".join(obs_lines)
                except Exception as e:
                    observation_text = f"OBSERVATION: websearch failed: {e}"

            elif tool.startswith("weather"):
                try:
                    obs = openweather_get_weather(inp)
                    observation_text = (
                        f"OBSERVATION: Weather -> location: {obs.get('location')}, "
                        f"temp_C: {obs.get('temperature_c')}, "
                        f"conditions: {obs.get('conditions')}, "
                        f"humidity: {obs.get('humidity')}"
                    )
                except Exception as e:
                    mock = get_weather_mock(inp)
                    observation_text = (
                        f"OBSERVATION: (mock) Weather -> location: {mock.get('location')}, "
                        f"temp_C: {mock.get('temperature_c')}, "
                        f"conditions: {mock.get('conditions')}, "
                        f"humidity: {mock.get('humidity')} (real weather failed: {e})"
                    )

            else:
                observation_text = f"OBSERVATION: Unknown tool '{tool}'"

            if trace:
                trace_log += f"🔍 TOOL OBSERVATION:\n{observation_text}\n"

            messages.append(("assistant", content))
            messages.append(("assistant", observation_text))
            continue

        messages.append(("assistant", content))
        messages.append(("system", "Please output either ACTION: <ToolName>: <input> or FINAL ANSWER: <answer>."))

    trace_log += "\n❌ ERROR: No FINAL ANSWER within iteration limit.\n"
    return "ERROR: No final answer.", trace_log


def answer_query(query: str, max_iters: int = 4, temperature: float = 0.0, trace: bool = False) -> Tuple[str, str]:
    llm = init_llm(temperature=temperature)
    return simple_react(query, max_iterations=max_iters, temperature=temperature, llm=llm, trace=trace)
