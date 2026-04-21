from __future__ import annotations

import random

from app.models.entities import Quest, WorldState
from app.models.enums import LocationType, QuestState
from app.services.content_loader import ContentLoader

class QuestEngine:
    def __init__(self, loader: ContentLoader) -> None:
        self.loader = loader
        self.templates = loader.load_quest_templates()
        
    def generate_quests(self, world: WorldState, count: int = 3) -> dict[str, Quest]:
        generated: dict[str, Quest] = {}
        
        available_locations = list(world.locations.values())
        if not available_locations:
            return generated
        
        attempts = 0
        while len(generated) < count and attempts < count * 10:
            attempts += 1
            template = random.choice(self.templates)
            quest = self._build_quest_from_template(template, world)
            if quest is None:
                continue
            if quest.quest_id in generated:
                continue
            generated[quest.quest_id] = quest
            
        return generated
    
    def _build_quest_from_template(
        self,
        template: dict,
        world: WorldState,
    ) -> Quest | None:
        allowed_types = {
            LocationType(value)
            for value in template.get("location_types", [])
        }
        
        matching_locations = [
            location
            for location in world.locations.values()
            if location.location_type in allowed_types
        ]
        
        if not matching_locations:
            return None
        
        chosen_location = random.choice(matching_locations)
        title = random.choice(template["title_templates"])
        target_id = random.choice(template["target_pool"])
        reward_min, reward_max = template["reward_gold_range"]
        reward_gold = random.randint(reward_min, reward_max)
        complication = random.choice(template["complications"])
        twist = random.choice(template["twists"])
        resolution_paths = list(template.get("resolution_paths", []))
        
        quest_id = f"{template['template_id']}__{chosen_location.location_id}__{target_id}"
        
        description = (
            f"{title}. Travel to {chosen_location.name} and deal with {target_id.replace('_', ' ')}. "
            f"Complication: {complication}. Twist: {twist}"
        )
        
        return Quest(
            quest_id=quest_id,
            title=title,
            description=description,
            objective_type=template["objective_type"],
            target_id=target_id,
            location_id=chosen_location.location_id,
            reward_gold=reward_gold,
            reward_item_id=None,
            complication=complication,
            twist=twist,
            resolution_paths=resolution_paths,
            state=QuestState.AVAILABLE,
        )