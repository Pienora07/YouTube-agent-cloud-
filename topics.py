"""Topics ki queue: agla topic nikalna aur istemal shuda ko mark karna."""
import json
import config


def load() -> list[dict]:
    if not config.TOPICS_FILE.exists():
        return []
    return json.loads(config.TOPICS_FILE.read_text(encoding="utf-8"))


def save(items: list[dict]):
    config.TOPICS_FILE.write_text(
        json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8"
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
