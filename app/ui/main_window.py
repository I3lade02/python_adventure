from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.core.game_engine import GameEngine
from app.models.enums import EventType, PlayerClass


class NewGameDialog(QDialog):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWindowTitle("New Adventure")
        self.setModal(True)
        self.resize(320, 140)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter hero name")
        self.name_input.setText("Edrin")

        self.class_combo = QComboBox()
        for player_class in PlayerClass:
            self.class_combo.addItem(player_class.value.title(), player_class)

        form = QFormLayout()
        form.addRow("Name:", self.name_input)
        form.addRow("Class:", self.class_combo)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout()
        layout.addLayout(form)
        layout.addWidget(buttons)
        self.setLayout(layout)

    def get_values(self) -> tuple[str, PlayerClass]:
        name = self.name_input.text().strip() or "Edrin"
        raw_value = self.class_combo.currentData(Qt.ItemDataRole.UserRole)

        if isinstance(raw_value, PlayerClass):
            player_class = raw_value
        else:
            player_class = PlayerClass(str(raw_value))

        return name, player_class


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.engine = GameEngine()

        self.setWindowTitle("Procedural Dungeon Master")
        self.resize(1400, 850)

        self._build_ui()
        self._connect_signals()
        self._apply_styles()

        self._set_game_controls_enabled(False)

    # ---------- UI BUILD ----------

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout()
        central.setLayout(root)

        root.addWidget(self._build_top_bar())

        middle = QHBoxLayout()
        root.addLayout(middle, stretch=1)

        middle.addWidget(self._build_left_panel(), stretch=2)
        middle.addWidget(self._build_center_panel(), stretch=5)
        middle.addWidget(self._build_right_panel(), stretch=3)

        root.addWidget(self._build_bottom_panel())

    def _build_top_bar(self) -> QWidget:
        box = QGroupBox("Adventurer")
        layout = QGridLayout()
        box.setLayout(layout)

        self.player_name_label = QLabel("Name: -")
        self.player_class_label = QLabel("Class: -")
        self.player_hp_label = QLabel("HP: -")
        self.player_resource_label = QLabel("Resource: -")
        self.player_gold_label = QLabel("Gold: -")
        self.location_label = QLabel("Location: -")
        self.region_label = QLabel("Region: -")

        layout.addWidget(self.player_name_label, 0, 0)
        layout.addWidget(self.player_class_label, 0, 1)
        layout.addWidget(self.player_hp_label, 0, 2)
        layout.addWidget(self.player_resource_label, 0, 3)
        layout.addWidget(self.player_gold_label, 1, 0)
        layout.addWidget(self.location_label, 1, 1)
        layout.addWidget(self.region_label, 1, 2)

        return box

    def _build_left_panel(self) -> QWidget:
        box = QGroupBox("Travel")
        layout = QVBoxLayout()
        box.setLayout(layout)

        self.neighbor_list = QListWidget()
        self.travel_button = QPushButton("Travel to Selected Location")
        self.trigger_event_button = QPushButton("Trigger Location Event")

        layout.addWidget(QLabel("Reachable locations:"))
        layout.addWidget(self.neighbor_list, stretch=1)
        layout.addWidget(self.travel_button)
        layout.addWidget(self.trigger_event_button)

        return box

    def _build_center_panel(self) -> QWidget:
        box = QGroupBox("Narrative Log")
        layout = QVBoxLayout()
        box.setLayout(layout)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)

        layout.addWidget(self.log_text)

        return box

    def _build_right_panel(self) -> QWidget:
        self.tabs = QTabWidget()

        self.quest_list = QListWidget()
        self.inventory_list = QListWidget()
        self.character_sheet = QTextEdit()
        self.character_sheet.setReadOnly(True)

        self.tabs.addTab(self.quest_list, "Quests")
        self.tabs.addTab(self.inventory_list, "Inventory")
        self.tabs.addTab(self.character_sheet, "Character")

        return self.tabs

    def _build_bottom_panel(self) -> QWidget:
        box = QGroupBox("Actions")
        layout = QHBoxLayout()
        box.setLayout(layout)

        self.new_game_button = QPushButton("New Game")
        self.save_button = QPushButton("Save")
        self.load_button = QPushButton("Load")

        self.attack_button = QPushButton("Attack")
        self.defend_button = QPushButton("Defend")
        self.use_potion_button = QPushButton("Use Potion")
        self.flee_button = QPushButton("Flee")

        layout.addWidget(self.new_game_button)
        layout.addWidget(self.save_button)
        layout.addWidget(self.load_button)
        layout.addStretch(1)
        layout.addWidget(self.attack_button)
        layout.addWidget(self.defend_button)
        layout.addWidget(self.use_potion_button)
        layout.addWidget(self.flee_button)

        return box

    def _connect_signals(self) -> None:
        self.new_game_button.clicked.connect(self.on_new_game)
        self.save_button.clicked.connect(self.on_save)
        self.load_button.clicked.connect(self.on_load)
        self.travel_button.clicked.connect(self.on_travel)
        self.trigger_event_button.clicked.connect(self.on_trigger_event)

        self.attack_button.clicked.connect(self.on_attack)
        self.defend_button.clicked.connect(self.on_defend)
        self.use_potion_button.clicked.connect(self.on_use_potion)
        self.flee_button.clicked.connect(self.on_flee)

    def _apply_styles(self) -> None:
        self.setStyleSheet(
            """
            QWidget {
                background-color: #1b1d22;
                color: #e6e1d9;
                font-size: 14px;
            }
            QMainWindow {
                background-color: #1b1d22;
            }
            QGroupBox {
                border: 1px solid #3b4048;
                border-radius: 8px;
                margin-top: 8px;
                padding-top: 10px;
                font-weight: bold;
                background-color: #23262d;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 4px;
            }
            QPushButton {
                background-color: #3b4657;
                border: 1px solid #556175;
                border-radius: 6px;
                padding: 8px 12px;
            }
            QPushButton:hover {
                background-color: #4a5669;
            }
            QPushButton:disabled {
                background-color: #2a2d33;
                color: #7a7f88;
                border: 1px solid #3a3d42;
            }
            QTextEdit, QListWidget, QLineEdit, QComboBox {
                background-color: #14161a;
                border: 1px solid #3b4048;
                border-radius: 6px;
                padding: 6px;
            }
            QTabWidget::pane {
                border: 1px solid #3b4048;
                background: #23262d;
            }
            QTabBar::tab {
                background: #2c313a;
                padding: 8px 14px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background: #3b4657;
            }
            """
        )

    # ---------- GAME FLOW ----------

    def on_new_game(self) -> None:
        dialog = NewGameDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        name, player_class = dialog.get_values()
        self.engine.new_game(name, player_class)
        self._set_game_controls_enabled(True)
        self.refresh_ui()

    def on_save(self) -> None:
        try:
            self.engine.save_game("slot_1")
            self.refresh_ui()
        except RuntimeError as exc:
            self._show_error(str(exc))

    def on_load(self) -> None:
        saves = self.engine.list_saves()
        if "slot_1" not in saves:
            QMessageBox.information(self, "Load", "No save named 'slot_1' was found.")
            return

        self.engine.load_game("slot_1")
        self._set_game_controls_enabled(True)
        self.refresh_ui()

    def on_travel(self) -> None:
        item = self.neighbor_list.currentItem()
        if item is None:
            QMessageBox.information(self, "Travel", "Select a destination first.")
            return

        location_id = item.data(Qt.ItemDataRole.UserRole)
        self.engine.travel_to(location_id)
        self.refresh_ui()

    def on_trigger_event(self) -> None:
        encounter = self.engine.trigger_location_event()
        self.refresh_ui()

        if encounter is None:
            return

        if encounter.event_type != EventType.COMBAT and encounter.choices:
            first_choice = encounter.choices[0]
            reply = QMessageBox.question(
                self,
                encounter.title,
                f"{encounter.description}\n\nChoose '{first_choice}' automatically?",
            )
            if reply == QMessageBox.StandardButton.Yes:
                self.engine.resolve_noncombat_choice(first_choice)
                self.refresh_ui()

    def on_attack(self) -> None:
        self.engine.combat_player_attack()
        self.refresh_ui()

    def on_defend(self) -> None:
        self.engine.combat_player_defend()
        self.refresh_ui()

    def on_use_potion(self) -> None:
        self.engine.combat_player_use_item("healing_potion")
        self.refresh_ui()

    def on_flee(self) -> None:
        self.engine.combat_player_flee()
        self.refresh_ui()

    # ---------- RENDER ----------

    def refresh_ui(self) -> None:
        try:
            snapshot = self.engine.get_snapshot()
        except RuntimeError:
            return

        player = snapshot.player
        world = snapshot.world

        self.player_name_label.setText(f"Name: {player.name}")

        player_class_text = (
            player.player_class.value
            if isinstance(player.player_class, PlayerClass)
            else str(player.player_class)
        )
        self.player_class_label.setText(f"Class: {player_class_text.title()}")

        self.player_hp_label.setText(f"HP: {player.hp}/{player.max_hp}")
        self.player_resource_label.setText(
            f"Resource: {player.resource}/{player.max_resource}"
        )
        self.player_gold_label.setText(f"Gold: {player.gold}")
        self.location_label.setText(f"Location: {snapshot.current_location_name}")
        self.region_label.setText(f"Region: {world.region_name}")

        self._refresh_neighbors()
        self._refresh_log(snapshot.narrative_log)
        self._refresh_quests()
        self._refresh_inventory()
        self._refresh_character_sheet()
        self._refresh_combat_buttons()

    def _refresh_neighbors(self) -> None:
        self.neighbor_list.clear()
        for location_id, location_name in self.engine.get_neighbor_locations():
            item = QListWidgetItem(location_name)
            item.setData(Qt.ItemDataRole.UserRole, location_id)
            self.neighbor_list.addItem(item)

    def _refresh_log(self, lines: list[str]) -> None:
        self.log_text.setPlainText("\n".join(lines))
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def _refresh_quests(self) -> None:
        self.quest_list.clear()
        snapshot = self.engine.get_snapshot()

        for quest in snapshot.world.active_quests.values():
            text = (
                f"{quest.title}\n"
                f"State: {quest.state.value}\n"
                f"Target: {quest.target_id}\n"
                f"Reward: {quest.reward_gold} gold"
            )
            self.quest_list.addItem(text)

    def _refresh_inventory(self) -> None:
        self.inventory_list.clear()
        snapshot = self.engine.get_snapshot()

        for entry in snapshot.player.inventory:
            item = self.engine.items.get(entry.item_id)
            if item is None:
                label = f"{entry.item_id} x{entry.quantity}"
            else:
                label = f"{item.name} x{entry.quantity}"
            self.inventory_list.addItem(label)

    def _refresh_character_sheet(self) -> None:
        snapshot = self.engine.get_snapshot()
        player = snapshot.player

        stats = player.stats
        lines = [
            f"Name: {player.name}",
            f"Class: {(player.player_class.value if isinstance(player.player_class, PlayerClass) else str(player.player_class)).title()}",
            "",
            "Stats",
            f"  Strength: {stats.strength}",
            f"  Agility: {stats.agility}",
            f"  Intellect: {stats.intellect}",
            f"  Vitality: {stats.vitality}",
            "",
            f"HP: {player.hp}/{player.max_hp}",
            f"Resource: {player.resource}/{player.max_resource}",
            f"Gold: {player.gold}",
            f"Weapon: {player.equipped_weapon_id or '-'}",
            f"Armor: {player.equipped_armor_id or '-'}",
            "",
            "Discovered Locations",
        ]

        for location_id in sorted(player.discovered_locations):
            location = snapshot.world.locations.get(location_id)
            lines.append(f"  - {location.name if location else location_id}")

        self.character_sheet.setPlainText("\n".join(lines))

    def _refresh_combat_buttons(self) -> None:
        in_combat = self.engine.combat_state is not None
        self.attack_button.setEnabled(in_combat)
        self.defend_button.setEnabled(in_combat)
        self.use_potion_button.setEnabled(in_combat)
        self.flee_button.setEnabled(in_combat)

        self.travel_button.setEnabled(not in_combat)
        self.trigger_event_button.setEnabled(not in_combat)

    def _set_game_controls_enabled(self, enabled: bool) -> None:
        self.save_button.setEnabled(enabled)
        self.load_button.setEnabled(True)
        self.travel_button.setEnabled(enabled)
        self.trigger_event_button.setEnabled(enabled)
        self.tabs.setEnabled(enabled)

        self.attack_button.setEnabled(False)
        self.defend_button.setEnabled(False)
        self.use_potion_button.setEnabled(False)
        self.flee_button.setEnabled(False)

    def _show_error(self, message: str) -> None:
        QMessageBox.critical(self, "Error", message)