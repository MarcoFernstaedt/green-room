"""Generate briefing text from raw research using LLM."""
import os
from typing import Any

import httpx

MOONSHOT_API_KEY = os.environ.get("MOONSHOT_API_KEY")
MOONSHOT_BASE_URL = os.environ.get("MOONSHOT_BASE_URL", "https://api.moonshot.cn/v1")


SYSTEM_PROMPT = """You are an elite executive briefing analyst. Your job is to synthesize scattered public data into a tight, actionable, spoken-word briefing.

RULES:
- Write in a conversational, audio-friendly style.
- Use short sentences. Pause after key facts.
- Include specific numbers, dates, and names whenever possible.
- Flag risks and opportunities clearly.
- Suggest 1-2 smart questions the user should ask.
- Keep the total briefing under 250 words so it fits in ~90 seconds of audio.
- Do not use bullet points or markdown. Plain paragraphs only.
- Do not hallucinate facts. If data is missing, say "I could not verify" rather than guessing.
"""


async def synthesize_briefing(research: dict[str, Any]) -> dict[str, str]:
    """Call LLM to turn research into briefing text."""
    company = research["company_name"]
    person = research["person_name"]
    role = research.get("role_hint", "executive")
    wiki = research.get("company_wikipedia") or {}
    news = research.get("recent_news", [])
    glassdoor = research.get("glassdoor", {})

    news_block = ""
    for item in news[:3]:
        news_block += f"- {item['title']}: {item['snippet']}\n"

    user_prompt = f"""RESEARCH DATA:

Person: {person}
Company: {company}
Role context: {role}

Company background:
{wiki.get('extract', 'No Wikipedia summary found.')}

Recent news about {company}:
{news_block or 'No recent news found.'}

Glassdoor signal: {glassdoor.get('rating', 'unavailable')}

Now write the spoken briefing."""

    if not MOONSHOT_API_KEY:
        # Fallback: return a template-based briefing without LLM
        return _fallback_briefing(research)

    async with httpx.AsyncClient(timeout=60) as client:
        try:
            resp = await client.post(
                f"{MOONSHOT_BASE_URL}/chat/completions",
                headers={"Authorization": f"Bearer {MOONSHOT_API_KEY}"},
                json={
                    "model": "kimi-k2-6",
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt},
                    ],
                    "temperature": 0.6,
                    "max_tokens": 600,
                },
            )
            resp.raise_for_status()
            data = resp.json()
            text = data["choices"][0]["message"]["content"].strip()
            return {"briefing_text": text, "sources": _format_sources(news)}
        except Exception as exc:
            return _fallback_briefing(research, error=str(exc))


def _fallback_briefing(research: dict[str, Any], error: str | None = None) -> dict[str, str]:
    person = research["person_name"]
    company = research["company_name"]
    role = research.get("role_hint", "executive")
    wiki = research.get("company_wikipedia") or {}
    news = research.get("recent_news", [])
    glassdoor = research.get("glassdoor", {})

    text = f"You have a meeting with {person} at {company}. They are a {role}."
    if wiki.get("extract"):
        text += f" {company} is {wiki['extract'][:200]}"
    if news:
        text += f" Recent headline: {news[0]['title']}."
    if glassdoor.get("rating"):
        text += f" Glassdoor rating is {glassdoor['rating']}."
    text += " Good luck in your meeting."
    if error:
        text += f" Note: AI synthesis failed, showing raw data. Error: {error}"
    return {"briefing_text": text, "sources": _format_sources(news)}


def _format_sources(news: list[dict[str, str]]) -> str:
    if not news:
        return ""
    return "\n".join(f"- {n['title']} ({n['url']})" for n in news)
