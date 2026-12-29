
import sys

from PySide6.QtCore import QObject
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QSystemTrayIcon,
    QMenu,
    QMessageBox,
)

from storage import NoteStorage
from sticky_note import StickyNoteWindow
from organizer import OrganizerWindow


class StickySpaceApp(QObject):

    def __init__(self):
        super().__init__()

        self.app = QApplication.instance()
        self.app.setApplicationName("StickySpace")
        self.app.setQuitOnLastWindowClosed(False)

        self.storage = NoteStorage()

        # One window per note ID.
        self.note_windows = {}

        self.organizer = OrganizerWindow(self.storage)

        self.connect_organizer()
        self.setup_tray()

        # Restore only notes configured to stay on desktop.
        self.restore_desktop_notes()

        # First launch always opens the organizer.
        self.open_organizer()

    # --------------------------------------------------
    # Organizer connections
    # --------------------------------------------------

    def connect_organizer(self):
        self.organizer.new_note_requested.connect(
            self.create_note
        )

        self.organizer.open_note_requested.connect(
            self.open_note
        )

        self.organizer.delete_note_requested.connect(
            self.delete_note
        )

        self.organizer.show_all_requested.connect(
            self.show_all_notes
        )

        self.organizer.hide_all_requested.connect(
            self.hide_all_notes
        )

    # --------------------------------------------------
    # Create note
    # --------------------------------------------------

    def create_note(self):
        note = self.storage.create_note()
        note_id = note["id"]

        self.organizer.refresh_notes()
        self.open_note(note_id)

    # --------------------------------------------------
    # Open note
    # --------------------------------------------------

    def open_note(self, note_id):
        note = self.storage.get_note(note_id)

        if note is None:
            QMessageBox.warning(
                self.organizer,
                "Note Not Found",
                "This note no longer exists."
            )
            self.organizer.refresh_notes()
            return

        window = self.note_windows.get(note_id)

        if window is None:
            window = StickyNoteWindow(
                note_id,
                self.storage
            )

            window.note_changed.connect(
                self.on_note_changed
            )

            window.note_hidden.connect(
                self.on_note_hidden
            )

            self.note_windows[note_id] = window

        window.show()
        window.raise_()
        window.activateWindow()

        self.organizer.refresh_notes()

    # --------------------------------------------------
    # Note changes
    # --------------------------------------------------

    def on_note_changed(self, note_id):
        self.organizer.refresh_notes()

    def on_note_hidden(self, note_id):
        self.organizer.refresh_notes()

    # --------------------------------------------------
    # Delete note
    # --------------------------------------------------

    def delete_note(self, note_id):
        window = self.note_windows.get(note_id)

        if window is not None:
            window.save_timer.stop()
            window.hide()
            window.deleteLater()
            del self.note_windows[note_id]

        self.storage.delete_note(note_id)

        self.organizer.refresh_notes()

    # --------------------------------------------------
    # Restore desktop notes
    # --------------------------------------------------

    def restore_desktop_notes(self):
        notes = self.storage.get_desktop_notes()

        for note in notes:
            self.open_note(note["id"])

    # --------------------------------------------------
    # Show all desktop notes
    # --------------------------------------------------

    def show_all_notes(self):
        notes = self.storage.get_all_notes()

        for note in notes:
            if note.get("keep_on_desktop", False):
                self.open_note(note["id"])

        self.organizer.refresh_notes()

    # --------------------------------------------------
    # Hide all notes
    # --------------------------------------------------

    def hide_all_notes(self):
        for window in list(self.note_windows.values()):
            if window.isVisible():
                window.hide()

        self.organizer.refresh_notes()

    # --------------------------------------------------
    # Organizer
    # --------------------------------------------------

    def open_organizer(self):
        self.organizer.show()
        self.organizer.raise_()
        self.organizer.activateWindow()
        self.organizer.refresh_notes()

    # --------------------------------------------------
    # System tray
    # --------------------------------------------------

    def setup_tray(self):
        self.tray = QSystemTrayIcon(self.app)

        icon = self.app.style().standardIcon(
            self.app.style().StandardPixmap.SP_FileIcon
        )

        self.tray.setIcon(icon)
        self.tray.setToolTip("StickySpace")

        menu = QMenu()

        open_action = QAction("Open Organizer", self)
        open_action.triggered.connect(
            self.open_organizer
        )

        new_action = QAction("Create New Note", self)
        new_action.triggered.connect(
            self.create_note
        )

        show_action = QAction("Show All Desktop Notes", self)
        show_action.triggered.connect(
            self.show_all_notes
        )

        hide_action = QAction("Hide All Notes", self)
        hide_action.triggered.connect(
            self.hide_all_notes
        )

        menu.addAction(open_action)
        menu.addAction(new_action)

        menu.addSeparator()

        menu.addAction(show_action)
        menu.addAction(hide_action)

        menu.addSeparator()

        quit_action = QAction("Quit StickySpace", self)
        quit_action.triggered.connect(
            self.quit_application
        )

        menu.addAction(quit_action)

        self.tray.setContextMenu(menu)

        self.tray.activated.connect(
            self.on_tray_activated
        )

        self.tray.show()

    def on_tray_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self.open_organizer()

        elif reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.open_organizer()

    # --------------------------------------------------
    # Quit
    # --------------------------------------------------

    def quit_application(self):
        for window in list(self.note_windows.values()):
            window.save_timer.stop()
            window.save_note()

        self.tray.hide()

        self.app.quit()


# ------------------------------------------------------
# Application entry point
# ------------------------------------------------------

if __name__ == "__main__":

    app = QApplication(sys.argv)

    try:
        stickyspace = StickySpaceApp()
        sys.exit(app.exec())

    except Exception as error:
        QMessageBox.critical(
            None,
            "StickySpace Error",
            f"An error occurred:\n\n{error}"
        )

        raise
