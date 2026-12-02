"""Step 1: Video ideas generate karna."""
import json
import config


def _client():
    import anthropic  # yahan import hai taake bina anthropic ke bhi baqi program chale
    return anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)


def _extract_json(text: str):
    start = min([i for i in (text.find("["), text.find("{")) if i != -1])
    end = max(text.rfind("]"), text.rfind("}")) + 1
    return json.loads(text[start:end])


def generate_ideas(count: int = 10, avoid: list[str] | None = None) -> list[dict]:
    avoid_txt = ""
    if avoid:
        avoid_txt = "\nYe topics pehle ban chuke hain, inhein dobara mat do:\n- " + "\n- ".join(avoid)

    prompt = f"""Tum ek YouTube strategist ho. Channel ka niche: {config.NICHE}.
Zubaan: {config.LANGUAGE}.

{count} aise video ideas do jin par click aane ke chances zyada hon.
Har idea ke liye ye do:
- title (clickable lekin jhoota nahi)
- hook (pehle 10 second mein kya kehna hai)
- why (log kyun dekhein ge)
{avoid_txt}

Sirf JSON array wapis karo: [{{"title": "...", "hook": "...", "why": "..."}}]"""

    resp = _client().messages.create(
        model=config.CLAUDE_MODEL,
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}],
    )
    return _extract_json(resp.content[0].text)
