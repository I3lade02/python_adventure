from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.models.enums import (
    EventType,
    Faction,
    ItemType,
    LocationType,
    NPCRole,
    PlayerClass,
    QuestState,
    StatusEffect,
)

@dataclass(slots=True)
class Item:
    item_id: str
    name: str
    item_type: ItemType
    description: str
    value: int = 0
    power: int = 0
    heal_amount: int = 0

@dataclass(slots=True)
class InventoryEntry:
    item_id: str
    quantity: int = 1

@dataclass(slots=True)
class PlayerStats:
    strength: int
    agility: int
    intellect: int
    vitality: int

@dataclass(slots=True)
class Player:
    name: str
    player_class: PlayerClass
    stats: PlayerStats
    max_hp: int
    hp: int
    max_resource: int
    resource: int
    gold: int = 0
    inventory: list[InventoryEntry] = field(default_factory=list)
    equipped_weapon_id: str | None = None
    equipped_armor_id: str | None = None
    status_effects: list[StatusEffect] = field(default_factory=list)
    reputation: dict[str, int] = field(default_factory=dict)
    current_location_id: str = ""
    discovered_locations: set[str] = field(default_factory=set)
    is_defending: bool = False

@dataclass(slots=True)
class NPC:
    npc_id: str
    name: str
    role: NPCRole
    temperament: str
    faction: Faction
    dialogue_pool: list[str] = field(default_factory=list)
    is_quest_giver: bool = False
    is_merchant: bool = False
    hostility: int = 0
    relationship: int = 0
    memory_flags: dict[str, bool] = field(default_factory=dict)

@dataclass(slots=True)
class Enemy:
    enemy_id: str
    name: str
    description: str
    max_hp: int
    hp: int
    attack: int
    defense: int
    behavior: str
    reward_gold: int = 0
    is_defending: bool = False

@dataclass(slots=True)
class Location:
    location_id: str
    name: str
    location_type: LocationType
    description: str
    danger_level: int
    neighbors: list[str] = field(default_factory=list)
    faction_presence: list[Faction] = field(default_factory=list)
    discovered: bool = False

@dataclass(slots=True)
class Quest:
    quest_id: str
    title: str
    description: str
    objective_type: str
    target_id: str | None
    location_id: str
    reward_gold: int
    reward_item_id: str | None
    complication: str | None = None
    twist: str | None = None
    resolution_paths: list[str] = field(default_factory=list)
    state: QuestState = QuestState.AVAILABLE

@dataclass(slots=True)
class Encounter:
    encounter_id: str
    event_type: EventType
    title: str
    description: str
    choices: list[str] = field(default_factory=list)
    enemy_ids: list[str] = field(default_factory=list)
    rewards: dict[str, Any] = field(default_factory=dict)

@dataclass(slots=True)
class WorldState:
    region_name: str
    locations: dict[str, Location] = field(default_factory=dict)
    npcs: dict[str, NPC] = field(default_factory=dict)
    active_quests: dict[str, Quest] = field(default_factory=dict)
    completed_quests: dict[str, Quest] = field(default_factory=dict)
    world_flags: dict[str, bool] = field(default_factory=dict)
    day: int = 1
    time_of_day: str = "morning"
