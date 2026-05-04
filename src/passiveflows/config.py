import json
from pathlib import Path


def load_config(path: str) -> dict:
    p = Path(path)
    suffix = p.suffix.lower()
    text = p.read_text(encoding="utf-8")
    if suffix == ".json":
        return json.loads(text)
    if suffix in {".yml", ".yaml"}:
        try:
            import yaml  # type: ignore
        except ImportError as exc:
            raise RuntimeError("YAML config requested but PyYAML is not installed. Use JSON config for Sprint 1A.") from exc
        return yaml.safe_load(text)
    raise ValueError(f"Unsupported config format: {suffix}")
