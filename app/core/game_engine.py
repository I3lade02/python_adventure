from __future__ import annotations

from dataclasses import dataclass

from app.models.entities import Encounter, Enemy, Item, Player, WorldState
from app.models.enums import EventType, PlayerClass, QuestState
from app.services.content_loader import ContentLoader
from app.services.save_service import SaveService
from app.systems.combat_engine import CombatEngine, CombatState
from app.systems.event_engine import EventEngine
from app.systems.narrative_engine import NarrativeEngine
from app.systems.player_factory import PlayerFactory
from app.systems.quest_engine import QuestEngine
from app.systems.world_generator import WorldGenerator


@dataclass(slots=True)
class GameSnapshot:
    player: Player
    world: WorldState
    current_location_name: str
    narrative_log: list[str]
    current_encounter: Encounter | None
    combat_state: CombatState | None


class GameEngine:
    def __init__(self) -> None:
        self.loader = ContentLoader()
        self.save_service = SaveService()

        self.items: dict[str, Item] = self.loader.load_items()
        self.enemy_templates: dict[str, Enemy] = self.loader.load_enemies()

        self.world_generator = WorldGenerator(self.loader)
        self.player_factory = PlayerFactory()
        self.quest_engine = QuestEngine(self.loader)
        self.narrative_engine = NarrativeEngine(self.loader)
        self.event_engine = EventEngine(self.loader)
        self.combat_engine = CombatEngine(self.items)

        self.player: Player | None = None
        self.world: WorldState | None = None
        self.current_encounter: Encounter | None = None
        self.combat_state: CombatState | None = None
        self.narrative_log: list[str] = []

    def new_game(self, player_name: str, player_class: PlayerClass) -> None:
        self.world = self.world_generator.generate_world()
        self.player = self.player_factory.create_player(
            name=player_name,
            player_class=player_class,
            world=self.world,
        )
        self.world.active_quests = self.quest_engine.generate_quests(self.world, count=4)

        self.current_encounter = None
        self.combat_state = None
        self.narrative_log = []

        location = self.get_current_location()
        self._log(f"Welcome, {self.player.name}.")
        self._log(f"You enter the region of {self.world.region_name}.")
        self._log(self.narrative_engine.render_location_intro(location))

    def get_snapshot(self) -> GameSnapshot:
        self._require_game()

        location = self.get_current_location()
        return GameSnapshot(
            player=self.player,
            world=self.world,
            current_location_name=location.name,
            narrative_log=list(self.narrative_log),
            current_encounter=self.current_encounter,
            combat_state=self.combat_state,
        )

    def get_current_location(self):
        self._require_game()
        return self.world.locations[self.player.current_location_id]

    def get_neighbor_locations(self) -> list[tuple[str, str]]:
        current_location = self.get_current_location()
        neighbors: list[tuple[str, str]] = []

        for location_id in current_location.neighbors:
            location = self.world.locations[location_id]
            neighbors.append((location_id, location.name))

        return neighbors

    def travel_to(self, location_id: str) -> bool:
        self._require_game()

        if self.combat_state is not None and not self.combat_state.is_over:
            self._log("You cannot travel while in combat.")
            return False

        current_location = self.get_current_location()
        if location_id not in current_location.neighbors:
            self._log("That destination is not reachable from here.")
            return False

        destination = self.world.locations[location_id]
        self.player.current_location_id = location_id
        self.player.discovered_locations.add(location_id)
        destination.discovered = True

        self._log(
            self.narrative_engine.render_travel_text(
                from_location=current_location.name,
                to_location=destination.name,
            )
        )
        self._log(self.narrative_engine.render_location_intro(destination))
        return True

    def trigger_location_event(self) -> Encounter | None:
        self._require_game()

        if self.combat_state is not None and not self.combat_state.is_over:
            self._log("You are already in combat.")
            return self.current_encounter

        location = self.get_current_location()
        encounter = self.event_engine.generate_event(location)
        self.current_encounter = encounter

        self._log(f"[{encounter.event_type.value.upper()}] {encounter.title}")
        self._log(encounter.description)

        if encounter.event_type == EventType.COMBAT:
            self._start_combat_from_encounter(encounter)

        return encounter

    def resolve_noncombat_choice(self, choice: str) -> None:
        self._require_game()

        if self.current_encounter is None:
            self._log("There is no active encounter.")
            return

        encounter = self.current_encounter

        if encounter.event_type == EventType.TREASURE and choice == "take":
            gold = int(encounter.rewards.get("gold", 0))
            self.player.gold += gold
            self._log(f"You take {gold} gold.")
        elif encounter.event_type == EventType.TREASURE:
            self._log("You leave the treasure untouched.")
        elif encounter.event_type == EventType.TRAP:
            damage = int(encounter.rewards.get("damage", 0))
            self.player.hp = max(0, self.player.hp - damage)
            self._log(f"You suffer {damage} damage from the trap.")
        else:
            self._log(f"You choose: {choice}")

        self._advance_quest_progress_for_location()
        self.current_encounter = None

    def combat_player_attack(self) -> None:
        if not self._ensure_combat():
            return

        self.combat_engine.player_attack(self.combat_state)
        self._flush_combat_log()
        self._finalize_combat_if_finished()

    def combat_player_defend(self) -> None:
        if not self._ensure_combat():
            return

        self.combat_engine.player_defend(self.combat_state)
        self._flush_combat_log()
        self._finalize_combat_if_finished()

    def combat_player_use_item(self, item_id: str) -> None:
        if not self._ensure_combat():
            return

        self.combat_engine.player_use_item(self.combat_state, item_id)
        self._flush_combat_log()
        self._finalize_combat_if_finished()

    def combat_player_flee(self) -> None:
        if not self._ensure_combat():
            return

        self.combat_engine.player_flee(self.combat_state)
        self._flush_combat_log()
        self._finalize_combat_if_finished()

    def save_game(self, slot_name: str) -> None:
        self._require_game()
        path = self.save_service.save_game(slot_name, self.player, self.world)
        self._log(f"Game saved to slot '{path.stem}'.")

    def load_game(self, slot_name: str) -> None:
        player, world = self.save_service.load_game(slot_name)
        self.player = player
        self.world = world
        self.current_encounter = None
        self.combat_state = None
        self.narrative_log = []
        self._log(f"Loaded save '{slot_name}'.")
        self._log(self.narrative_engine.render_location_intro(self.get_current_location()))

    def list_saves(self) -> list[str]:
        return self.save_service.list_saves()

    def _start_combat_from_encounter(self, encounter: Encounter) -> None:
        enemy_id = encounter.enemy_ids[0] if encounter.enemy_ids else None
        if not enemy_id:
            self._log("The encounter tried to start combat, but no enemy was found.")
            return

        template_enemy = self.enemy_templates.get(enemy_id)
        if template_enemy is None:
            self._log(f"Enemy template '{enemy_id}' could not be found.")
            return

        enemy = self._clone_enemy(template_enemy)
        self.combat_state = self.combat_engine.start_combat(self.player, enemy)
        self._log(self.narrative_engine.render_combat_intro(enemy))
        self._flush_combat_log()

    def _flush_combat_log(self) -> None:
        if self.combat_state is None:
            return

        while self.combat_state.log:
            self._log(self.combat_state.log.pop(0))

    def _finalize_combat_if_finished(self) -> None:
        if self.combat_state is None or not self.combat_state.is_over:
            return

        if self.combat_state.winner == "player":
            self._log(self.narrative_engine.render_victory_text(self.combat_state.enemy))
            self._advance_quest_progress_for_location()
        elif self.combat_state.winner == "enemy":
            self._log(self.narrative_engine.render_defeat_text())
        elif self.combat_state.winner == "fled":
            self._log("You survive, but the encounter remains unresolved.")

        self.current_encounter = None
        self.combat_state = None

    def _advance_quest_progress_for_location(self) -> None:
        current_location_id = self.player.current_location_id

        for quest in self.world.active_quests.values():
            if quest.location_id == current_location_id and quest.state in {
                QuestState.AVAILABLE,
                QuestState.ACCEPTED,
                QuestState.IN_PROGRESS,
            }:
                quest.state = QuestState.COMPLETED
                self._log(f"Quest completed: {quest.title}")
                self.player.gold += quest.reward_gold
                self._log(f"You gain {quest.reward_gold} gold from the quest reward.")

    def _clone_enemy(self, enemy: Enemy) -> Enemy:
        return Enemy(
            enemy_id=enemy.enemy_id,
            name=enemy.name,
            description=enemy.description,
            max_hp=enemy.max_hp,
            hp=enemy.max_hp,
            attack=enemy.attack,
            defense=enemy.defense,
            behavior=enemy.behavior,
            reward_gold=enemy.reward_gold,
            is_defending=False,
        )

    def _ensure_combat(self) -> bool:
        self._require_game()

        if self.combat_state is None or self.combat_state.is_over:
            self._log("There is no active combat.")
            return False

        return True

    def _require_game(self) -> None:
        if self.player is None or self.world is None:
            raise RuntimeError("Game has not been initialized.")

    def _log(self, text: str) -> None:
        self.narrative_log.append(text)