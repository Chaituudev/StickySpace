
import json
import os
from pathlib import Path


APP_NAME = "StickySpace"

APP_DIR = (
    Path(os.getenv("APPDATA", str(Path.home())))
    / APP_NAME
)

DATA_FILE = APP_DIR / "notes.json"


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
}


class NoteStorage:

    def __init__(self):

        APP_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        self.data = {
            "notes": [],
            "next_id": 1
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

            with open(
                DATA_FILE,
                "r",
                encoding="utf-8"
            ) as file:

                loaded_data = json.load(file)

            # Support an empty JSON array.
            if loaded_data == []:

                self.data = {
                    "notes": [],
                    "next_id": 1
                }

                self.save()
                return

            # Support older JSON files containing a list.
            if isinstance(loaded_data, list):

                loaded_data = {
                    "notes": loaded_data,
                    "next_id": 1
                }

            if not isinstance(loaded_data, dict):
                raise ValueError("Invalid storage format")

            notes = loaded_data.get("notes", [])

            if not isinstance(notes, list):
                raise ValueError("Notes must be a list")

            valid_notes = []
            used_ids = set()

            for original in notes:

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

                note["id"] = note_id
                used_ids.add(note_id)

                valid_notes.append(note)

            highest_id = max(used_ids, default=0)

            try:
                stored_next_id = int(
                    loaded_data.get("next_id", 1)
                )
            except (TypeError, ValueError):
                stored_next_id = 1

            self.data = {
                "notes": valid_notes,
                "next_id": max(
                    stored_next_id,
                    highest_id + 1,
                    1
                )
            }

            self.save()

        except Exception as error:

            print("Storage loading error:", error)

            raise RuntimeError(
                f"Could not load StickySpace data: {error}"
            ) from error

    # ---------------------------------
    # SAVE JSON
    # ---------------------------------

    def save(self):

        APP_DIR.mkdir(
            parents=True,
            exist_ok=True
        )

        temp_file = DATA_FILE.with_suffix(".tmp")

        try:

            with open(
                temp_file,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    self.data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

                file.flush()
                os.fsync(file.fileno())

            os.replace(
                temp_file,
                DATA_FILE
            )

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
