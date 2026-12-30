
import time

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QLabel,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QFrame,
    QLineEdit,
    QComboBox,
    QInputDialog,
    QMenu,
    QSizePolicy,
)


class OrganizerWindow(QWidget):

    new_note_requested = Signal()
    open_note_requested = Signal(int)
    delete_note_requested = Signal(int)
    show_all_requested = Signal()
    hide_all_requested = Signal()

    def __init__(self, storage, parent=None):
        super().__init__(parent)

        self.storage = storage
        self.selected_folder_id = 0

        self.setWindowTitle("StickySpace Organizer")
        self.setMinimumSize(800, 580)
        self.resize(1000, 700)

        self.setup_ui()
        self.refresh_all()

    # ==================================================
    # UI
    # ==================================================

    def setup_ui(self):

        self.setStyleSheet("""
            QWidget {
                background-color: #171923;
                color: #F2F2F2;
                font-family: Segoe UI;
                font-size: 10pt;
            }

            QLabel#heading {
                font-size: 25px;
                font-weight: bold;
                color: #FFFFFF;
            }

            QLabel#subtitle {
                color: #A0A4B8;
                font-size: 10pt;
            }

            QLabel#sectionTitle {
                color: #A0A4B8;
                font-size: 9pt;
                font-weight: bold;
            }

            QLabel#count {
                color: #B7A6FF;
                font-size: 13px;
                font-weight: bold;
            }

            QLabel#sidebarHeading {
                color: #FFFFFF;
                font-size: 12px;
                font-weight: bold;
            }

            QFrame#sidebar {
                background-color: #202334;
                border: 1px solid #34384D;
                border-radius: 10px;
            }

            QFrame#mainPanel {
                background-color: #171923;
                border: none;
            }

            QListWidget {
                background-color: transparent;
                border: none;
                outline: none;
                padding: 4px;
            }

            QListWidget::item {
                background-color: #2A2E40;
                border-radius: 8px;
                padding: 12px;
                margin: 4px;
            }

            QListWidget::item:selected {
                background-color: #51428B;
                color: white;
            }

            QListWidget::item:hover {
                background-color: #383C52;
            }

            QLineEdit {
                background-color: #25293A;
                color: white;
                border: 1px solid #383D54;
                border-radius: 7px;
                padding: 10px;
                selection-background-color: #7657D5;
            }

            QLineEdit:focus {
                border: 1px solid #896DE5;
            }

            QComboBox {
                background-color: #25293A;
                color: white;
                border: 1px solid #383D54;
                border-radius: 7px;
                padding: 8px;
            }

            QComboBox QAbstractItemView {
                background-color: #25293A;
                color: white;
                selection-background-color: #51428B;
                border: 1px solid #383D54;
            }

            QPushButton {
                background-color: #303449;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 9px 12px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #414760;
            }

            QPushButton#newButton {
                background-color: #7657D5;
            }

            QPushButton#newButton:hover {
                background-color: #896DE5;
            }

            QPushButton#deleteButton {
                background-color: #8B343F;
            }

            QPushButton#deleteButton:hover {
                background-color: #A84450;
            }

            QPushButton#smallButton {
                padding: 7px;
                font-size: 9pt;
            }

            QFrame#separator {
                background-color: #34384D;
                max-height: 1px;
            }

            QLabel#emptyLabel {
                color: #858BA1;
                font-size: 12px;
            }
        """)

        root = QHBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(15)

        # ==============================================
        # LEFT SIDEBAR
        # ==============================================

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(245)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(12, 16, 12, 12)
        sidebar_layout.setSpacing(12)

        sidebar_heading = QLabel("YOUR WORKSPACE")
        sidebar_heading.setObjectName("sidebarHeading")

        sidebar_layout.addWidget(sidebar_heading)

        folder_label = QLabel("FOLDERS")
        folder_label.setObjectName("sectionTitle")

        sidebar_layout.addWidget(folder_label)

        self.folders_list = QListWidget()
        self.folders_list.setSpacing(3)

        self.folders_list.currentItemChanged.connect(
            self.on_folder_selected
        )

        sidebar_layout.addWidget(self.folders_list, 1)

        # Folder controls

        self.create_folder_button = QPushButton("+ New Folder")
        self.create_folder_button.setObjectName("newButton")

        self.create_folder_button.clicked.connect(
            self.create_folder
        )

        sidebar_layout.addWidget(self.create_folder_button)

        folder_actions = QHBoxLayout()
        folder_actions.setSpacing(6)

        self.rename_folder_button = QPushButton("Rename")
        self.rename_folder_button.setObjectName("smallButton")

        self.rename_folder_button.clicked.connect(
            self.rename_folder
        )

        self.delete_folder_button = QPushButton("Delete")
        self.delete_folder_button.setObjectName("smallButton")

        self.delete_folder_button.clicked.connect(
            self.delete_folder
        )

        folder_actions.addWidget(self.rename_folder_button)
        folder_actions.addWidget(self.delete_folder_button)

        sidebar_layout.addLayout(folder_actions)

        root.addWidget(sidebar)

        # ==============================================
        # MAIN PANEL
        # ==============================================

        main_panel = QFrame()
        main_panel.setObjectName("mainPanel")

        main_layout = QVBoxLayout(main_panel)
        main_layout.setContentsMargins(5, 2, 5, 2)
        main_layout.setSpacing(12)

        # Header

        heading = QLabel("StickySpace")
        heading.setObjectName("heading")

        subtitle = QLabel(
            "Your thoughts, always within reach."
        )
        subtitle.setObjectName("subtitle")

        main_layout.addWidget(heading)
        main_layout.addWidget(subtitle)

        # Count

        self.count_label = QLabel("0 Notes")
        self.count_label.setObjectName("count")

        main_layout.addWidget(self.count_label)

        # Search and sorting

        toolbar = QHBoxLayout()
        toolbar.setSpacing(10)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Search notes by title or content..."
        )

        self.search_input.textChanged.connect(
            self.refresh_notes
        )

        toolbar.addWidget(self.search_input, 1)

        self.sort_combo = QComboBox()

        self.sort_combo.addItems([
            "Recently Updated",
            "Recently Created",
            "Oldest First",
            "Title A-Z",
            "Title Z-A",
            "ID: Low to High",
            "ID: High to Low",
        ])

        self.sort_combo.currentIndexChanged.connect(
            self.refresh_notes
        )

        self.sort_combo.setMinimumWidth(160)

        toolbar.addWidget(self.sort_combo)

        main_layout.addLayout(toolbar)

        # Notes heading

        list_header = QHBoxLayout()

        list_heading = QLabel("YOUR NOTES")
        list_heading.setObjectName("sectionTitle")

        self.result_label = QLabel("")
        self.result_label.setStyleSheet(
            "color: #858BA1; font-size: 9pt;"
        )

        list_header.addWidget(list_heading)
        list_header.addStretch()
        list_header.addWidget(self.result_label)

        main_layout.addLayout(list_header)

        # Notes list

        self.notes_list = QListWidget()
        self.notes_list.setSpacing(4)

        self.notes_list.itemDoubleClicked.connect(
            self.open_selected_note
        )

        self.notes_list.setContextMenuPolicy(
            Qt.ContextMenuPolicy.CustomContextMenu
        )

        self.notes_list.customContextMenuRequested.connect(
            self.show_note_context_menu
        )

        main_layout.addWidget(self.notes_list, 1)

        # Empty state

        self.empty_label = QLabel(
            "No notes found.\nCreate a note or try another search."
        )

        self.empty_label.setObjectName("emptyLabel")
        self.empty_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.empty_label.hide()

        main_layout.addWidget(self.empty_label)

        # Create note

        self.new_button = QPushButton(
            "+  Create New Note"
        )

        self.new_button.setObjectName("newButton")

        self.new_button.clicked.connect(
            self.new_note_requested.emit
        )

        main_layout.addWidget(self.new_button)

        # Note actions

        action_layout = QHBoxLayout()
        action_layout.setSpacing(8)

        self.open_button = QPushButton("Open Note")

        self.open_button.clicked.connect(
            self.open_selected_note
        )

        self.move_button = QPushButton("Move to Folder")

        self.move_button.clicked.connect(
            self.move_selected_note
        )

        self.delete_button = QPushButton("Delete Note")
        self.delete_button.setObjectName("deleteButton")

        self.delete_button.clicked.connect(
            self.delete_selected_note
        )

        action_layout.addWidget(self.open_button)
        action_layout.addWidget(self.move_button)
        action_layout.addWidget(self.delete_button)

        main_layout.addLayout(action_layout)

        # Desktop actions

        desktop_layout = QHBoxLayout()
        desktop_layout.setSpacing(8)

        self.show_all_button = QPushButton(
            "Show All Desktop Notes"
        )

        self.show_all_button.clicked.connect(
            self.show_all_requested.emit
        )

        self.hide_all_button = QPushButton(
            "Hide All Notes"
        )

        self.hide_all_button.clicked.connect(
            self.hide_all_requested.emit
        )

        desktop_layout.addWidget(self.show_all_button)
        desktop_layout.addWidget(self.hide_all_button)

        main_layout.addLayout(desktop_layout)

        # Footer

        footer = QLabel(
            "StickySpace  •  Local storage"
        )

        footer.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        footer.setStyleSheet("""
            color: #777D91;
            font-size: 9px;
            padding-top: 5px;
        """)

        main_layout.addWidget(footer)

        root.addWidget(main_panel, 1)

    # ==================================================
    # REFRESH EVERYTHING
    # ==================================================

    def refresh_all(self):

        current_folder = self.selected_folder_id

        self.refresh_folders()
        self.select_folder(current_folder)
        self.refresh_notes()

    # ==================================================
    # FOLDER MANAGEMENT
    # ==================================================

    def refresh_folders(self):

        current_id = self.selected_folder_id

        self.folders_list.blockSignals(True)
        self.folders_list.clear()

        all_notes = QListWidgetItem(
            f"  All Notes     ({self.storage.count_notes()})"
        )

        all_notes.setData(
            Qt.ItemDataRole.UserRole,
            0
        )

        self.folders_list.addItem(all_notes)

        folders = self.storage.get_all_folders()

        for folder in folders:

            folder_id = folder["id"]
            name = folder["name"]

            count = self.storage.count_folder_notes(
                folder_id
            )

            item = QListWidgetItem(
                f"  📁 {name}     ({count})"
            )

            item.setData(
                Qt.ItemDataRole.UserRole,
                folder_id
            )

            self.folders_list.addItem(item)

        self.folders_list.blockSignals(False)

        self.select_folder(current_id)

    def select_folder(self, folder_id):

        for index in range(self.folders_list.count()):

            item = self.folders_list.item(index)

            if item.data(Qt.ItemDataRole.UserRole) == folder_id:

                self.folders_list.setCurrentItem(item)
                self.selected_folder_id = folder_id
                return

        self.selected_folder_id = 0

        if self.folders_list.count():
            self.folders_list.setCurrentRow(0)

    def on_folder_selected(self, current, previous):

        if current is None:
            return

        folder_id = current.data(
            Qt.ItemDataRole.UserRole
        )

        self.selected_folder_id = folder_id

        self.refresh_notes()

    def create_folder(self):

        name, accepted = QInputDialog.getText(
            self,
            "Create Folder",
            "Enter folder name:"
        )

        if not accepted:
            return

        name = name.strip()

        if not name:
            return

        folder = self.storage.create_folder(name)

        if folder is None:

            QMessageBox.warning(
                self,
                "Folder Not Created",
                "This folder name is invalid or already exists."
            )

            return

        self.selected_folder_id = folder["id"]

        self.refresh_all()

    def rename_folder(self):

        folder_id = self.selected_folder_id

        if folder_id in (0, 1):

            QMessageBox.information(
                self,
                "Cannot Rename",
                "The All Notes and Unfiled folders cannot be renamed."
            )

            return

        folder = self.storage.get_folder(folder_id)

        if folder is None:
            self.refresh_all()
            return

        new_name, accepted = QInputDialog.getText(
            self,
            "Rename Folder",
            "New folder name:",
            text=folder["name"]
        )

        if not accepted:
            return

        if not self.storage.rename_folder(
            folder_id,
            new_name
        ):

            QMessageBox.warning(
                self,
                "Rename Failed",
                "The folder name is invalid or already exists."
            )

            return

        self.refresh_all()

    def delete_folder(self):

        folder_id = self.selected_folder_id

        if folder_id in (0, 1):

            QMessageBox.information(
                self,
                "Cannot Delete",
                "The All Notes and Unfiled folders cannot be deleted."
            )

            return

        folder = self.storage.get_folder(folder_id)

        if folder is None:
            self.refresh_all()
            return

        answer = QMessageBox.question(
            self,
            "Delete Folder",
            (
                f"Delete folder '{folder['name']}'?\n\n"
                "Its notes will be moved to Unfiled.\n"
                "Your notes will NOT be deleted."
            ),
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer == QMessageBox.StandardButton.Yes:

            self.storage.delete_folder(folder_id)

            self.selected_folder_id = 1

            self.refresh_all()

    # ==================================================
    # NOTE MANAGEMENT
    # ==================================================

    def get_visible_notes(self):

        if self.selected_folder_id == 0:
            notes = self.storage.get_all_notes()
        else:
            notes = self.storage.get_notes_by_folder(
                self.selected_folder_id
            )

        search = self.search_input.text().strip().casefold()

        if search:

            notes = [
                note
                for note in notes
                if (
                    search in str(
                        note.get("title", "")
                    ).casefold()
                    or
                    search in str(
                        note.get("text", "")
                    ).casefold()
                )
            ]

        sort_mode = self.sort_combo.currentText()

        if sort_mode == "Recently Updated":
            notes.sort(
                key=lambda n: n.get("updated_at", 0),
                reverse=True
            )

        elif sort_mode == "Recently Created":
            notes.sort(
                key=lambda n: n.get("created_at", 0),
                reverse=True
            )

        elif sort_mode == "Oldest First":
            notes.sort(
                key=lambda n: n.get("created_at", 0)
            )

        elif sort_mode == "Title A-Z":
            notes.sort(
                key=lambda n: str(
                    n.get("title", "Untitled")
                ).casefold()
            )

        elif sort_mode == "Title Z-A":
            notes.sort(
                key=lambda n: str(
                    n.get("title", "Untitled")
                ).casefold(),
                reverse=True
            )

        elif sort_mode == "ID: Low to High":
            notes.sort(
                key=lambda n: n["id"]
            )

        elif sort_mode == "ID: High to Low":
            notes.sort(
                key=lambda n: n["id"],
                reverse=True
            )

        return notes

    def refresh_notes(self, *args):

        selected_id = self.get_selected_note_id(
            show_message=False
        )

        self.notes_list.clear()

        notes = self.get_visible_notes()

        for note in notes:

            note_id = note["id"]

            title = (
                note.get("title", "Untitled")
                or "Untitled"
            )

            content = str(
                note.get("text", "")
            ).strip()

            desktop_status = (
                "On Desktop"
                if note.get("keep_on_desktop", False)
                else "Not on Desktop"
            )

            pin_status = (
                "  •  Always on Top"
                if note.get("always_on_top", False)
                else ""
            )

            if content:

                preview = " ".join(
                    content.split()
                )

                if len(preview) > 100:
                    preview = preview[:100] + "..."

            else:
                preview = "No content yet"

            folder = self.storage.get_folder(
                note.get("folder_id", 1)
            )

            folder_name = (
                folder["name"]
                if folder
                else "Unfiled"
            )

            updated_at = note.get("updated_at", 0)

            if updated_at:
                date_text = time.strftime(
                    "%d %b %Y, %I:%M %p",
                    time.localtime(updated_at)
                )
            else:
                date_text = "Previously created"

            display_text = (
                f"#{note_id:03d}   {title}\n"
                f"{preview}\n"
                f"📁 {folder_name}  •  "
                f"{desktop_status}{pin_status}\n"
                f"Last updated: {date_text}"
            )

            item = QListWidgetItem(display_text)

            item.setData(
                Qt.ItemDataRole.UserRole,
                note_id
            )

            item.setSizeHint(
                item.sizeHint().expandedTo(
                    item.sizeHint()
                )
            )

            self.notes_list.addItem(item)

            if note_id == selected_id:
                self.notes_list.setCurrentItem(item)

        total = len(notes)

        self.count_label.setText(
            f"{total} Note{'s' if total != 1 else ''}"
        )

        self.result_label.setText(
            f"{total} result{'s' if total != 1 else ''}"
        )

        self.empty_label.setVisible(total == 0)
        self.notes_list.setVisible(total > 0)

        self.refresh_folder_counts()

    def refresh_folder_counts(self):

        current_id = self.selected_folder_id

        self.folders_list.blockSignals(True)

        for index in range(self.folders_list.count()):

            item = self.folders_list.item(index)

            folder_id = item.data(
                Qt.ItemDataRole.UserRole
            )

            if folder_id == 0:

                item.setText(
                    f"  All Notes     ({self.storage.count_notes()})"
                )

            else:

                folder = self.storage.get_folder(folder_id)

                if folder:

                    count = self.storage.count_folder_notes(
                        folder_id
                    )

                    item.setText(
                        f"  📁 {folder['name']}     ({count})"
                    )

        self.folders_list.blockSignals(False)

    # ==================================================
    # SELECTED NOTE
    # ==================================================

    def get_selected_note_id(self, show_message=True):

        item = self.notes_list.currentItem()

        if item is None:

            if show_message:

                QMessageBox.information(
                    self,
                    "No Note Selected",
                    "Please select a note first."
                )

            return None

        return item.data(
            Qt.ItemDataRole.UserRole
        )

    # ==================================================
    # OPEN NOTE
    # ==================================================

    def open_selected_note(self, item=None):

        note_id = self.get_selected_note_id()

        if note_id is None:
            return

        self.open_note_requested.emit(note_id)

    # ==================================================
    # DELETE NOTE
    # ==================================================

    def delete_selected_note(self):

        note_id = self.get_selected_note_id()

        if note_id is None:
            return

        note = self.storage.get_note(note_id)

        if note is None:
            self.refresh_all()
            return

        title = (
            note.get("title", "Untitled")
            or "Untitled"
        )

        answer = QMessageBox.question(
            self,
            "Delete Note",
            (
                f"Are you sure you want to permanently delete "
                f"#{note_id:03d} - {title}?\n\n"
                "This action cannot be undone."
            ),
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if answer == QMessageBox.StandardButton.Yes:
            self.delete_note_requested.emit(note_id)

    # ==================================================
    # MOVE NOTE
    # ==================================================

    def move_selected_note(self):

        note_id = self.get_selected_note_id()

        if note_id is None:
            return

        folders = self.storage.get_all_folders()

        folder_names = [
            folder["name"]
            for folder in folders
        ]

        selected_note = self.storage.get_note(note_id)

        if selected_note is None:
            return

        current_folder_id = selected_note.get(
            "folder_id",
            1
        )

        current_folder = self.storage.get_folder(
            current_folder_id
        )

        current_name = (
            current_folder["name"]
            if current_folder
            else "Unfiled"
        )

        folder_name, accepted = QInputDialog.getItem(
            self,
            "Move Note",
            "Choose destination folder:",
            folder_names,
            max(
                0,
                folder_names.index(current_name)
                if current_name in folder_names
                else 0
            ),
            False
        )

        if not accepted:
            return

        destination = next(
            (
                folder
                for folder in folders
                if folder["name"] == folder_name
            ),
            None
        )

        if destination is None:
            return

        self.storage.move_note(
            note_id,
            destination["id"]
        )

        self.refresh_all()

    # ==================================================
    # CONTEXT MENU
    # ==================================================

    def show_note_context_menu(self, position):

        item = self.notes_list.itemAt(position)

        if item is None:
            return

        self.notes_list.setCurrentItem(item)

        menu = QMenu(self)

        open_action = QAction("Open Note", self)
        open_action.triggered.connect(
            self.open_selected_note
        )

        move_action = QAction("Move to Folder", self)
        move_action.triggered.connect(
            self.move_selected_note
        )

        delete_action = QAction("Delete Note", self)
        delete_action.triggered.connect(
            self.delete_selected_note
        )

        menu.addAction(open_action)
        menu.addAction(move_action)
        menu.addSeparator()
        menu.addAction(delete_action)

        menu.exec(
            self.notes_list.mapToGlobal(position)
        )

    # ==================================================
    # WINDOW BEHAVIOUR
    # ==================================================

    def showEvent(self, event):

        super().showEvent(event)
        self.refresh_all()

    def closeEvent(self, event):

        event.ignore()
        self.hide()
