"""Topics ki queue: agla topic nikalna aur istemal shuda ko mark karna."""
import json
import config


def load() -> list[dict]:
    if not config.TOPICS_FILE.exists():
        return []
    raw = config.TOPICS_FILE.read_text(encoding="utf-8").strip()
    return json.loads(raw) if raw else []


def save(items: list[dict]):
    config.TOPICS_FILE.parent.mkdir(parents=True, exist_ok=True)
    config.TOPICS_FILE.write_text(
        json.dumps(items, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def next_topic() -> dict | None:
    for item in load():
        if item.get("status", "pending") == "pending":
            return item
    return None


def mark(topic: str, status: str):
    items = load()
    for item in items:
        if item["topic"] == topic:
            item["status"] = status
    save(items)
