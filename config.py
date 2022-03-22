"""
config.py — Configurações padrão do folder-watch.
Author: Guilherme Crepaldi

Aqui ficam os defaults que o usuário pode sobrescrever
via arquivo de regras em ~/.config/folder-watch/rules.json
"""

from pathlib import Path

# Pasta que será organizada por padrão
DEFAULT_SOURCE = str(Path.home() / "Downloads")

# Intervalo (em segundos) no modo --watch
WATCH_INTERVAL = 1

# Criar pastas de destino automaticamente?
AUTO_CREATE_DIRS = True

# Modo de operação: "move" ou "copy"
OPERATION_MODE = "move"

# Quantos segundos esperar antes de processar um arquivo recém-criado
# (evita processar arquivo ainda sendo baixado)
DEBOUNCE_SECONDS = 3

# Extensões que nunca devem ser movidas (proteção)
PROTECTED_EXTENSIONS = {".lnk", ".tmp", ".part", ".crdownload"}

# Tamanho máximo de log antes de rotacionar (em bytes)
MAX_LOG_SIZE = 5 * 1024 * 1024  # 5 MB
