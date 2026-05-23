from __future__ import annotations
import json
import csv
from pathlib import Path
from collections import Counter

async def data_process(
    input_path: str,
    operations: list[str],
    output_path: str = None
) -> dict:
    data = await _load_data(input_path)

    for op in operations:
        if op == "deduplicate":
            seen = set()
            unique = []
            for item in data:
                key = json.dumps(item, sort_keys=True)
                if key not in seen:
                    seen.add(key)
                    unique.append(item)
            data = unique
        elif op == "sort_by_key":
            data.sort(key=lambda x: str(x))
        elif op == "flatten":
            flat = []
            for item in data:
                if isinstance(item, dict):
                    flat.extend(item.values())
                else:
                    flat.append(item)
            data = flat

    if output_path:
        await _save_data(data, output_path)

    return {"count": len(data), "sample": data[:5]}

async def csv_analyze(path: str) -> dict:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {path}")

    with open(p, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        return {"rows": 0, "columns": []}

    columns = list(rows[0].keys())
    stats = {}
    for col in columns:
        values = [r[col] for r in rows if r.get(col)]
        stats[col] = {
            "count": len(values),
            "unique": len(set(values)),
            "sample": values[:3],
        }

    return {"rows": len(rows), "columns": columns, "stats": stats}

async def json_transform(
    input_path: str,
    mapping: dict,
    output_path: str = None
) -> dict:
    with open(input_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, list):
        result = []
        for item in data:
            transformed = {}
            for new_key, old_key in mapping.items():
                transformed[new_key] = item.get(old_key)
            result.append(transformed)
    else:
        result = {mapping.get(k, k): v for k, v in data.items()}

    if output_path:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

    return {"count": len(result) if isinstance(result, list) else 1, "sample": str(result)[:500]}

async def _load_data(path: str) -> list:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {path}")

    if p.suffix == ".json":
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else [data]
    elif p.suffix == ".csv":
        with open(p, "r", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    else:
        raise ValueError(f"Unsupported file type: {p.suffix}")

async def _save_data(data, path: str):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)

    if p.suffix == ".json":
        with open(p, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    elif p.suffix == ".csv" and isinstance(data, list) and data:
        with open(p, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
