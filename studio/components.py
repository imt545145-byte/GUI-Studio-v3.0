"""Portable GUI Studio component bundles."""
import json
from pathlib import Path
from .model import Node

COMPONENT_FORMAT = "GUIStudioComponent"

def save_component(node, path):
    data = {"format": COMPONENT_FORMAT, "version": 1, "name": node.name, "node": node.to_dict()}
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def load_component(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if data.get("format") != COMPONENT_FORMAT:
        raise ValueError("ليس ملف Component صالحًا")
    return Node.from_dict(data["node"])
