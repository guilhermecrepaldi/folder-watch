# folder-watch

> Automatic folder organizer — keep your Downloads folder clean.

## Overview

**folder-watch** monitors a folder (default: `~/Downloads`) and automatically
organizes files by type: Images, Documents, Audio, Video, Code, Torrents,
Archives, DiskImages, and Others.

It works in two modes:

1. **One-shot** — organize everything immediately.
2. **Watch** — monitor in real-time using `watchdog` and move files as they appear.

You can also **undo** the last organization if you change your mind.

## Features

- 🗂 Classifies files by extension and MIME type
- 📁 Moves files to category-specific folders (Pictures, Documents, Music, etc.)
- 👁 Real-time monitoring with watchdog
- ↩ Undo last organization from JSON history
- 📊 Stats — see what's in your folder before organizing
- 🧪 Dry-run mode — preview without moving
- 🎯 Filter by category (`--tipo images docs`)
- ⚙ Custom rules via `~/.config/folder-watch/rules.json`

## Installation

```bash
pip install -r requirements.txt
```

Only dependency is `watchdog` (>= 2.1.0).

## Usage

```bash
# Organize Downloads now
python organizer.py

# Organize a custom folder
python organizer.py --source "C:/Users/Meu/Downloads"

# Preview what would be moved
python organizer.py --dry-run

# Organize only images and documents
python organizer.py --tipo images docs

# Watch mode — real-time monitoring
python organizer.py --watch

# Watch a custom folder
python organizer.py --watch --source "D:/incoming"

# Undo last organization
python organizer.py --undo

# See folder statistics
python organizer.py --stats
```

## Custom Rules

Edit `~/.config/folder-watch/rules.json` to change destination folders:

```json
{
  "Images": {
    "dest": "C:/Users/Meu/Pictures/Importadas",
    "enabled": true
  },
  "Documents": {
    "dest": "C:/Users/Meu/Documents/Organizados",
    "enabled": true
  }
}
```

## Project Structure

```
folder-watch/
├── organizer.py          # CLI entry point
├── config.py             # Default settings
├── core/
│   ├── __init__.py
│   ├── classifier.py     # File type classification
│   ├── rules.py          # User rules & destinations
│   ├── mover.py          # File moving / copy with JSON logging
│   ├── undo.py           # Undo last organization
│   └── scheduler.py      # Watchdog real-time monitoring
├── requirements.txt
├── .gitignore
├── README.md
└── notas.md
```

## Author

**Guilherme Crepaldi**

## License

MIT — feel free to use and modify.

*Documentacao gerada em 2024*
