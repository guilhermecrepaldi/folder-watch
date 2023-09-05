"""
undo.py — Desfaz a última organização movendo os arquivos de volta.
Author: Guilherme Crepaldi

# isso é util quando você organiza e se arrepende
"""

import json
import shutil
from pathlib import Path

HISTORY_DIR = Path.home() / ".config" / "folder-watch"
HISTORY_FILE = HISTORY_DIR / "undo_history.json"


def _load_history() -> list[dict]:
    if HISTORY_FILE.exists():
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def _save_history(entries: list[dict]) -> None:
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)


def undo_last(dry_run: bool = False) -> list[dict]:
    """Desfaz a última movimentação registrada.

    # isso é util quando você organiza e se arrepende

    Percorre o histórico da última sessão e move cada arquivo
    de volta ao seu local original.

    Returns:
        Lista de dicionários com resultado de cada operação.
    """
    history = _load_history()
    if not history:
        return [{"status": "ERROR", "message": "Nada para desfazer — histórico vazio."}]

    # Pega apenas a última sessão (entradas com timestamp próximo)
    last_entry = history[-1]
    last_ts = last_entry["timestamp"]

    session_entries = [last_entry]
    for entry in reversed(history[:-1]):
        from datetime import datetime

        diff = abs(
            datetime.fromisoformat(entry["timestamp"])
            - datetime.fromisoformat(last_ts)
        ).total_seconds()
        if diff < 5:
            session_entries.append(entry)
            last_ts = entry["timestamp"]
        else:
            break

    session_entries.reverse()
    results = []

    for entry in session_entries:
        source = Path(entry["source"])
        destination = Path(entry["destination"])

        if not destination.exists():
            results.append({
                "status": "SKIPPED",
                "file": entry["filename"],
                "message": f"Arquivo não encontrado em {destination}",
            })
            continue

        if dry_run:
            results.append({
                "status": "DRY_RUN",
                "file": entry["filename"],
                "message": f"Voltaria de {destination} → {source}",
            })
            continue

        # Garante que a pasta original existe
        source.parent.mkdir(parents=True, exist_ok=True)

        try:
            shutil.move(str(destination), str(source))
            results.append({
                "status": "UNDONE",
                "file": entry["filename"],
                "message": f"{destination.name} → {source}",
            })
        except Exception as e:
            results.append({
                "status": "ERROR",
                "file": entry["filename"],
                "message": str(e),
            })

    # Remove as entradas desfeitas do histórico
    if not dry_run:
        n = len(session_entries)
        remaining = history[:-n] if n <= len(history) else []
        _save_history(remaining)

    return results
