from __future__ import annotations
import json
from pathlib import Path

WORKFLOW_DIR = Path(__file__).parent / "definitions"

def get_workflow(name: str) -> dict:
    path = WORKFLOW_DIR / f"{name}.json"
    if not path.exists():
        raise FileNotFoundError(f"Workflow not found: {name}")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def list_workflows() -> list[str]:
    WORKFLOW_DIR.mkdir(parents=True, exist_ok=True)
    return [f.stem for f in WORKFLOW_DIR.glob("*.json")]

def save_workflow(name: str, definition: dict):
    WORKFLOW_DIR.mkdir(parents=True, exist_ok=True)
    path = WORKFLOW_DIR / f"{name}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(definition, f, ensure_ascii=False, indent=2)

DEMO_WORKFLOW = {
    "name": "demo",
    "description": "演示工作流：文件整理与统计",
    "tasks": [
        {
            "id": "scan",
            "name": "扫描目录",
            "description": "扫描目标目录中的所有文件",
            "tool": "file_list",
            "params": {"directory": "."},
            "depends_on": [],
        },
        {
            "id": "analyze",
            "name": "分析文件类型",
            "description": "根据扩展名对文件进行分类统计",
            "tool": None,
            "params": {},
            "depends_on": ["scan"],
        },
        {
            "id": "report",
            "name": "生成报告",
            "description": "生成文件统计报告",
            "tool": "file_write",
            "params": {"path": "./output/report.json", "content": ""},
            "depends_on": ["analyze"],
        },
    ],
}
