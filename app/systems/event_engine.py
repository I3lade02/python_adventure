from __future__ import annotations

import random

from app.models.entities import Encounter, Enemy, Location
from app.models.enums import EventType
from app.services.content_loader import ContentLoader

class EventEngine:
    def __init__(self, loader: ContentLoader) -> None:
        self.loader = loader
        self.event_table = loader.load_events()
        self.enemies = loader.load_enemies()
        
    def generate_event(self, location: Location) -> Encounter:
        event_type = self._roll_event_type(location)
        
        if event_type in {EventType.COMBAT, EventType.AMBUSH}:
            return self._create_combat_encounter(location)
        
        if event_type == EventType.TREASURE:
            return self._create_treasure_event(location)
        
        if event_type == EventType.DISCOVERY:
            return self._create_discovery_event(location)
        
        if event_type == EventType.TRAP:
            return self._create_trap_event(location)
        
        #fallback
        return self._create_discovery_event(location)
    
    def _roll_event_type(self, location: Location) -> EventType:
        entries = self.event_table.get(location.location_type.value, [])
        
        types = [EventType(e["type"]) for e in entries]
        weights = [e["weight"] for e in entries]
        
        return random.choices(types, weights=weights, k=1)[0]
    
    def _create_combat_encounter(self, location: Location) -> Encounter:
        enemy = self._pick_enemy(location)
        
        return Encounter(
            encounter_id=f"Combat_{enemy.enemy_id}",
            event_type=EventType.COMBAT,
            title="Combat Encounter",
            description=f"You are attacked by {enemy.name}",
            enemy_ids=[enemy.enemy_id],
            choices=["attack", "defend", "flee"],
        )
        
    def _create_treasure_event(self, location: Location) -> Encounter:
        gold = random.randint(5, 20)
        
        return Encounter(
            encounter_id="treasure",
            event_type=EventType.TREASURE,
            title="Hidden stash",
            description=f"You find a hidden stash containing {gold} gold",
            rewards={"gold": gold},
            choices=["take", "leave"],
        )
        
    def _create_discovery_event(self, location: Location) -> Encounter:
        return Encounter(
            encounter_id="discovery",
            event_type=EventType.DISCOVERY,
            title="Quiet Moment",
            description="You take a moment to observe your surroundings",
            choices=["continue"],
        )
        
    def _create_trap_event(self, location: Location) -> Encounter:
        damage = random.randint(3, 10)
        
        return Encounter(
            encounter_id="trap",
            event_type=EventType.TRAP,
            title="TRAP!",
            description=f"You trigger a trap and take {damage} damage!",
            choices=["continue"],
        )
        
    def _pick_enemy(self, location: Location) -> Enemy:
        #simple version: random enemy
        return random.choice(list(self.enemies.values()))