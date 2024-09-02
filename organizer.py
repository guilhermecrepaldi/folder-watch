#!/usr/bin/env python3
"""
organizer.py — CLI principal do folder-watch.
Author: Guilherme Crepaldi

Uso:
    python organizer.py                  # organiza agora (Downloads)
    python organizer.py --watch          # modo monitor contínuo
    python organizer.py --undo           # desfaz última organização
    python organizer.py --stats          # estatísticas da pasta
    python organizer.py --dry-run        # mostra o que faria sem mover
    python organizer.py --tipo code docs # organiza só esses tipos
    python organizer.py --source "C:/Users/foo/Downloads"  # pasta customizada
"""

import argparse
import sys
import time
from pathlib import Path

from core.classifier import classify, normalize_category, get_all_categories
from core.rules import load_rules, get_destination, is_enabled
from core.mover import move_file
from core.undo import undo_last
from core.scheduler import watch_folder
import config as cfg


def _build_stats(folder: Path, rules: dict) -> dict:
    """Percorre a pasta e conta arquivos por categoria."""
    stats = {cat: {"count": 0, "size_bytes": 0} for cat in get_all_categories()}
    stats["Others"] = {"count": 0, "size_bytes": 0}
    stats["_total"] = {"count": 0, "size_bytes": 0}
    stats["_unknown"] = {"count": 0, "size_bytes": 0}

    if not folder.is_dir():
        return stats

    for item in folder.iterdir():
        if item.is_dir() or item.name.startswith("."):
            continue

        ext = item.suffix.lower()
        if ext in cfg.PROTECTED_EXTENSIONS:
            stats["_unknown"]["count"] += 1
            stats["_unknown"]["size_bytes"] += item.stat().st_size
            continue

        try:
            cat = classify(item.name)
        except Exception:
            cat = "Others"

        if cat not in stats:
            stats[cat] = {"count": 0, "size_bytes": 0}

        stats[cat]["count"] += 1
        stats[cat]["size_bytes"] += item.stat().st_size
        stats["_total"]["count"] += 1
        stats["_total"]["size_bytes"] += item.stat().st_size

    return stats


def _fmt_size(bytes_val: int) -> str:
    """Formata bytes pra exibição amigável."""
    for unit in ("B", "KB", "MB", "GB"):
        if bytes_val < 1024:
            return f"{bytes_val:.1f} {unit}"
        bytes_val /= 1024
    return f"{bytes_val:.1f} TB"


def cmd_organize(args: argparse.Namespace) -> int:
    """Organiza a pasta agora (modo one-shot)."""
    source = Path(args.source).expanduser().resolve()
    rules = load_rules()
    dry_run = args.dry_run
    callback = _cli_callback

    if not source.is_dir():
        print(f"Erro: pasta não encontrada: {source}", file=sys.stderr)
        return 1

    # Filtro de categorias
    allowed_categories = None
    if args.tipo:
        allowed_categories = set()
        for t in args.tipo:
            cat = normalize_category(t)
            if cat:
                allowed_categories.add(cat)
            else:
                print(f"Aviso: categoria desconhecida '{t}' — ignorando.")

    if dry_run:
        print(f"🔍 Modo DRY-RUN — nenhum arquivo será movido.\n")

    print(f"📂 Organizando: {source}")
    print(f"   Categorias: {', '.join(sorted(allowed_categories)) if allowed_categories else 'todas'}\n")

    items = [p for p in source.iterdir() if p.is_file()]

    if not items:
        print("   Nada para organizar — pasta vazia.\n")
        return 0

    moved_count = 0
    for item in sorted(items, key=lambda p: p.name.lower()):
        ext = item.suffix.lower()
        if ext in cfg.PROTECTED_EXTENSIONS:
            continue

        try:
            cat = classify(item.name)
        except Exception:
            cat = "Others"

        if allowed_categories and cat not in allowed_categories:
            continue
        if not is_enabled(cat, rules):
            continue

        dest = get_destination(cat, rules)
        try:
            move_file(item, dest, dry_run=dry_run, callback=_cli_callback)
            moved_count += 1
        except Exception as e:
            callback("ERROR", item.name, item, None, str(e))

    if dry_run:
        print(f"\n   [{moved_count} arquivos seriam movidos]")
    else:
        print(f"\n   ✅ {moved_count} arquivos organizados.")

    return 0


def cmd_watch(args: argparse.Namespace) -> int:
    """Modo monitor contínuo com watchdog."""
    source = Path(args.source).expanduser().resolve()

    allowed = None
    if args.tipo:
        allowed = set()
        for t in args.tipo:
            cat = normalize_category(t)
            if cat:
                allowed.add(cat)

    try:
        watch_folder(
            folder=source,
            dry_run=args.dry_run,
            allowed_categories=list(allowed) if allowed else None,
        )
    except KeyboardInterrupt:
        pass

    return 0


