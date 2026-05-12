"""Collect public data about a person and company."""
import asyncio
import re
from typing import Any

import httpx
from bs4 import BeautifulSoup


async def wikipedia_summary(title: str) -> dict[str, Any] | None:
    """Fetch a summary from Wikipedia API."""
    url = "https://en.wikipedia.org/api/rest_v1/page/summary/"
    async with httpx.AsyncClient(timeout=20) as client:
        try:
            resp = await client.get(url + title.replace(" ", "_"))
            if resp.status_code == 200:
                data = resp.json()
                return {
                    "title": data.get("title"),
                    "extract": data.get("extract"),
                    "description": data.get("description"),
                }
        except Exception:
            pass
    return None


async def duckduckgo_news(query: str, max_results: int = 5) -> list[dict[str, str]]:
    """Fetch recent news headlines via DuckDuckGo HTML."""
    results: list[dict[str, str]] = []
    url = "https://html.duckduckgo.com/html/"
    async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
        try:
            resp = await client.post(url, data={"q": query + " news", "kl": "us-en"})
            soup = BeautifulSoup(resp.text, "html.parser")
            for result in soup.select(".result")[:max_results]:
                a = result.select_one(".result__a")
                snippet = result.select_one(".result__snippet")
                if a and snippet:
                    results.append({
                        "title": a.get_text(strip=True),
                        "snippet": snippet.get_text(strip=True),
                        "url": a.get("href", ""),
                    })
        except Exception:
            pass
    return results


async def company_wikipedia_page(company: str) -> dict[str, Any] | None:
    """Try to find the Wikipedia page for a company."""
    variants = [
        company.replace(" ", "_"),
        company.replace(" ", "_") + "_(company)",
        company.replace(" ", "_") + "_Inc.",
    ]
    for variant in variants:
        data = await wikipedia_summary(variant)
        if data and data.get("extract"):
            return data
    return None


async def glassdoor_signal(company: str) -> dict[str, Any]:
    """Scrape a rough Glassdoor rating if publicly visible."""
    url = f"https://www.glassdoor.com/Search/results.htm?keyword={company.replace(' ', '%20')}"
    async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
        try:
            resp = await client.get(url, headers={"User-Agent": "Mozilla/5.0"})
            text = resp.text
            # Look for rating pattern like 4.2 or 3.8
            ratings = re.findall(r'"rating":\s*([0-9]\.[0-9])', text)
            if ratings:
                return {"rating": float(ratings[0]), "source": "Glassdoor"}
        except Exception:
            pass
    return {}


async def research_person_and_company(person: str, company: str, role_hint: str | None = None) -> dict[str, Any]:
    """Gather all available public intelligence."""
    company_wiki = await company_wikipedia_page(company)
    news = await duckduckgo_news(company)
    glassdoor = await glassdoor_signal(company)

    return {
        "person_name": person,
        "company_name": company,
        "role_hint": role_hint,
        "company_wikipedia": company_wiki,
        "recent_news": news,
        "glassdoor": glassdoor,
    }
