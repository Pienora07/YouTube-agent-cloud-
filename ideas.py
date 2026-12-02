"""Step 1: Video ideas generate karna."""
import json
import re
import config


def _client():
    if not config.ANTHROPIC_API_KEY:
        raise RuntimeError("ANTHROPIC_API_KEY khali hai. .env ya GitHub Secrets mein add karo.")
    import anthropic  # yahan import hai taake bina anthropic ke bhi baqi program chale
    return anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)


def _extract_json(text: str):
    cleaned = text.strip()
    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned, flags=re.IGNORECASE)
    if fence:
        cleaned = fence.group(1).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    decoder = json.JSONDecoder()
    for idx, ch in enumerate(cleaned):
        if ch in ("[", "{"):
            try:
                obj, _ = decoder.raw_decode(cleaned, idx)
                return obj
            except json.JSONDecodeError:
                continue
    raise ValueError(f"Claude response mein valid JSON nahi mila: {text[:200]!r}")


def _response_text(resp) -> str:
    parts = [b.text for b in getattr(resp, "content", []) if getattr(b, "type", "") == "text"]
    if not parts:
        raise RuntimeError("Claude API ne khali jawab diya.")
    return "\n".join(parts)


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
    data = _extract_json(_response_text(resp))
    if not isinstance(data, list):
        raise ValueError("Ideas response JSON list hona chahiye tha.")
    return data
