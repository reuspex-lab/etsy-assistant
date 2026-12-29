import json
from datetime import datetime
from pathlib import Path


MEMORY_FOLDER = Path("shop_memory")
MEMORY_FILE = MEMORY_FOLDER / "shop_memory.json"


DEFAULT_MEMORY = {
    "created_at": None,
    "updated_at": None,
    "shop_identity": {
        "shop_type": "handmade ceramic art shop",
        "artist": "Gennady Dvorkin",
        "core_style": [
            "wabi-sabi",
            "Japanese tea ceremony",
            "handmade ceramic art",
            "quiet luxury",
            "gallery minimalism",
            "warm natural textures",
        ],
    },
    "visual_strategy": {
        "main_goal": "Create one unified premium visual identity for the Etsy shop.",
        "photo_rules": [
            "AI selects the best main photo automatically.",
            "AI orders gallery photos automatically.",
            "All product images should follow a unified warm gallery style.",
            "Main thumbnails must be clear, centered, high contrast, and clickable.",
            "Detail photos should show texture, glaze, shape, and handmade imperfections.",
        ],
    },
    "seo_strategy": {
        "main_goal": "Improve Etsy search visibility and conversion through AI optimized titles, tags, descriptions, and attributes.",
        "ai_controls": [
            "titles",
            "descriptions",
            "tags",
            "materials",
            "attributes",
            "listing text quality",
        ],
    },
    "automation_strategy": {
        "human_controls": [
            "raw photos",
            "new physical products",
            "price confirmation",
            "shipping limitations",
            "final business-level approval",
        ],
        "ai_controls": [
            "photo styling",
            "photo ranking",
            "gallery ordering",
            "SEO writing",
            "listing optimization",
            "activity planning",
            "competitor analysis",
        ],
    },
    "etsy_activity_strategy": {
        "new_listing_every_days": 3,
        "seo_refresh_every_days": 14,
        "photo_refresh_every_days": 30,
        "competitor_check_every_days": 7,
        "shop_audit_every_days": 30,
    },
    "history": [],
}


def load_memory():
    MEMORY_FOLDER.mkdir(parents=True, exist_ok=True)

    if not MEMORY_FILE.exists():
        memory = DEFAULT_MEMORY.copy()
        now = datetime.now().isoformat()
        memory["created_at"] = now
        memory["updated_at"] = now

        save_memory(memory)

        return memory

    with open(MEMORY_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_memory(memory):
    MEMORY_FOLDER.mkdir(parents=True, exist_ok=True)

    memory["updated_at"] = datetime.now().isoformat()

    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, ensure_ascii=False, indent=2)


def add_history_event(event_type, description):
    memory = load_memory()

    memory["history"].append({
        "time": datetime.now().isoformat(),
        "type": event_type,
        "description": description,
    })

    save_memory(memory)

    print(f"Записано в память магазина: {event_type}")


def main():
    memory = load_memory()

    add_history_event(
        "system_initialized",
        "Shop memory module initialized for Etsy AI Manager."
    )

    print("Память магазина готова.")
    print(f"Файл: {MEMORY_FILE}")


if __name__ == "__main__":
    main()