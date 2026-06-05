from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from agents.prompt_agent import generate_prompts
from agents.revision_agent import revise_prompt
from generator.image_gen import build_full_prompt, generate_image
from state.manager import (
    init_state, save_state, load_state,
    update_story_status, update_panel_status,
    get_panel, complete_panel_generation,
    add_revision_version, complete_revision
)
from workspace.handler import get_output_path, save_image, get_latest_existing_image
from workspace.reference import build_reference_images
from config import OUTPUT_DIR, CHARACTER_REF, STYLE_REF
from utils.logger import get_logger

log = get_logger(__name__)
console = Console()


@click.group()
def cli():
    pass


# ── generate ──────────────────────────────────────────────────────────────────

@cli.command()
@click.argument("story_file")
def generate(story_file):
    """读取故事文件，生成所有格子图像。支持断点续传。"""
    story_text = Path(story_file).read_text(encoding="utf-8")
    story_id   = Path(story_file).stem
    state_path = OUTPUT_DIR / story_id / "state.json"

    log.info(f"[generate] 开始处理: {story_file}")

    if state_path.exists():
        # 断点续传：跳过 Claude 提示词生成，从上次中断处继续
        state = load_state(story_id)
        log.info(f"[generate] 检测到已有 state.json，断点续传: id={story_id}")
        if state["status"] == "in_revision":
            console.print(f"[green]{story_id} 已全部生成完毕，无需续传。[/green]")
            return
    else:
        # 全新流程
        claude_output = generate_prompts(story_text)
        state = init_state(claude_output, story_id)
        save_state(state)
        log.info(f"[generate] state.json 初始化完成, id={story_id}")

    update_story_status(state, "generating")

    for panel in state["panels"]:
        if panel["status"] == "generated":
            log.info(f"[generate] {panel['scene']} 已生成，跳过")
            continue
        _generate_one_panel(state, panel)

    update_story_status(state, "in_revision")
    console.print(f"[green]全部格子生成完毕 → {story_id}[/green]")


def _generate_one_panel(state: dict, panel: dict):
    scene = panel["scene"]
    image_prompt = panel["versions"][0]["image_prompt"]
    version = "v0"

    update_panel_status(state, scene, "generating")

    ref_images = build_reference_images(state, panel)
    full_prompt, all_images = build_full_prompt(image_prompt, ref_images)

    image_bytes = generate_image(full_prompt, all_images)

    output_path = get_output_path(state["id"], scene, version)
    save_image(image_bytes, output_path)
    complete_panel_generation(state, scene, str(output_path))


# ── revise ────────────────────────────────────────────────────────────────────

@cli.command()
@click.option("--story", required=True, help="故事 ID，如 story_001")
@click.option("--scene", required=True, help="要修改的格子，如 scene-02")
@click.option("--feedback", required=True, help="修改意见（中文自由描述）")
def revise(story, scene, feedback):
    """对某一格提出修改意见，重新生成该格。"""
    log.info(f"[revise] story={story}, scene={scene}, feedback={feedback}")

    state = load_state(story)
    panel = get_panel(state, scene)

    current_image = get_latest_existing_image(panel)
    if not current_image:
        console.print(f"[red]找不到 {scene} 的图片，请先运行 generate。[/red]")
        return

    # Claude 多模态：读当前图 + 修改意见 → 新提示词
    new_prompt = revise_prompt(panel, feedback, current_image)

    # 追加新版本到 state
    next_version = f"v{len(panel['versions'])}"
    add_revision_version(state, scene, new_prompt, feedback, current_image)

    # 重新生成图片（固定2张参考图 + 当前格最新版作基底）
    ref_images = [CHARACTER_REF, STYLE_REF]
    full_prompt, all_images = build_full_prompt(new_prompt, ref_images, base_image=current_image)

    image_bytes = generate_image(full_prompt, all_images)

    output_path = get_output_path(story, scene, next_version)
    save_image(image_bytes, output_path)
    complete_revision(state, scene, str(output_path))

    console.print(f"[green]{scene} 修改完成 → {output_path}[/green]")


# ── status ────────────────────────────────────────────────────────────────────

@cli.command()
@click.argument("story_id")
def status(story_id):
    """查看故事所有格子的当前状态。"""
    state = load_state(story_id)

    table = Table(title=f"{story_id} | {state['script']}")
    table.add_column("格子")
    table.add_column("场景")
    table.add_column("状态")
    table.add_column("当前版本")
    table.add_column("版本数")

    for p in state["panels"]:
        table.add_row(
            p["scene"],
            p["scene_location"],
            p["status"],
            p["current_version"] or "-",
            str(len(p["versions"]))
        )

    console.print(table)
    console.print(f"\n故事状态: [bold]{state['status']}[/bold]")


if __name__ == "__main__":
    cli()