def cmd_undo(args: argparse.Namespace) -> int:
    """Desfaz a última organização."""
    results = undo_last(dry_run=args.dry_run)

    if args.dry_run:
        print("🔍 Modo DRY-RUN — nada será desfeito de verdade.\n")
    else:
        print("↩️  Desfazendo última organização...\n")

    for r in results:
        icon = {"UNDONE": "↩", "SKIPPED": "⏭", "DRY_RUN": "◇", "ERROR": "✗"}.get(
            r["status"], "?"
        )
        filename = r.get("file", r.get("message", r["status"]))
        print(f"   {icon} {filename}")

    undone = sum(1 for r in results if r["status"] == "UNDONE")
    if not args.dry_run:
        print(f"\n   ✅ {undone} arquivos restaurados.")
    else:
        print(f"\n   [{undone} arquivos seriam restaurados]")

    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    """Exibe estatísticas da pasta monitorada."""
    source = Path(args.source).expanduser().resolve()
    rules = load_rules()

    if not source.is_dir():
        print(f"Erro: pasta não encontrada: {source}", file=sys.stderr)
        return 1

    print(f"📊 Estatísticas: {source}\n")

    stats = _build_stats(source, rules)

    print(f"   {'Categoria':<20} {'Arquivos':>10} {'Tamanho':>12} {'Destino':<30}")
    print(f"   {'─'*20} {'─'*10} {'─'*12} {'─'*30}")

    for cat in sorted(get_all_categories()):
        s = stats.get(cat, {"count": 0, "size_bytes": 0})
        if s["count"] == 0:
            continue
        dest = get_destination(cat, rules)
        short_dest = "..." + str(dest)[-27:] if len(str(dest)) > 27 else str(dest)
        print(
            f"   {cat:<20} {s['count']:>10} {_fmt_size(s['size_bytes']):>12} {short_dest:<30}"
        )

    # Others
    s = stats.get("Others", {"count": 0, "size_bytes": 0})
    if s["count"] > 0:
        dest = get_destination("Others", rules)
        short_dest = "..." + str(dest)[-27:] if len(str(dest)) > 27 else str(dest)
        print(
            f"   {'Others':<20} {s['count']:>10} {_fmt_size(s['size_bytes']):>12} {short_dest:<30}"
        )

    total = stats["_total"]
    print(f"\n   {'TOTAL':<20} {total['count']:>10} {_fmt_size(total['size_bytes']):>12}")

    return 0


def _cli_callback(status, filename, src, dst=None, error_msg=None):
    """Callback que imprime no terminal."""
    if status == "MOVED":
        print(f"   ✓ {filename} → {dst}")
    elif status == "DRY_RUN":
        print(f"   ◇ {filename} → {dst}")
    elif status == "ERROR":
        msg = error_msg or "erro"
        print(f"   ✗ {filename}: {msg}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(
        prog="organizer.py",
        description="folder-watch — organize automaticamente sua pasta de Downloads.",
        epilog="Exemplo: python organizer.py --watch --tipo images docs",
    )

    parser.add_argument(
        "--source", "-s",
        default=cfg.DEFAULT_SOURCE,
        help=f"Pasta a ser organizada (default: {cfg.DEFAULT_SOURCE})",
    )
    parser.add_argument(
        "--dry-run", "-n",
        action="store_true",
        help="Mostra o que seria feito sem mover arquivos",
    )
    parser.add_argument(
        "--tipo", "-t",
        nargs="+",
        default=None,
        help="Categorias a processar: images, docs, audio, video, code, torrents, archives",
    )

    subparsers = parser.add_subparsers(dest="command", help="Comando a executar")

    # organize (default)
    # (nenhum subparser — usa args padrão)

    # watch
    watch_parser = subparsers.add_parser("watch", aliases=["w"], help="Modo monitor contínuo")

    # undo
    undo_parser = subparsers.add_parser("undo", aliases=["u"], help="Desfaz última organização")

    # stats
    stats_parser = subparsers.add_parser("stats", aliases=["st"], help="Estatísticas da pasta")

    # Se nenhum subcomando foi dado, trata como organize
    # Mas precisamos parsear args antes de saber

    args, _unknown = parser.parse_known_args()

    # Mapeia argumento --watch pra comando watch
    # (suporte ao uso direto: python organizer.py --watch)
    import re
    if any(a in ("--watch", "-w") for a in sys.argv[1:]):
        args.command = "watch"
    elif any(a in ("--undo", "-u") for a in sys.argv[1:]):
        args.command = "undo"
    elif any(a in ("--stats", "-st") for a in sys.argv[1:]):
        args.command = "stats"

    if args.command == "watch" or args.command in ("w",):
        return cmd_watch(args)
    elif args.command == "undo" or args.command in ("u",):
        return cmd_undo(args)
    elif args.command == "stats" or args.command in ("st",):
        return cmd_stats(args)
    else:
        return cmd_organize(args)


if __name__ == "__main__":
    sys.exit(main())
