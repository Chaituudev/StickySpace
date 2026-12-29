
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QFrame,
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

        self.setWindowTitle("StickySpace Organizer")
        self.setMinimumSize(520, 600)
        self.resize(600, 680)

        self.setup_ui()
        self.refresh_notes()

    # --------------------------------------------------
    # UI
    # --------------------------------------------------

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

            QLabel#count {
                font-size: 15px;
                font-weight: bold;
                color: #B7A6FF;
            }

            QListWidget {
                background-color: #222535;
                border: 1px solid #34384D;
                border-radius: 10px;
                padding: 7px;
                outline: none;
            }

            QListWidget::item {
                padding: 13px;
                margin: 3px;
                border-radius: 7px;
                background-color: #2A2E40;
            }

            QListWidget::item:selected {
                background-color: #51428B;
                color: white;
            }

            QListWidget::item:hover {
                background-color: #383C52;
            }

            QPushButton {
                background-color: #303449;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 10px 15px;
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

            QFrame#separator {
                background-color: #34384D;
                max-height: 1px;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 20)
        main_layout.setSpacing(15)

        # Header
        heading = QLabel("StickySpace")
        heading.setObjectName("heading")

        subtitle = QLabel("Your thoughts, always within reach.")
        subtitle.setObjectName("subtitle")

        main_layout.addWidget(heading)
        main_layout.addWidget(subtitle)

        # Note count
        self.count_label = QLabel("0 Notes Available")
        self.count_label.setObjectName("count")

        main_layout.addWidget(self.count_label)

        # Separator
        separator = QFrame()
        separator.setObjectName("separator")
        separator.setFrameShape(QFrame.Shape.HLine)

        main_layout.addWidget(separator)

        # List heading
        list_heading = QLabel("YOUR NOTES")
        list_heading.setStyleSheet("""
            font-size: 10px;
            font-weight: bold;
            color: #A0A4B8;
            letter-spacing: 1px;
        """)

        main_layout.addWidget(list_heading)

        # Notes list
        self.notes_list = QListWidget()
        self.notes_list.setSpacing(4)
        self.notes_list.itemDoubleClicked.connect(
            self.open_selected_note
        )

        main_layout.addWidget(self.notes_list, 1)

        # New note button
        self.new_button = QPushButton("+  Create New Note")
        self.new_button.setObjectName("newButton")
        self.new_button.clicked.connect(
            self.new_note_requested.emit
        )

        main_layout.addWidget(self.new_button)

        # Open and delete buttons
        action_layout = QHBoxLayout()
        action_layout.setSpacing(10)

        self.open_button = QPushButton("Open Note")
        self.open_button.clicked.connect(
            self.open_selected_note
        )

        self.delete_button = QPushButton("Delete Note")
        self.delete_button.setObjectName("deleteButton")
        self.delete_button.clicked.connect(
            self.delete_selected_note
        )

        action_layout.addWidget(self.open_button)
        action_layout.addWidget(self.delete_button)

        main_layout.addLayout(action_layout)

        # Desktop controls
        desktop_layout = QHBoxLayout()
        desktop_layout.setSpacing(10)

        self.show_all_button = QPushButton("Show All Desktop Notes")
        self.show_all_button.clicked.connect(
            self.show_all_requested.emit
        )

        self.hide_all_button = QPushButton("Hide All Notes")
        self.hide_all_button.clicked.connect(
            self.hide_all_requested.emit
        )

        desktop_layout.addWidget(self.show_all_button)
        desktop_layout.addWidget(self.hide_all_button)

        main_layout.addLayout(desktop_layout)

        # Footer
        footer = QLabel("StickySpace  •  Local storage")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("""
            color: #777D91;
            font-size: 9px;
            padding-top: 8px;
        """)

        main_layout.addWidget(footer)

    # --------------------------------------------------
    # Refresh notes
    # --------------------------------------------------

    def refresh_notes(self):
        self.notes_list.clear()

        notes = self.storage.get_all_notes()

        for note in notes:
            note_id = note["id"]
            title = note.get("title", "Untitled") or "Untitled"
            content = note.get("text", "").strip()

            desktop_status = (
                "On Desktop"
                if note.get("keep_on_desktop", False)
                else "Not on Desktop"
            )

            pin_status = (
                " • Always on Top"
                if note.get("always_on_top", False)
                else ""
            )

            if content:
                preview = content.replace("\n", " ")
                if len(preview) > 65:
                    preview = preview[:65] + "..."
            else:
                preview = "No content yet"

            display_text = (
                f"#{note_id:03d}   {title}\n"
                f"{preview}\n"
                f"{desktop_status}{pin_status}"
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

        count = len(notes)

        self.count_label.setText(
            f"{count} Note{'s' if count != 1 else ''} Available"
        )

    # --------------------------------------------------
    # Selected note
    # --------------------------------------------------

    def get_selected_note_id(self):
        item = self.notes_list.currentItem()

        if item is None:
            QMessageBox.information(
                self,
                "No Note Selected",
                "Please select a note first."
            )
            return None

        return item.data(Qt.ItemDataRole.UserRole)

    # --------------------------------------------------
    # Open note
    # --------------------------------------------------

    def open_selected_note(self, item=None):
        note_id = self.get_selected_note_id()

        if note_id is None:
            return

        self.open_note_requested.emit(note_id)

    # --------------------------------------------------
    # Delete note
    # --------------------------------------------------

    def delete_selected_note(self):
        note_id = self.get_selected_note_id()

        if note_id is None:
            return

        note = self.storage.get_note(note_id)

        if note is None:
            self.refresh_notes()
            return

        title = note.get("title", "Untitled") or "Untitled"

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

    # --------------------------------------------------
    # Window behaviour
    # --------------------------------------------------

    def showEvent(self, event):
        super().showEvent(event)
        self.refresh_notes()

    def closeEvent(self, event):
        event.ignore()
        self.hide()
