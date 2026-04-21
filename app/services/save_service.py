from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from app.models.entities import (
    InventoryEntry,
    Location,
    NPC,
    Player,
    PlayerStats,
    Quest,
    WorldState,
)
from app.models.enums import (
    Faction,
    LocationType,
    NPCRole,
    PlayerClass,
    QuestState,
    StatusEffect,
)


class SaveService:
    def __init__(self, save_dir: Path | None = None) -> None:
        if save_dir is None:
            save_dir = Path(__file__).resolve().parent.parent / "saves"
        self.save_dir = save_dir
        self.save_dir.mkdir(parents=True, exist_ok=True)

    def save_game(self, slot_name: str, player: Player, world: WorldState) -> Path:
        file_path = self.save_dir / f"{slot_name}.json"

        payload = {
            "player": self._serialize_player(player),
            "world": self._serialize_world(world),
        }

        with file_path.open("w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)

        return file_path

    def load_game(self, slot_name: str) -> tuple[Player, WorldState]:
        file_path = self.save_dir / f"{slot_name}.json"

        with file_path.open("r", encoding="utf-8") as f:
            payload = json.load(f)

        player = self._deserialize_player(payload["player"])
        world = self._deserialize_world(payload["world"])
        return player, world

    def list_saves(self) -> list[str]:
        return sorted(path.stem for path in self.save_dir.glob("*.json"))

    def _serialize_player(self, player: Player) -> dict[str, Any]:
        data = asdict(player)
        data["player_class"] = player.player_class.value
        data["status_effects"] = [effect.value for effect in player.status_effects]
        data["discovered_locations"] = sorted(player.discovered_locations)
        return data

    def _serialize_world(self, world: WorldState) -> dict[str, Any]:
        return {
            "region_name": world.region_name,
            "locations": {
                location_id: self._serialize_location(location)
                for location_id, location in world.locations.items()
            },
            "npcs": {
                npc_id: self._serialize_npc(npc)
                for npc_id, npc in world.npcs.items()
            },
            "active_quests": {
                quest_id: self._serialize_quest(quest)
                for quest_id, quest in world.active_quests.items()
            },
            "completed_quests": {
                quest_id: self._serialize_quest(quest)
                for quest_id, quest in world.completed_quests.items()
            },
            "world_flags": dict(world.world_flags),
            "day": world.day,
            "time_of_day": world.time_of_day,
        }

    def _serialize_location(self, location: Location) -> dict[str, Any]:
        data = asdict(location)
        data["location_type"] = location.location_type.value
        data["faction_presence"] = [faction.value for faction in location.faction_presence]
        return data

    def _serialize_npc(self, npc: NPC) -> dict[str, Any]:
        data = asdict(npc)
        data["role"] = npc.role.value
        data["faction"] = npc.faction.value
        return data

    def _serialize_quest(self, quest: Quest) -> dict[str, Any]:
        data = asdict(quest)
        data["state"] = quest.state.value
        return data

    def _deserialize_player(self, data: dict[str, Any]) -> Player:
        return Player(
            name=data["name"],
            player_class=PlayerClass(data["player_class"]),
            stats=PlayerStats(**data["stats"]),
            max_hp=data["max_hp"],
            hp=data["hp"],
            max_resource=data["max_resource"],
            resource=data["resource"],
            gold=data.get("gold", 0),
            inventory=[InventoryEntry(**entry) for entry in data.get("inventory", [])],
            equipped_weapon_id=data.get("equipped_weapon_id"),
            equipped_armor_id=data.get("equipped_armor_id"),
            status_effects=[
                StatusEffect(effect) for effect in data.get("status_effects", [])
            ],
            reputation=dict(data.get("reputation", {})),
            current_location_id=data.get("current_location_id", ""),
            discovered_locations=set(data.get("discovered_locations", [])),
            is_defending=data.get("is_defending", False),
        )

    def _deserialize_world(self, data: dict[str, Any]) -> WorldState:
        return WorldState(
            region_name=data["region_name"],
            locations={
                location_id: self._deserialize_location(location_data)
                for location_id, location_data in data.get("locations", {}).items()
            },
            npcs={
                npc_id: self._deserialize_npc(npc_data)
                for npc_id, npc_data in data.get("npcs", {}).items()
            },
            active_quests={
                quest_id: self._deserialize_quest(quest_data)
                for quest_id, quest_data in data.get("active_quests", {}).items()
            },
            completed_quests={
                quest_id: self._deserialize_quest(quest_data)
                for quest_id, quest_data in data.get("completed_quests", {}).items()
            },
            world_flags=dict(data.get("world_flags", {})),
            day=data.get("day", 1),
            time_of_day=data.get("time_of_day", "morning"),
        )

    def _deserialize_location(self, data: dict[str, Any]) -> Location:
        return Location(
            location_id=data["location_id"],
            name=data["name"],
            location_type=LocationType(data["location_type"]),
            description=data["description"],
            danger_level=data["danger_level"],
            neighbors=list(data.get("neighbors", [])),
            faction_presence=[
                Faction(faction) for faction in data.get("faction_presence", [])
            ],
            discovered=data.get("discovered", False),
        )

    def _deserialize_npc(self, data: dict[str, Any]) -> NPC:
        return NPC(
            npc_id=data["npc_id"],
            name=data["name"],
            role=NPCRole(data["role"]),
            temperament=data["temperament"],
            faction=Faction(data["faction"]),
            dialogue_pool=list(data.get("dialogue_pool", [])),
            is_quest_giver=data.get("is_quest_giver", False),
            is_merchant=data.get("is_merchant", False),
            hostility=data.get("hostility", 0),
            relationship=data.get("relationship", 0),
            memory_flags=dict(data.get("memory_flags", {})),
        )

    def _deserialize_quest(self, data: dict[str, Any]) -> Quest:
        return Quest(
            quest_id=data["quest_id"],
            title=data["title"],
            description=data["description"],
            objective_type=data["objective_type"],
            target_id=data.get("target_id"),
            location_id=data["location_id"],
            reward_gold=data["reward_gold"],
            reward_item_id=data.get("reward_item_id"),
            complication=data.get("complication"),
            twist=data.get("twist"),
            resolution_paths=list(data.get("resolution_paths", [])),
            state=QuestState(data["state"]),
        )