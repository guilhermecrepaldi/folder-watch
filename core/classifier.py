"""
classifier.py — Classifica arquivos por extensão, tipo e MIME.
Author: Guilherme Crepaldi

Retorna uma categoria padronizada: Images, Documents, Audio, Video, Code,
Torrents, Archives, DiskImages, ou Others.
"""

import mimetypes

# mapa principal: extensão -> categoria
EXTENSION_MAP = {
    # Images
    ".jpg": "Images",
    ".jpeg": "Images",
    ".png": "Images",
    ".gif": "Images",
    ".bmp": "Images",
    ".svg": "Images",
    ".webp": "Images",
    ".ico": "Images",
    ".tiff": "Images",
    ".tif": "Images",
    ".heic": "Images",
    ".heif": "Images",
    ".avif": "Images",
    # Documents
    ".pdf": "Documents",
    ".doc": "Documents",
    ".docx": "Documents",
    ".xls": "Documents",
    ".xlsx": "Documents",
    ".ppt": "Documents",
    ".pptx": "Documents",
    ".odt": "Documents",
    ".ods": "Documents",
    ".odp": "Documents",
    ".rtf": "Documents",
    ".txt": "Documents",
    ".csv": "Documents",
    ".md": "Documents",
    ".epub": "Documents",
    ".mobi": "Documents",
    # Audio
    ".mp3": "Audio",
    ".wav": "Audio",
    ".flac": "Audio",
    ".aac": "Audio",
    ".ogg": "Audio",
    ".wma": "Audio",
    ".m4a": "Audio",
    ".opus": "Audio",
    ".aiff": "Audio",
    # Video
    ".mp4": "Video",
    ".mkv": "Video",
    ".avi": "Video",
    ".mov": "Video",
    ".wmv": "Video",
    ".flv": "Video",
    ".webm": "Video",
    ".m4v": "Video",
    ".mpeg": "Video",
    ".mpg": "Video",
    # Code
    ".py": "Code",
    ".js": "Code",
    ".ts": "Code",
    ".jsx": "Code",
    ".tsx": "Code",
    ".html": "Code",
    ".css": "Code",
    ".scss": "Code",
    ".sass": "Code",
    ".less": "Code",
    ".json": "Code",
    ".xml": "Code",
    ".yaml": "Code",
    ".yml": "Code",
    ".toml": "Code",
    ".ini": "Code",
    ".cfg": "Code",
    ".sh": "Code",
    ".bat": "Code",
    ".ps1": "Code",
    ".sql": "Code",
    ".c": "Code",
    ".cpp": "Code",
    ".h": "Code",
    ".hpp": "Code",
    ".java": "Code",
    ".rs": "Code",
    ".go": "Code",
    ".rb": "Code",
    ".php": "Code",
    ".swift": "Code",
    ".kt": "Code",
    ".scala": "Code",
    ".lua": "Code",
    ".r": "Code",
    ".dockerfile": "Code",
    ".env": "Code",
    # Torrents
    ".torrent": "Torrents",
    ".magnet": "Torrents",
    # Archives
    ".zip": "Archives",
    ".rar": "Archives",
    ".7z": "Archives",
    ".tar": "Archives",
    ".gz": "Archives",
    ".bz2": "Archives",
    ".xz": "Archives",
    ".zst": "Archives",
    ".iso": "DiskImages",
    ".img": "DiskImages",
    ".dmg": "DiskImages",
    ".vhd": "DiskImages",
    ".vhdx": "DiskImages",
    ".vmdk": "DiskImages",
}

# sinônimos de categorias que o usuário pode passar no CLI
CATEGORY_ALIASES = {
    "images": "Images",
    "image": "Images",
    "img": "Images",
    "docs": "Documents",
    "documents": "Documents",
    "document": "Documents",
    "audio": "Audio",
    "audios": "Audio",
    "music": "Audio",
    "musics": "Audio",
    "video": "Video",
    "videos": "Video",
    "code": "Code",
    "codes": "Code",
    "torrent": "Torrents",
    "torrents": "Torrents",
    "archives": "Archives",
    "archive": "Archives",
    "diskimages": "DiskImages",
    "disk": "DiskImages",
    "others": "Others",
    "other": "Others",
}


def classify(filename: str) -> str:
    """Retorna a categoria de um arquivo baseado na extensão.

    Tenta primeiro pelo mimetype (mais preciso), depois pelo mapa de extensões.
    Se não encaixar em nada, retorna 'Others'.
    """
    import os

    _name, ext = os.path.splitext(filename)
    ext = ext.lower()

    # tenta MIME first (mais robusto pra alguns casos)
    mime_type, _ = mimetypes.guess_type(filename)
    if mime_type:
        major = mime_type.split("/")[0]
        mime_to_cat = {
            "image": "Images",
            "video": "Video",
            "audio": "Audio",
            "text": "Documents",
        }
        if major in mime_to_cat:
            return mime_to_cat[major]

    # fallback: mapa de extensões
    return EXTENSION_MAP.get(ext, "Others")


def normalize_category(cat: str) -> str | None:
    """Normaliza um nome de categoria vindo do CLI (case-insensitive, alias-friendly).

    Retorna o nome canônico ou None se não reconhecer.
    """
    return CATEGORY_ALIASES.get(cat.lower().strip())


def get_all_categories() -> list[str]:
    """Retorna todas as categorias conhecidas."""
    return sorted(set(EXTENSION_MAP.values()))
