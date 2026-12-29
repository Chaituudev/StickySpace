
import sys
import ctypes
from ctypes import wintypes

from PySide6.QtCore import Qt, QTimer, Signal, QPoint
from PySide6.QtGui import QColor, QAction
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QTextEdit,
    QPushButton,
    QMenu,
    QSizeGrip,
)


class StickyNoteWindow(QWidget):
    note_changed = Signal(int)
    note_hidden = Signal(int)

    COLORS = {
        "Yellow": "#FFF1A8",
        "Blue": "#B9E3FF",
        "Green": "#C8F5C0",
        "Pink": "#FFC9DE",
        "Purple": "#DDC8FF",
        "Orange": "#FFD2A6",
        "White": "#F5F5F5",
    }

    def __init__(self, note_id, storage, parent=None):
        super().__init__(parent)

        self.note_id = note_id
        self.storage = storage

        self.note_data = self.storage.get_note(self.note_id)

        if self.note_data is None:
            raise ValueError(f"Note with ID {self.note_id} does not exist.")

        self._drag_position = None
        self._loading = True
        self._applying_topmost = False

        self.setWindowFlags(
            Qt.WindowType.Tool |
            Qt.WindowType.FramelessWindowHint
        )

        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)

        self.setMinimumSize(250, 220)

        self.save_timer = QTimer(self)
        self.save_timer.setSingleShot(True)
        self.save_timer.setInterval(400)
        self.save_timer.timeout.connect(self.save_note)

        self.setup_ui()
        self.load_note_data()

        self._loading = False

    # --------------------------------------------------
    # UI
    # --------------------------------------------------

    def setup_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # Toolbar
        self.toolbar = QWidget()
        self.toolbar.setFixedHeight(42)

        toolbar_layout = QHBoxLayout(self.toolbar)
        toolbar_layout.setContentsMargins(10, 5, 7, 5)
        toolbar_layout.setSpacing(5)

        self.id_label = QLabel(f"#{self.note_id:03d}")
        self.id_label.setFixedWidth(38)

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Untitled")
        self.title_input.setMaxLength(100)
        self.title_input.setFrame(False)

        self.color_button = QPushButton("●")
        self.color_button.setFixedSize(27, 27)
        self.color_button.setToolTip("Change note color")
        self.color_button.clicked.connect(self.show_color_menu)

        self.desktop_button = QPushButton("D")
        self.desktop_button.setFixedSize(27, 27)
        self.desktop_button.setCheckable(True)
        self.desktop_button.setToolTip("Keep on Desktop")
        self.desktop_button.toggled.connect(self.on_desktop_toggled)

        self.pin_button = QPushButton("P")
        self.pin_button.setFixedSize(27, 27)
        self.pin_button.setCheckable(True)
        self.pin_button.setToolTip("Always on Top")
        self.pin_button.toggled.connect(self.on_pin_toggled)

        self.close_button = QPushButton("×")
        self.close_button.setFixedSize(27, 27)
        self.close_button.setToolTip("Hide note")
        self.close_button.clicked.connect(self.close)

        toolbar_layout.addWidget(self.id_label)
        toolbar_layout.addWidget(self.title_input, 1)
        toolbar_layout.addWidget(self.color_button)
        toolbar_layout.addWidget(self.desktop_button)
        toolbar_layout.addWidget(self.pin_button)
        toolbar_layout.addWidget(self.close_button)

        # Text editor
        self.editor = QTextEdit()
        self.editor.setPlaceholderText("Write something...")

        # Bottom resize grip
        bottom_layout = QHBoxLayout()
        bottom_layout.setContentsMargins(0, 0, 3, 3)

        self.size_grip = QSizeGrip(self)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.size_grip)

        self.main_layout.addWidget(self.toolbar)
        self.main_layout.addWidget(self.editor, 1)
        self.main_layout.addLayout(bottom_layout)

        # Events
        self.title_input.textChanged.connect(self.schedule_save)
        self.editor.textChanged.connect(self.schedule_save)

        self.update_appearance()

    # --------------------------------------------------
    # Load saved data
    # --------------------------------------------------

    def load_note_data(self):
        data = self.note_data

        self.title_input.setText(data.get("title", "Untitled"))
        self.editor.setPlainText(data.get("text", ""))

        self.desktop_button.setChecked(
            bool(data.get("keep_on_desktop", False))
        )

        self.pin_button.setChecked(
            bool(data.get("always_on_top", False))
        )

        self.resize(
            data.get("width", 300),
            data.get("height", 320)
        )

        self.move(
            data.get("x", 150),
            data.get("y", 150)
        )

        self.update_appearance()

    # --------------------------------------------------
    # Saving
    # --------------------------------------------------

    def schedule_save(self):
        if self._loading:
            return

        self.save_timer.start()

    def save_note(self):
        if self._loading:
            return

        updates = {
            "title": self.title_input.text().strip() or "Untitled",
            "text": self.editor.toPlainText(),
            "x": self.x(),
            "y": self.y(),
            "width": self.width(),
            "height": self.height(),
            "keep_on_desktop": self.desktop_button.isChecked(),
            "always_on_top": self.pin_button.isChecked(),
        }

        self.storage.update_note(self.note_id, updates)

        self.note_changed.emit(self.note_id)

    # --------------------------------------------------
    # Keep on Desktop
    # --------------------------------------------------

    def on_desktop_toggled(self, checked):
        if self._loading:
            return

        self.storage.update_note(
            self.note_id,
            {"keep_on_desktop": checked}
        )

        self.note_changed.emit(self.note_id)

    # --------------------------------------------------
    # Always on Top
    # --------------------------------------------------

    def on_pin_toggled(self, checked):
        if self._loading:
            return

        self.storage.update_note(
            self.note_id,
            {"always_on_top": checked}
        )

        self.apply_topmost()
        self.note_changed.emit(self.note_id)

    def apply_topmost(self):
        if sys.platform != "win32":
            return

        if not self.isVisible():
            return

        try:
            hwnd = wintypes.HWND(int(self.winId()))

            HWND_TOPMOST = wintypes.HWND(-1)
            HWND_NOTOPMOST = wintypes.HWND(-2)

            SWP_NOMOVE = 0x0002
            SWP_NOSIZE = 0x0001
            SWP_NOACTIVATE = 0x0010

            insert_after = (
                HWND_TOPMOST
                if self.pin_button.isChecked()
                else HWND_NOTOPMOST
            )

            ctypes.windll.user32.SetWindowPos(
                hwnd,
                insert_after,
                0,
                0,
                0,
                0,
                SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE
            )

        except Exception as error:
            print(f"Failed to change pin state: {error}")

    # --------------------------------------------------
    # Colors
    # --------------------------------------------------

    def show_color_menu(self):
        menu = QMenu(self)

        for color_name, color_value in self.COLORS.items():
            action = QAction(color_name, self)
            action.triggered.connect(
                lambda checked=False, value=color_value:
                self.change_color(value)
            )
            menu.addAction(action)

        menu.exec(
            self.color_button.mapToGlobal(
                QPoint(0, self.color_button.height())
            )
        )

    def change_color(self, color):
        self.storage.update_note(
            self.note_id,
            {"color": color}
        )

        self.update_appearance()
        self.note_changed.emit(self.note_id)

    def update_appearance(self):
        color = self.note_data.get("color", "#FFF1A8")

        # Get the latest saved color.
        latest = self.storage.get_note(self.note_id)

        if latest:
            color = latest.get("color", color)
            self.note_data = latest

        self.setStyleSheet(f"""
            StickyNoteWindow {{
                background-color: {color};
                border: 1px solid #777777;
                border-radius: 9px;
            }}

            QWidget {{
                color: #222222;
                font-family: Segoe UI;
                font-size: 10pt;
            }}

            QWidget#noteToolbar {{
                background-color: {color};
                border: none;
                border-top-left-radius: 9px;
                border-top-right-radius: 9px;
            }}

            QLineEdit {{
                background: transparent;
                border: none;
                font-weight: bold;
                font-size: 11pt;
            }}

            QTextEdit {{
                background: transparent;
                border: none;
                padding: 8px;
                font-size: 11pt;
                selection-background-color: #777777;
            }}

            QPushButton {{
                background-color: rgba(255, 255, 255, 100);
                border: none;
                border-radius: 5px;
                font-weight: bold;
            }}

            QPushButton:hover {{
                background-color: rgba(255, 255, 255, 190);
            }}

            QPushButton:checked {{
                background-color: #444444;
                color: white;
            }}
        """)

        self.toolbar.setObjectName("noteToolbar")

        self.color_button.setStyleSheet(f"""
            QPushButton {{
                color: {color};
                background-color: #444444;
                border: 2px solid white;
                border-radius: 13px;
                font-size: 15px;
            }}
        """)

    # --------------------------------------------------
    # Dragging
    # --------------------------------------------------

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_position = (
                event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            )

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if (
            self._drag_position is not None
            and event.buttons() & Qt.MouseButton.LeftButton
        ):
            self.move(
                event.globalPosition().toPoint() - self._drag_position
            )

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        self._drag_position = None
        super().mouseReleaseEvent(event)

    def toolbar_mouse_press(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_position = (
                event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            )

    # --------------------------------------------------
    # Window events
    # --------------------------------------------------

    def showEvent(self, event):
        super().showEvent(event)

        QTimer.singleShot(100, self.apply_topmost)

    def moveEvent(self, event):
        super().moveEvent(event)

        if not self._loading:
            self.schedule_save()

    def resizeEvent(self, event):
        super().resizeEvent(event)

        if not self._loading:
            self.schedule_save()

    def closeEvent(self, event):
        self.save_timer.stop()
        self.save_note()

        event.ignore()
        self.hide()

        self.note_hidden.emit(self.note_id)
