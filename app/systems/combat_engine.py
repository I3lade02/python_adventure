from __future__ import annotations

import random
from dataclasses import dataclass, field

from app.models.entities import Enemy, Item, Player

@dataclass(slots=True)
class CombatState:
    player: Player
    enemy: Enemy
    is_over: bool = False
    winner: str | None = None
    log: list[str] = field(default_factory=list)
    
class CombatEngine:
    def __init__(self, items: dict[str, Item]) -> None:
        self.items = items
        
    def start_combat(self, player: Player, enemy: Enemy) -> CombatState:
        state = CombatState(player=player, enemy=enemy)
        state.log.append(f"Combat begin against {enemy.name}")
        return state
    
    def player_attack(self, state: CombatState) -> None:
        if state.is_over:
            return

        player = state.player
        enemy = state.enemy
        
        damage = self._calculate_player_damage(player, enemy)
        enemy.hp = max(0, enemy.hp - damage)
        state.log.append(f"You strike {enemy.name} for {damage} damage")
        
        player.is_defending = False
        
        if enemy.hp <= 0:
            self._handle_victory(state)
            return 
        
        self.enemy_turn(state)
        
    def player_defend(self, state: CombatState) -> None:
        if state.is_over:
            return
        
        state.player.is_defending = True
        state.log.append("You brace yourself and prepare for the next blow")
        self.enemy_turn(state)
        
    def player_use_item(self, state: CombatState, item_id: str) -> bool:
        if state.is_over:
            return False
        
        player = state.player
        inventory_entry = next(
            (entry for entry in player.inventory if entry.item_id == item_id and entry.quantity > 0),
            None,
        )
        if inventory_entry is None:
            state.log.append("You do not have that item")
            return False
        
        item = self.items.get(item_id)
        if item is None:
            state.log.append("That item could not be found")
            return False
        
        if item.heal_amount <= 0:
            state.log.append(f"{item.name} cannot be used right now")
            return False
        
        old_hp = player.hp
        player.hp = min(player.max_hp, player.hp + item.heal_amount)
        healed = player.hp - old_hp
        inventory_entry.quantity -= 1
        
        state.log.append(f"You use {item.name} and recover {healed} HP")
        player.is_defending = False
        
        self.enemy_turn(state)
        return True
    
    def player_flee(self, state: CombatState) -> bool:
        if state.is_over:
            return False
        
        player = state.player
        enemy = state.enemy
        
        flee_chance = 0.35 + (player.stats.agility * 0.03)
        flee_chance = min(flee_chance, 0.8)
        
        if random.random() < flee_chance:
            state.is_over = True
            state.winner = "fled"
            state.log.append("You escape from the battle")
            return True
        
        state.log.append("You fail to escape")
        player.is_defending = False
        self.enemy_turn(state)
        return False
    
    def enemy_turn(self, state: CombatState) -> None:
        if state.is_over:
            return
        
        player = state.player
        enemy = state.enemy
        
        action = self._choose_enemy_action(enemy)
        
        if action == "defend":
            enemy.is_defending = True
            state.log.append(f"{enemy.name} takes a defensive stance")
            return
        
        damage = self._calculate_enemy_damage(enemy, player)
        player.hp = max(0, player.hp - damage)
        state.log.append(f"{enemy.name} hits you for {damage} damage")
        
        enemy.is_defending = False
        
        if player.hp <= 0:
            state.is_over = True
            state.winner = "enemy"
            state.log.append("You are defeated")
            return 
        
    def _choose_enemy_action(self, enemy: Enemy) -> str:
        if enemy.behavior == "aggressive":
            return random.choices(
                ["attack", "defend"],
                weights=[85, 15],
                k=1,
            )[0]
            
        if enemy.behavior == "cunning":
            return random.choices(
                ["attack", "defend"],
                weights=[65, 35],
                k=1,
            )[0]
            
        return random.choices(
            ["attack", "defend"],
            weights=[75, 25],
            k=1
        )[0]
        
    def _calculate_player_damage(self, player: Player, enemy: Enemy) -> int:
        weapon_power = 0
        if player.equipped_weapon_id and player.equipped_weapon_id in self.items:
            weapon_power = self.items[player.equipped_weapon_id].power
            
        base_damage = player.stats.strength + weapon_power
        roll = random.randint(0, 3)
        mitigation = enemy.defense
        
        if enemy.is_defending:
            mitigation += 2
            
        damage = max(1, base_damage + roll - mitigation)
        return damage
    
    def _calculate_enemy_damage(self, enemy: Enemy, player: Player) -> int:
        armor_power = 0
        if player.equipped_armor_id and player.equipped_armor_id in self.items:
            armor_power = self.items[player.equipped_armor_id].power
            
        base_damage = enemy.attack
        roll = random.randint(0, 2)
        mitigation = armor_power + (player.stats.vitality // 3)
        
        if player.is_defending:
            mitigation += 3
            
        damage = max(1, base_damage + roll - mitigation)
        return damage
    
    def _handle_victory(self, state: CombatState) -> None:
        enemy = state.enemy
        player = state.player
        
        player.gold += enemy.reward_gold
        state.is_over = True
        state.winner = "player"
        state.log.append(f"You defeat {enemy.name} and gain {enemy.reward_gold} gold")
        
            