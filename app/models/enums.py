from __future__ import annotations

from enum import Enum

class PlayerClass(str, Enum):
    WARRIOR = "warrior"
    RANGER = "ranger"
    MAGE = "mage"

class LocationType(str, Enum):
    TOWN = "town"
    ROAD = "road"
    WILDERNESS = "wilderness"
    DUNGEON = "dungeon"

class QuestState(str, Enum):
    AVAILABLE = "available"
    ACCEPTED = "accepted"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"

class EventType(str, Enum):
    COMBAT = "combat"
    CONVERSATIONS = "conversation"
    MERCHANT = "merchant"
    DISCOVERY = "discovery"
    AMBUSH = "ambush"
    TREASURE = "treasure"
    DILEMA = "dilema"
    TRAP = "trap"
    OBSTACLE = "obstacle"
    QUEST_UPDATE = "quest_update"

class ItemType(str, Enum):
    WEAPON = "weapon"
    ARMOR = "armor"
    CONSUMABLE = "consumable"
    TREASURE = "treasure"
    QUEST = "quest"

class NPCRole(str, Enum):
    VILLAGER = "villager"
    MERCHANT = "merchant"
    GUARD = "guard"
    SCHOLAR = "scholar"
    SCOUT = "scout"
    BANDIT = "bandit"
    PRIEST = "priest"

class Faction(str, Enum):
    NEUTRAL = "neutral"
    TOWNSFOLK = "townsfolk"
    BANDITS = "bandits"
    CULT = "cult"
    RANGERS = "rangers"
    NOBILITY = "nobility"

class StatusEffect(str, Enum):
    NONE = "none"
    POISONED = "poisoned"
    BLESSED = "blessed"
    WOUNDED = "wounded"
    INSPIRED = "inspired"