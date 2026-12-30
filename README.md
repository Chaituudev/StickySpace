# StickySpace

A lightweight Windows sticky notes application built with Python and PySide6.

StickySpace lets you create, manage, and organize notes directly on your desktop.

## Features

- Create and manage sticky notes.
- Automatically save notes locally.
- Organize notes using folders.
- Search and sort notes.
- Keep notes on the desktop.
- Always-on-top support.
- System tray integration.
- Launch automatically when Windows starts.


## Tech Stack

- Python
- PySide6
- JSON for local data storage
- PyInstaller for Windows executable packaging

## Getting Started

### Requirements

- Windows 10/11
- Python 3.12 recommended
- Git

### Installation

Clone the repository:

```bash
git clone https://github.com/Chaituudev/StickySpace.git
```

Navigate to the project directory:

```bash
cd StickySpace
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it:

```bash
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install PySide6
```

Run the application:

```bash
python main.py
```

## Build Windows Executable

Run:

```bash
build.bat
```

The executable will be generated at:

```text
dist/StickySpace.exe
```

## Data Storage

StickySpace stores notes locally on your Windows machine.

```text
%APPDATA%\StickySpace\notes.json
```

Your notes remain stored locally rather than being uploaded to a server.

## Project Structure

```text
StickySpace/
├── assets/
├── main.py
├── sticky_note.py
├── organizer.py
├── storage.py
├── settings.py
├── build.bat
├── make_icon.py
└── README.md
```

## Version

**StickySpace V1**

## Author

**Chaitanya Shinde**

GitHub: [@Chaituudev](https://github.com/Chaituudev)

---

Made with Python and PySide6.