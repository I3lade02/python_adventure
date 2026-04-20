from __future__ import annotations

from app.models.enums import PlayerClass
from app.services.content_loader import ContentLoader
from app.systems.player_factory import PlayerFactory
from app.systems.world_generator import WorldGenerator


def run_model_test() -> None:
    loader = ContentLoader()
    world_generator = WorldGenerator(loader)
    player_factory = PlayerFactory()

    world = world_generator.generate_world()
    player = player_factory.create_player(
        name="Edrin",
        player_class=PlayerClass.WARRIOR,
        world=world,
    )

    print(f"\nGenerated region: {world.region_name}\n")

    for location_id, loc in world.locations.items():
        start_marker = " (START)" if location_id == player.current_location_id else ""
        print(f"{loc.name} [{loc.location_type}]{start_marker}")
        print(f"  Danger: {loc.danger_level}")
        print(f"  Neighbors: {loc.neighbors}")
        print()

    print("Player:")
    print(f"  Name: {player.name}")
    print(f"  Class: {player.player_class}")
    print(f"  HP: {player.hp}/{player.max_hp}")
    print(f"  Resource: {player.resource}/{player.max_resource}")
    print(f"  Gold: {player.gold}")
    print(f"  Weapon: {player.equipped_weapon_id}")
    print(f"  Armor: {player.equipped_armor_id}")
    print(f"  Location: {player.current_location_id}")
    print("  Inventory:")
    for entry in player.inventory:
        print(f"    - {entry.item_id} x{entry.quantity}")