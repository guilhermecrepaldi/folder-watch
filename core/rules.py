"""
rules.py — Regras de organização do usuário.
Author: Guilherme Crepaldi

Define caminhos de destino padrão e permite customização.
# queria adicionar regra por tamanho de arquivo também, tipo:
# "se maior que 100MB → jogar em /bulky"
"""

from pathlib import Path
from dataclasses import dataclass, field, asdict
import json
import os

# -------------------------------------------------------------------
# Default rules — apontam pra pastas dentro do HOME do usuário
# -------------------------------------------------------------------
DEFAULT_RULES = {
    "Images": {
        "dest": str(Path.home() / "Pictures" / "Imported"),
        "enabled": True,
    },
    "Documents": {
        "dest": str(Path.home() / "Documents" / "Organized"),
        "enabled": True,
    },
    "Audio": {
        "dest": str(Path.home() / "Music" / "Imported"),
        "enabled": True,
    },
    "Video": {
        "dest": str(Path.home() / "Videos" / "Imported"),
        "enabled": True,
    },
    "Code": {
        "dest": str(Path.home() / "Documents" / "CodeSnippets"),
        "enabled": True,
    },
    "Torrents": {
        "dest": str(Path.home() / "Downloads" / "Torrents"),
        "enabled": True,
    },
    "Archives": {
        "dest": str(Path.home() / "Downloads" / "Archives"),
        "enabled": True,
    },
    "DiskImages": {
        "dest": str(Path.home() / "Downloads" / "DiskImages"),
        "enabled": True,
    },
    "Others": {
        "dest": str(Path.home() / "Downloads" / "Misc"),
        "enabled": True,
    },
}

# caminho do arquivo de regras customizadas
CONFIG_DIR = Path.home() / ".config" / "folder-watch"
RULES_FILE = CONFIG_DIR / "rules.json"


@dataclass
class Rule:
    category: str
    destination: Path
    enabled: bool = True

    # queria adicionar regra por tamanho de arquivo também
    # min_size_bytes: int | None = None  # se None, ignora tamanho
    # max_size_bytes: int | None = None


def load_rules() -> dict[str, dict]:
    """Carrega regras do disco ou retorna as default."""
    if RULES_FILE.exists():
        with open(RULES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return dict(DEFAULT_RULES)


def save_rules(rules: dict[str, dict]) -> None:
    """Persiste regras customizadas no disco."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(RULES_FILE, "w", encoding="utf-8") as f:
        json.dump(rules, f, indent=2, ensure_ascii=False)


def get_destination(category: str, rules: dict[str, dict] | None = None) -> Path:
    """Retorna o Path de destino para uma categoria."""
    if rules is None:
        rules = load_rules()
    rule = rules.get(category, DEFAULT_RULES.get(category))
    if rule is None:
        raise ValueError(f"Categoria desconhecida: {category}")
    return Path(rule["dest"])


def is_enabled(category: str, rules: dict[str, dict] | None = None) -> bool:
    """Verifica se uma categoria está habilitada."""
    if rules is None:
        rules = load_rules()
    rule = rules.get(category, DEFAULT_RULES.get(category))
    return rule["enabled"] if rule else False
