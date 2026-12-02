"""Step 2: Topic se poori script, scenes, title, description aur tags banana."""
import json
from pathlib import Path

import config
from ideas import _client, _extract_json, _response_text


def _validate_script(data: dict, fallback_title: str = "YouTube Video") -> dict:
    if not isinstance(data, dict):
        raise ValueError("Script JSON object hona chahiye.")
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("Script mein 'scenes' list khali ya ghair-maujood hai.")
    cleaned_scenes = []
    for i, sc in enumerate(scenes, 1):
        if not isinstance(sc, dict):
            raise ValueError(f"Scene {i} sahi format mein nahi hai.")
        narration = str(sc.get("narration", "")).strip()
        if not narration:
            continue
        cleaned_scenes.append({
            "narration": narration,
            "visual_query": str(sc.get("visual_query", "")).strip() or "person working laptop",
            "on_screen_text": str(sc.get("on_screen_text", "")).strip(),
        })
    if not cleaned_scenes:
        raise ValueError("Script ke kisi bhi scene mein narration maujood nahi hai.")

    title = str(data.get("title", "")).strip() or fallback_title
    return {
        "title": title,
        "description": str(data.get("description", "")).strip() or title,
        "tags": [str(t).strip() for t in data.get("tags", []) if str(t).strip()],
        "thumbnail_text": str(data.get("thumbnail_text", "")).strip() or title[:20],
        "creator_todo": [str(t).strip() for t in data.get("creator_todo", []) if str(t).strip()],
        "scenes": cleaned_scenes,
    }


def load_script(path: str) -> dict:
    """Pehle se likhi hui script (JSON) parho, Claude API ke baghair."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Script file nahi mili: {path}")
    data = json.loads(p.read_text(encoding="utf-8"))
    return _validate_script(data, fallback_title=p.stem)


def generate_script(topic: str, keyword: str = "") -> dict:
    words = config.TARGET_MINUTES * 120  # Urdu narration ki raftaar thori dheemi
    kw_line = f"Main search keyword: {keyword}" if keyword else ""
    prompt = f"""Tum ek maahir YouTube scriptwriter ho jo Pakistani beginners ke liye likhta hai.
Topic: {topic}
{kw_line}
Channel niche: {config.NICHE}
Video ki lambai: taqreeban {config.TARGET_MINUTES} minute (~{words} alfaaz).

ZUBAAN KE QAWAAID (bohat zaroori):
- "narration": URDU SCRIPT (اردو رسم الخط) mein likho, kyun ke isay Urdu awaaz parhe gi.
  Angrezi naam (Claude, Amazon, Fiverr wagaira) bhi Urdu script mein likho (کلاڈ، ایمیزون، فائیور).
- "title", "description", "tags", "thumbnail_text": ROMAN URDU + English keywords mein likho,
  kyun ke log yahi search karte hain (maslan "Online Earning Pakistan Mein Kaise Karein? (Beginners 2026)").
  Title 70 haroof se kam, keyword shuru ke qareeb.

MAWAD KE QAWAAID:
- Mazboot hook (pehle 10 second), saaf aur amli points, aakhir mein chhota call-to-action.
- Sirf wo baatein likho jin par yaqeen ho. KOI jhoota dawa nahi: "roz 5000 kamao", "guaranteed income",
  farzi proof ya farzi figures bilkul nahi. Kamai ke baray mein hamesha haqeeqat pasand raho
  (waqt, mehnat, aur ye ke nateeja alag ho sakta hai).
- Kisi ek app/website ki tareef tab tak nahi jab tak asli aur sabit shuda na ho.
- Scam aur fake apps se hoshiyar karne wali baatein shamil karo jahan munasib ho.

Script ko scenes mein tor do. Har scene ke liye:
- narration: jo awaaz mein bola jayega (sirf bolne wala text)
- visual_query: Pexels stock video search ke liye 2-4 ANGREZI alfaaz (maslan "person typing laptop").
  Ye clip screen ke ek side par panel mein dikhti hai jabke 2D character bol raha hota hai, isliye clip
  seedha scene ke topic se milti julti ho.
- on_screen_text: panel ke neeche chhota label (2-4 alfaaz, ROMAN URDU ya English, Urdu script nahi)

"creator_todo": 3-5 cheezein jo insaan (channel owner) ko video upload se pehle KHUD jorni chahiyein taake
video mein asli value ho (maslan apni screen ka demo, apna tajurba, asli screenshot, ya apna comment).

Sirf ye JSON wapis karo:
{{
  "title": "...",
  "description": "... (SEO friendly, Roman Urdu + English, 2-3 paragraphs, aakhir mein disclaimer: nateeja har shakhs ka alag hota hai)",
  "tags": ["...", "..."],
  "thumbnail_text": "2-4 alfaaz ka bara text (Roman Urdu ya English)",
  "creator_todo": ["...", "..."],
  "scenes": [{{"narration": "...", "visual_query": "...", "on_screen_text": "..."}}]
}}"""

    resp = _client().messages.create(
        model=config.CLAUDE_MODEL,
        max_tokens=8000,
        messages=[{"role": "user", "content": prompt}],
    )
    data = _extract_json(_response_text(resp))
    return _validate_script(data, fallback_title=topic[:70])
