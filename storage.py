
import json
import os
import shutil
import time
from pathlib import Path


APP_NAME = "StickySpace"

APP_DIR = (
    Path(os.getenv("APPDATA", str(Path.home())))
    / APP_NAME
)

DATA_FILE = APP_DIR / "notes.json"
BACKUP_FILE = APP_DIR / "notes.json.bak"

BACKUP_INTERVAL = 24 * 60 * 60

DEFAULT_FOLDER = {
    "id": 1,
    "name": "Unfiled",
}

DEFAULT_NOTE = {
    "title": "Untitled",
    "text": "",
    "color": "#FFF1A8",
    "x": 150,
    "y": 150,
    "width": 300,
    "height": 320,
    "keep_on_desktop": False,
    "always_on_top": False,
    "folder_id": 1,
    "created_at": 0,
    "updated_at": 0,
}


class NoteStorage:

    def __init__(self):
        APP_DIR.mkdir(parents=True, exist_ok=True)

        self.data = {
            "notes": [],
            "folders": [DEFAULT_FOLDER.copy()],
            "next_id": 1,
            "next_folder_id": 2,
        }

        self.load()

    # ---------------------------------
    # LOAD JSON
    # ---------------------------------

    def load(self):

        if not DATA_FILE.exists():
            self.save()
            return

        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                loaded_data = json.load(file)

            # Support older list-based storage.
            if isinstance(loaded_data, list):
                loaded_data = {
                    "notes": loaded_data
                }

            if not isinstance(loaded_data, dict):
                raise ValueError("Invalid storage format")

            # ---------------------------------
            # Load folders
            # ---------------------------------

            raw_folders = loaded_data.get("folders", [])

            if not isinstance(raw_folders, list):
                raw_folders = []

            folders = [DEFAULT_FOLDER.copy()]
            used_folder_ids = {1}

            for original in raw_folders:

                if not isinstance(original, dict):
                    continue

                try:
                    folder_id = int(original.get("id"))
                except (TypeError, ValueError):
                    continue

                name = str(original.get("name", "")).strip()

                if folder_id <= 1 or not name:
                    continue

                if folder_id in used_folder_ids:
                    continue

                if name.casefold() == "unfiled":
                    continue

                folders.append({
                    "id": folder_id,
                    "name": name
                })

                used_folder_ids.add(folder_id)

            highest_folder_id = max(used_folder_ids)

            try:
                next_folder_id = int(
                    loaded_data.get("next_folder_id", 2)
                )
            except (TypeError, ValueError):
                next_folder_id = 2

            next_folder_id = max(
                next_folder_id,
                highest_folder_id + 1,
                2
            )

            # ---------------------------------
            # Load notes
            # ---------------------------------

            raw_notes = loaded_data.get("notes", [])

            if not isinstance(raw_notes, list):
                raise ValueError("Notes must be a list")

            valid_notes = []
            used_ids = set()

            for original in raw_notes:

                if not isinstance(original, dict):
                    continue

                note = DEFAULT_NOTE.copy()
                note.update(original)

                try:
                    note_id = int(note["id"])
                except (KeyError, TypeError, ValueError):
                    continue

                if note_id <= 0 or note_id in used_ids:
                    continue

                try:
                    folder_id = int(note.get("folder_id", 1))
                except (TypeError, ValueError):
                    folder_id = 1

                if folder_id not in used_folder_ids:
                    folder_id = 1

                note["id"] = note_id
                note["folder_id"] = folder_id

                used_ids.add(note_id)
                valid_notes.append(note)

            highest_id = max(used_ids, default=0)

            try:
                next_id = int(loaded_data.get("next_id", 1))
            except (TypeError, ValueError):
                next_id = 1

            self.data = {
                "notes": valid_notes,
                "folders": folders,
                "next_id": max(next_id, highest_id + 1, 1),
                "next_folder_id": next_folder_id,
            }

            # Save normalized data.
            self.save()

        except Exception as error:

            print("Storage loading error:", error)

            raise RuntimeError(
                f"Could not load StickySpace data: {error}"
            ) from error

    # ---------------------------------
    # BACKUP PROTECTION
    # ---------------------------------

    def create_backup(self):

        if not DATA_FILE.exists():
            return

        should_backup = not BACKUP_FILE.exists()

        if BACKUP_FILE.exists():

            backup_age = (
                time.time() - BACKUP_FILE.stat().st_mtime
            )

            if backup_age >= BACKUP_INTERVAL:
                should_backup = True

        if should_backup:
            shutil.copy2(DATA_FILE, BACKUP_FILE)
            print("StickySpace backup created:", BACKUP_FILE)

    # ---------------------------------
    # SAVE JSON
    # ---------------------------------

    def save(self):

        APP_DIR.mkdir(parents=True, exist_ok=True)

        temp_file = DATA_FILE.with_suffix(".tmp")

        try:
            self.create_backup()

            with open(temp_file, "w", encoding="utf-8") as file:

                json.dump(
                    self.data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

                file.flush()
                os.fsync(file.fileno())

            os.replace(temp_file, DATA_FILE)

        except Exception:

            if temp_file.exists():
                temp_file.unlink()

            raise

    # ---------------------------------
    # CREATE NOTE
    # ---------------------------------

    def create_note(self):

        note_id = self.data["next_id"]

        note = DEFAULT_NOTE.copy()

        note.update({
            "id": note_id,
            "title": "Untitled",
            "text": "",
            "folder_id": 1,
            "created_at": time.time(),
            "updated_at": time.time(),
            "x": 150 + ((note_id - 1) % 8) * 35,
            "y": 150 + ((note_id - 1) % 8) * 35,
        })

        self.data["notes"].append(note)
        self.data["next_id"] += 1

        self.save()

        return note.copy()

    # ---------------------------------
    # GET ALL NOTES
    # ---------------------------------

    def get_all_notes(self):

        return [
            note.copy()
            for note in self.data["notes"]
        ]

    # ---------------------------------
    # GET ONE NOTE
    # ---------------------------------

    def get_note(self, note_id):

        for note in self.data["notes"]:

            if note["id"] == note_id:
                return note.copy()

        return None

    # ---------------------------------
    # UPDATE NOTE
    # ---------------------------------

    def update_note(self, note_id, updates):

        allowed_fields = {
            "title",
            "text",
            "color",
            "x",
            "y",
            "width",
            "height",
            "keep_on_desktop",
            "always_on_top",
        }

        updates = {
            key: value
            for key, value in updates.items()
            if key in allowed_fields
        }

        for note in self.data["notes"]:

            if note["id"] == note_id:

                note.update(updates)
                note["updated_at"] = time.time()

                self.save()
                return True

        return False

    # ---------------------------------
    # DELETE NOTE
    # ---------------------------------

    def delete_note(self, note_id):

        original_count = len(self.data["notes"])

        self.data["notes"] = [
            note
            for note in self.data["notes"]
            if note["id"] != note_id
        ]

        if len(self.data["notes"]) == original_count:
            return False

        self.save()
        return True

    # ---------------------------------
    # NOTE COUNT
    # ---------------------------------

    def count_notes(self):
        return len(self.data["notes"])

    # ---------------------------------
    # DESKTOP NOTES
    # ---------------------------------

    def get_desktop_notes(self):

        return [
            note.copy()
            for note in self.data["notes"]
            if note.get("keep_on_desktop", False)
        ]

    # =================================
    # FOLDER MANAGEMENT
    # =================================

    # ---------------------------------
    # GET ALL FOLDERS
    # ---------------------------------

    def get_all_folders(self):

        return [
            folder.copy()
            for folder in self.data["folders"]
        ]

    # ---------------------------------
    # GET ONE FOLDER
    # ---------------------------------

    def get_folder(self, folder_id):

        for folder in self.data["folders"]:

            if folder["id"] == folder_id:
                return folder.copy()

        return None

    # ---------------------------------
    # CREATE FOLDER
    # ---------------------------------

    def create_folder(self, name):

        name = str(name).strip()

        if not name:
            return None

        if name.casefold() == "unfiled":
            return None

        for folder in self.data["folders"]:

            if folder["name"].casefold() == name.casefold():
                return None

        folder_id = self.data["next_folder_id"]

        folder = {
            "id": folder_id,
            "name": name
        }

        self.data["folders"].append(folder)
        self.data["next_folder_id"] += 1

        self.save()

        return folder.copy()

    # ---------------------------------
    # RENAME FOLDER
    # ---------------------------------

    def rename_folder(self, folder_id, new_name):

        new_name = str(new_name).strip()

        if not new_name:
            return False

        if folder_id == 1:
            return False

        if new_name.casefold() == "unfiled":
            return False

        for folder in self.data["folders"]:

            if folder["id"] == folder_id:
                continue

            if folder["name"].casefold() == new_name.casefold():
                return False

        for folder in self.data["folders"]:

            if folder["id"] == folder_id:

                folder["name"] = new_name
                self.save()
                return True

        return False

    # ---------------------------------
    # DELETE FOLDER
    # ---------------------------------

    def delete_folder(self, folder_id):

        if folder_id == 1:
            return False

        folder_exists = any(
            folder["id"] == folder_id
            for folder in self.data["folders"]
        )

        if not folder_exists:
            return False

        # Move its notes to Unfiled.
        for note in self.data["notes"]:

            if note.get("folder_id", 1) == folder_id:
                note["folder_id"] = 1
                note["updated_at"] = time.time()

        self.data["folders"] = [
            folder
            for folder in self.data["folders"]
            if folder["id"] != folder_id
        ]

        self.save()
        return True

    # ---------------------------------
    # MOVE NOTE TO FOLDER
    # ---------------------------------

    def move_note(self, note_id, folder_id):

        folder_exists = any(
            folder["id"] == folder_id
            for folder in self.data["folders"]
        )

        if not folder_exists:
            return False

        for note in self.data["notes"]:

            if note["id"] == note_id:

                note["folder_id"] = folder_id
                note["updated_at"] = time.time()

                self.save()
                return True

        return False

    # ---------------------------------
    # GET NOTES IN FOLDER
    # ---------------------------------

    def get_notes_by_folder(self, folder_id):

        return [
            note.copy()
            for note in self.data["notes"]
            if note.get("folder_id", 1) == folder_id
        ]

    # ---------------------------------
    # COUNT NOTES IN FOLDER
    # ---------------------------------

    def count_folder_notes(self, folder_id):

        return sum(
            1
            for note in self.data["notes"]
            if note.get("folder_id", 1) == folder_id
        )
