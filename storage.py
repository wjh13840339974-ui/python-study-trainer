import json
from pathlib import Path
from typing import Any


def read_json_safely(file_path: Path, default_value: Any) -> tuple[Any, str]:
    """安全读取 JSON；文件不存在或损坏时返回默认值和状态说明。"""
    try:
        if not file_path.exists():
            write_json_safely(file_path, default_value)
            return default_value, "created"

        with file_path.open("r", encoding="utf-8") as file:
            return json.load(file), "ok"
    except json.JSONDecodeError:
        return default_value, "invalid_json"
    except Exception:
        return default_value, "read_error"


def write_json_safely(file_path: Path, data: Any) -> bool:
    """安全写入 JSON；写入失败时返回 False，避免页面红屏。"""
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False


def repair_json_file(file_path: Path, default_value: Any) -> bool:
    """用默认结构重建 JSON 文件。"""
    return write_json_safely(file_path, default_value)
