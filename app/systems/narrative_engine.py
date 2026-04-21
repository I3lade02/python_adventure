from __future__ import annotations

import random

from app.models.entities import Enemy, Location, Quest
from app.services.content_loader import ContentLoader

class NarrativeEngine:
    def __init__(self, loader: ContentLoader) -> None:
        self.loader = loader
        self.templates = loader.load_narrative_templates()
        
    def render_location_intro(self, location: Location) -> str:
        pool = self.templates["location_intro"].get(location.location_type.value, [])
        template = self._choose(pool, fallback="You arrive at {location_name}")
        return template.format(location_name=location.name)
    
    def render_quest_summary(self, quest: Quest, location_name: str) -> str:
        pool = self.templates.get("quest_summary", [])
        template = self._choose(
            pool,
            fallback="{title}: Travel to {location_name} and deal with {target}"
        )
        return template.format(
            title=quest.title,
            location_name=location_name,
            target=self._humanize_token(quest.target_id),
        )
        
    def render_quest_offer(self, quest: Quest) -> str:
        pool = self.templates.get("quest_offer", [])
        template = self._choose(pool, fallback="{title}")
        return template.format(title=quest.title)
    
    def render_combat_intro(self, enemy: Enemy) -> str:
        pool = self.templates.get("combat_intro", [])
        template = self._choose(pool, fallback="{enemy_name} attacks!")
        return template.format(enemy_name=enemy.name)
    
    def render_victory_text(self, enemy: Enemy) -> str:
        pool = self.templates.get("victory_text", [])
        template = self._choose(pool, fallback="{enemy_name} is defeated")
        return template.format(enemy_name=enemy.name)
    
    def render_defeat_text(self) -> str:
        pool = self.templates.get("defeat_text", [])
        return self._choose(pool, fallback="You have been defeated")
    
    def render_travel_text(self, from_location: str, to_location: str) -> str:
        pool = self.templates.get("travel_text", [])
        template = self._choose(
            pool,
            fallback="You travel from {from_location} to {to_location}",
        )
        return template.format(
            from_location=from_location,
            to_location=to_location,
        )
        
    def _choose(self, pool: list[str], fallback: str) -> str:
        if not pool:
            return fallback
        return random.choice(pool)
    
    def _humanize_token(self, value: str | None) -> str:
        if not value:
            return "an unknown matter"
        return value.replace("_", " ")