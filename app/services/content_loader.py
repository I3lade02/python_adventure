from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.models.entities import Enemy, Item
from app.models.enums import ItemType

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


class ContentLoader:
    def __init__(self, data_dir: Path | None = None) -> None:
        self.data_dir = data_dir or DATA_DIR

    def _read_json(self, filename: str) -> Any:
        file_path = self.data_dir / filename
        with file_path.open("r", encoding="utf-8") as f:
            return json.load(f)

    def load_items(self) -> dict[str, Item]:
        raw_items = self._read_json("items.json")
        items: dict[str, Item] = {}

        for entry in raw_items:
            item = Item(
                item_id=entry["item_id"],
                name=entry["name"],
                item_type=ItemType(entry["item_type"]),
                description=entry["description"],
                value=entry.get("value", 0),
                power=entry.get("power", 0),
                heal_amount=entry.get("heal_amount", 0),
            )
            items[item.item_id] = item

        return items

    def load_enemies(self) -> dict[str, Enemy]:
        raw_enemies = self._read_json("enemies.json")
        enemies: dict[str, Enemy] = {}

        for entry in raw_enemies:
            enemy = Enemy(
                enemy_id=entry["enemy_id"],
                name=entry["name"],
                description=entry["description"],
                max_hp=entry["max_hp"],
                hp=entry["max_hp"],
                attack=entry["attack"],
                defense=entry["defense"],
                behavior=entry["behavior"],
                reward_gold=entry.get("reward_gold", 0),
            )
            enemies[enemy.enemy_id] = enemy

        return enemies

    def load_world_content(self) -> dict[str, list[str]]:
        data = self._read_json("world_content.json")
        return {
            "region_names": data.get("region_names", []),
            "town_names": data.get("town_names", []),
            "road_names": data.get("road_names", []),
            "wilderness_names": data.get("wilderness_names", []),
            "dungeon_names": data.get("dungeon_names", []),
        }
        
    def load_quest_templates(self) -> list[dict[str, Any]]:
        raw_templates = self._read_json("quest_templates.json")
        return list(raw_templates)
    
    def load_narrative_templates(self) -> dict[str, Any]:
        data = self._read_json("narrative_templates.json")
        return dict(data)
    
    def load_events(self) -> dict[str, list[dict[str, int]]]:
        return self._read_json("events.json")