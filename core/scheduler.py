"""
scheduler.py — Modo watch: monitora em tempo real com watchdog.
Author: Guilherme Crepaldi

# watchdog as vezes da erro no Windows, preciso testar melhor
# especialmente com pastas de rede e permissões
"""

import time
import sys
from pathlib import Path

from .classifier import classify
from .rules import load_rules, get_destination, is_enabled
from .mover import move_file


def _on_created(event, rules, dry_run, callback, allowed_categories):
    """Callback chamado quando um arquivo é criado na pasta monitorada."""
    if event.is_directory:
        return

    src = Path(event.src_path)
    if not src.is_file():
        return

    try:
        _process_file(src, rules, dry_run, callback, allowed_categories)
    except Exception as e:
        if callback:
            callback("ERROR", src.name, src, None, str(e))


def _process_file(
    src: Path,
    rules: dict,
    dry_run: bool,
    callback,
    allowed_categories: set[str] | None,
):
    """Processa um único arquivo."""
    category = classify(src.name)

    # Filtra por categoria se especificado
    if allowed_categories and category not in allowed_categories:
        return

    if not is_enabled(category, rules):
        return

    dest = get_destination(category, rules)
    move_file(src, dest, dry_run=dry_run, callback=callback)


def _default_callback(status, filename, src, dst, error_msg=None):
    """Callback padrão pra output no terminal."""
    ts = time.strftime("%H:%M:%S")
    if status == "MOVED":
        print(f"[{ts}] ✓ {filename} → {dst}")
    elif status == "DRY_RUN":
        print(f"[{ts}] ◇ (dry-run) {filename} → {dst}")
    elif status == "ERROR":
        msg = error_msg or "erro desconhecido"
        print(f"[{ts}] ✗ {filename}: {msg}", file=sys.stderr)


def watch_folder(
    folder: str | Path,
    dry_run: bool = False,
    callback=None,
    allowed_categories: list[str] | None = None,
    recursive: bool = True,
):
    """Monitora uma pasta em tempo real usando watchdog.

    # watchdog as vezes da erro no Windows, preciso testar melhor
    # Testado: funciona bem em NTFS local. Compartilhamentos SMB
    # podem ter delay ou eventos duplicados.

    Args:
        folder: Caminho da pasta a monitorar.
        dry_run: Se True, apenas mostra o que faria.
        callback: Função de progresso.
        allowed_categories: Lista de categorias a processar (None = todas).
        recursive: Monitora subpastas também.

    Yields: None — roda indefinidamente até KeyboardInterrupt.
    """
    try:
        from watchdog.observers import Observer
        from watchdog.events import FileSystemEventHandler
    except ImportError:
        print(
            "Erro: watchdog não instalado. Rode: pip install watchdog",
            file=sys.stderr,
        )
        sys.exit(1)

    rules = load_rules()
    allowed = set(allowed_categories) if allowed_categories else None
    cb = callback or _default_callback

    class _Handler(FileSystemEventHandler):
        def on_created(self, event):
            _on_created(event, rules, dry_run, cb, allowed)

        def on_modified(self, event):
            _on_created(event, rules, dry_run, cb, allowed)

    event_handler = _Handler()
    observer = Observer()
    observer.schedule(event_handler, str(folder), recursive=recursive)
    observer.start()

    print(f"📁 Monitorando: {folder}")
    print("   Pressione Ctrl+C para parar.\n")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n⏹ Monitoramento interrompido.")
        observer.stop()

    observer.join()
