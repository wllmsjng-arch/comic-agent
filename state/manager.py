import json
from pathlib import Path

from config import OUTPUT_DIR
from utils.logger import get_logger

log = get_logger(__name__)


def init_state(claude_output: dict, story_id: str) -> dict:
    state = {
        "id": story_id,               # 来自文件名，不使用 Claude 输出的 id 字段
        "script": claude_output["script"],
        "status": "pending",
        "panels": []
    }
    for p in claude_output["panels"]:
        state["panels"].append({
            "scene": p["scene"],
            "scene_location": p["scene_location"],
            "status": "pending",
            "current_version": None,
            "versions": [
                {
                    "version": "v0",
                    "image_prompt": p["image_prompt"],
                    "output_path": None
                }
            ]
        })
    return state


def save_state(state: dict):
    path = OUTPUT_DIR / state["id"] / "state.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    log.debug(f"[state] 写入 {path}")


def load_state(story_id: str) -> dict:
    path = OUTPUT_DIR / story_id / "state.json"
    state = json.loads(path.read_text(encoding="utf-8"))
    log.debug(f"[state] 读取 {path}")
    return state


def get_panel(state: dict, scene: str) -> dict:
    for p in state["panels"]:
        if p["scene"] == scene:
            return p
    raise ValueError(f"找不到格子: {scene}")


def update_story_status(state: dict, status: str):
    state["status"] = status
    save_state(state)
    log.info(f"[state] 故事状态 → {status}")


def update_panel_status(state: dict, scene: str, status: str):
    panel = get_panel(state, scene)
    panel["status"] = status
    save_state(state)
    log.info(f"[state] {scene} → {status}")


def complete_panel_generation(state: dict, scene: str, output_path: str):
    panel = get_panel(state, scene)
    panel["status"] = "generated"
    panel["current_version"] = "v0"
    panel["versions"][0]["output_path"] = output_path
    save_state(state)
    log.info(f"[state] {scene} 完成, path={output_path}")


def add_revision_version(
    state: dict, scene: str, new_prompt: str, feedback: str, base_path: Path
):
    panel = get_panel(state, scene)
    next_v = f"v{len(panel['versions'])}"
    panel["versions"].append({
        "version": next_v,
        "image_prompt": new_prompt,
        "output_path": None,
        "user_feedback": feedback,
        "base_image_path": str(base_path)
    })
    panel["status"] = "generating"
    save_state(state)
    log.info(f"[state] {scene} 追加 {next_v}, base={base_path.name}")


def complete_revision(state: dict, scene: str, output_path: str):
    panel = get_panel(state, scene)
    latest_v = panel["versions"][-1]
    latest_v["output_path"] = output_path
    panel["status"] = "generated"
    panel["current_version"] = latest_v["version"]
    save_state(state)
    log.info(f"[state] {scene} 修改完成, current={latest_v['version']}, path={output_path}")
