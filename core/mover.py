"""
mover.py — Move/copia arquivos com logging em JSON.
Author: Guilherme Crepaldi

O log é usado pelo undo.py pra desfazer a organização.
"""

import shutil
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Callable

# arquivo de histórico (mesmo lugar das regras)
HISTORY_DIR = Path.home() / ".config" / "folder-watch"
HISTORY_FILE = HISTORY_DIR / "undo_history.json"

# callback opcional pra reportar progresso (ex: CLI output)
ProgressCallback = Callable[[str, str, Path, Path], None]


def _load_history() -> list[dict]:
    """Carrega o histórico de movimentações."""
    if HISTORY_FILE.exists():
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def _save_history(entries: list[dict]) -> None:
    """Salva o histórico de movimentações."""
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(entries, f, indent=2, ensure_ascii=False)


def move_file(
    source: Path,
    dest_dir: Path,
    dry_run: bool = False,
    callback: ProgressCallback | None = None,
) -> Path | None:
    """Move um arquivo para o diretório de destino.

    Args:
        source: Caminho original do arquivo.
        dest_dir: Pasta de destino.
        dry_run: Se True, só mostra o que faria.
        callback: Função chamada com (status, filename, src, dst).

    Returns:
        Path do destino (ou source se dry_run).

    Raises:
        FileNotFoundError: Se source não existe.
    """
    if not source.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {source}")

    # Garante que a pasta de destino existe
    dest_dir.mkdir(parents=True, exist_ok=True)

    # Lida com colisão de nomes: adiciona sufixo numérico
    dest = dest_dir / source.name
    counter = 1
    while dest.exists() and dest != source:
        stem = source.stem
        suffix = source.suffix
        dest = dest_dir / f"{stem}_{counter}{suffix}"
        counter += 1

    if dry_run:
        if callback:
            callback("DRY_RUN", source.name, source, dest)
        return source

    # Move o arquivo
    dest = shutil.move(str(source), str(dest))
    dest_path = Path(dest)

    # Log da operação
    entry = {
        "timestamp": datetime.now().isoformat(),
        "source": str(source.resolve()),
        "destination": str(dest_path.resolve()),
        "filename": source.name,
        "size_bytes": source.stat().st_size if source.exists() else 0,
    }
    history = _load_history()
    history.append(entry)
    _save_history(history)

    if callback:
        callback("MOVED", source.name, source, dest_path)

    return dest_path


def get_last_session() -> list[dict]:
    """Retorna as movimentações da última sessão (execução do organizer)."""
    history = _load_history()
    if not history:
        return []

    # Pega o timestamp da última execução — agrupa por timestamp próximo
    # Simples: retorna os últimos N registros como "sessão atual"
    last_ts = history[-1]["timestamp"]
    session = [history[-1]]

    for entry in reversed(history[:-1]):
        # Se entrou dentro de 5 segundos da última, considera mesma sessão
        if abs(
            datetime.fromisoformat(entry["timestamp"])
            - datetime.fromisoformat(last_ts)
        ).total_seconds() < 5:
            session.append(entry)
            last_ts = entry["timestamp"]
        else:
            break

    return list(reversed(session))
