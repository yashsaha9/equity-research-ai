import json
from llm import ask


def company_profile(info, api_key):
    facts = {k: info.get(k) for k in
             ["longName", "sector", "industry", "city", "country", "website"]}
    prompt = f"""Company facts: {facts}

Business summary: {info.get('longBusinessSummary', '')}

Return ONLY valid JSON (no markdown) in this shape:
{{"founded": "year",
  "listed": "year and exchanges, e.g. '2004, NSE & BSE'",
  "operates_in": ["country or region", "..."],
  "domains": ["short business area", "..."]}}

Rules: use the summary first. Use general knowledge only if you are highly
confident, otherwise write "Not available" (or an empty list). Keep each item
under 4 words. At most 8 countries and 6 domains."""
    raw = ask(prompt, api_key).strip().replace("```json", "").replace("```", "")
    return json.loads(raw)