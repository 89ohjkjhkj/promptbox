"""Storage layer for PromptBox - JSON-based local storage."""

import json
import os
from pathlib import Path
from typing import List, Optional
from datetime import datetime
import uuid

DATA_DIR = Path.home() / ".promptbox"
DATA_FILE = DATA_DIR / "prompts.json"


def _ensure_data_dir():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        DATA_FILE.write_text(json.dumps({"prompts": []}, indent=2))


def load_all() -> List[dict]:
    _ensure_data_dir()
    data = json.loads(DATA_FILE.read_text())
    return data.get("prompts", [])


def save_all(prompts: List[dict]):
    _ensure_data_dir()
    DATA_FILE.write_text(json.dumps({"prompts": prompts}, indent=2, ensure_ascii=False))


def add_prompt(title: str, content: str, tags: List[str] = None, description: str = "") -> dict:
    prompts = load_all()
    prompt = {
        "id": str(uuid.uuid4())[:8],
        "title": title,
        "content": content,
        "description": description,
        "tags": tags or [],
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
        "use_count": 0,
    }
    prompts.append(prompt)
    save_all(prompts)
    return prompt


def get_prompt(prompt_id: str) -> Optional[dict]:
    for p in load_all():
        if p["id"] == prompt_id:
            return p
    return None


def delete_prompt(prompt_id: str) -> bool:
    prompts = load_all()
    new_prompts = [p for p in prompts if p["id"] != prompt_id]
    if len(new_prompts) == len(prompts):
        return False
    save_all(new_prompts)
    return True


def update_prompt(prompt_id: str, **kwargs) -> Optional[dict]:
    prompts = load_all()
    for p in prompts:
        if p["id"] == prompt_id:
            for k, v in kwargs.items():
                if k in p:
                    p[k] = v
            p["updated_at"] = datetime.now().isoformat()
            save_all(prompts)
            return p
    return None


def search_prompts(query: str) -> List[dict]:
    query = query.lower()
    results = []
    for p in load_all():
        if (
            query in p["title"].lower()
            or query in p["content"].lower()
            or query in p.get("description", "").lower()
            or any(query in t.lower() for t in p.get("tags", []))
        ):
            results.append(p)
    return results


def increment_use(prompt_id: str):
    prompts = load_all()
    for p in prompts:
        if p["id"] == prompt_id:
            p["use_count"] = p.get("use_count", 0) + 1
            p["updated_at"] = datetime.now().isoformat()
    save_all(prompts)


def fill_variables(content: str, variables: dict) -> str:
    """Replace {{variable}} placeholders with actual values."""
    for key, value in variables.items():
        content = content.replace(f"{{{{{key}}}}}", value)
    return content


def export_prompts(path: str):
    prompts = load_all()
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"version": "1.0", "prompts": prompts}, f, indent=2, ensure_ascii=False)


def import_prompts(path: str) -> int:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    imported = data.get("prompts", [])
    existing = load_all()
    existing_ids = {p["id"] for p in existing}
    new_count = 0
    for p in imported:
        if p["id"] not in existing_ids:
            existing.append(p)
            new_count += 1
    save_all(existing)
    return new_count
