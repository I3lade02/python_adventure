from __future__ import annotations

from app.core.game_engine import GameEngine
from app.models.enums import PlayerClass


def run_model_test() -> None:
    engine = GameEngine()
    engine.new_game("Edrin", PlayerClass.WARRIOR)

    print("=== INITIAL STATE ===")
    snapshot = engine.get_snapshot()
    print(f"Player: {snapshot.player.name}")
    print(f"Class: {snapshot.player.player_class.value}")
    print(f"Region: {snapshot.world.region_name}")
    print(f"Location: {snapshot.current_location_name}")
    print()

    print("=== LOG ===")
    for line in snapshot.narrative_log:
        print(f"- {line}")
    print()

    neighbors = engine.get_neighbor_locations()
    print("=== NEIGHBORS ===")
    for location_id, name in neighbors:
        print(f"- {location_id}: {name}")
    print()

    if neighbors:
        destination_id, destination_name = neighbors[0]
        engine.travel_to(destination_id)
        print(f"Traveled to: {destination_name}")
        print()

    engine.trigger_location_event()

    if engine.combat_state is not None:
        engine.combat_player_attack()
        if engine.combat_state is not None:
            engine.combat_player_defend()
        if engine.combat_state is not None:
            engine.combat_player_use_item("healing_potion")
    elif engine.current_encounter is not None:
        first_choice = engine.current_encounter.choices[0] if engine.current_encounter.choices else "continue"
        engine.resolve_noncombat_choice(first_choice)

    engine.save_game("slot_1")
    engine.load_game("slot_1")

    print("=== FINAL LOG ===")
    for line in engine.get_snapshot().narrative_log:
        print(f"- {line}")
    print()

    print("=== SAVE SLOTS ===")
    print(engine.list_saves())