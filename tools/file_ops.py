from __future__ import annotations
import os
import shutil
from pathlib import Path

async def file_read(path: str, encoding: str = "utf-8") -> str:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {path}")
    if p.stat().st_size > 10 * 1024 * 1024:
        raise ValueError("File too large (max 10MB)")
    return p.read_text(encoding=encoding)

async def file_write(path: str, content: str, encoding: str = "utf-8") -> str:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding=encoding)
    return f"Written to {path}"

async def file_list(directory: str, pattern: str = "*") -> list[dict]:
    p = Path(directory)
    if not p.exists():
        raise FileNotFoundError(f"Directory not found: {directory}")

    results = []
    for item in p.glob(pattern):
        stat = item.stat()
        results.append({
            "name": item.name,
            "path": str(item),
            "type": "directory" if item.is_dir() else "file",
            "size": stat.st_size,
            "modified": stat.st_mtime,
        })
    return sorted(results, key=lambda x: x["name"])

async def file_move(source: str, destination: str) -> str:
    src = Path(source)
    dst = Path(destination)

    if not src.exists():
        raise FileNotFoundError(f"Source not found: {source}")

    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(dst))
    return f"Moved {source} to {destination}"
