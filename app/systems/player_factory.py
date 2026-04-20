from __future__ import annotations

from app.models.entities import InventoryEntry, Player, PlayerStats, WorldState
from app.models.enums import LocationType, PlayerClass

class PlayerFactory:
    def create_player(
            self,
            name: str,
            player_class: PlayerClass,
            world: WorldState,
    ) -> Player:
        stats, max_hp, max_resource, starting_gold, starter_items = self._build_class_package(
            player_class
        )

        start_location_id = self._find_start_location(world)

        player = Player(
            name=name,
            player_class=player_class,
            stats=stats,
            max_hp=max_hp,
            hp=max_hp,
            max_resource=max_resource,
            resource=max_resource,
            gold=starting_gold,
            inventory=starter_items,
            equipped_weapon_id=self._starting_weapon_id(player_class),
            equipped_armor_id="leather_armor",
            current_location_id=start_location_id,
            discovered_locations={start_location_id},
            reputation={},
            status_effects=[],
        )

        return player
    
    def _build_class_package(
            self,
            player_class: PlayerClass,
    ) -> tuple[PlayerStats, int, int, int, list[InventoryEntry]]:
        if player_class == PlayerClass.WARRIOR:
            return (
                PlayerStats(strength=7, agility=4, intellect=2, vitality=7),
                36,
                10,
                20,
                [
                    InventoryEntry(item_id="rusty_sword", quantity=1),
                    InventoryEntry(item_id="leather_armor", quantity=1),
                    InventoryEntry(item_id="healing_potion", quantity=2),
                ],
            )

        if player_class == PlayerClass.RANGER:
            return (
                PlayerStats(strength=5, agility=7, intellect=3, vitality=5),
                30,
                12,
                10,
                [
                    InventoryEntry(item_id="traveler_dagger", quantity=1),
                    InventoryEntry(item_id="leather_armor", quantity=1),
                    InventoryEntry(item_id="healing_potion", quantity=2),
                ],
            )
        
        return (
            PlayerStats(strength=2, agility=4, intellect=8, vitality=4),
            26,
            18,
            16,
            [
                InventoryEntry(item_id="traveler_dagger", quantity=1),
                InventoryEntry(item_id="healing_potion", quantity=3),
            ],
        )
    
    def _find_start_location(self, world: WorldState) -> str:
        for location_id, location in world.locations.items():
            if location.location_type == LocationType.TOWN:
                return location_id
            
        return next(iter(world.locations.keys()))
    
    def _starting_weapon_id(self, player_class: PlayerClass) -> str:
        if player_class == PlayerClass.WARRIOR:
            return "rusty_sword"
        return "traveler_dagger"