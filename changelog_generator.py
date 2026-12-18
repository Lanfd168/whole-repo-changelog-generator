#!/usr/bin/env python3
"""Savant 全库 Changelog 生成器（公开小工具骨架）。

用法:
  # 1) 先干跑: 只统计文件、生成提示词包, 不联网、不花额度
  python3 changelog_generator.py --repo /path/to/public-repo --dry-run

  # 2) 极小额度验证 key 与免费额度是否真能用 (只发一句话)
  SUBQ_API_KEY=你的key python3 changelog_generator.py --ping

  # 3) 正式生成 (确认免费额度可用后再跑)
  SUBQ_API_KEY=你的key python3 changelog_generator.py --repo /path/to/public-repo --out CHANGELOG-draft.md

安全规矩:
  - key 只从环境变量 SUBQ_API_KEY 读取, 不写进代码、不打印、不存文件。
  - 只对公开仓库使用; 不要拿私有/专有源码跑, 也不要把私有源码发到公开仓库。
  - 调用按 Savant 标价收费 (约 $0.10/百万输入 token); 先 dry-run 看规模再正式跑。
"""
import argparse
import json
import os
import sys
import urllib.request
from pathlib import Path

API_URL = "https://api.subq.ai/v1/responses"
MODEL = "subq-savant-1.4"
TEXT_SUFFIXES = {".py", ".js", ".ts", ".tsx", ".jsx", ".md", ".txt", ".json",
                 ".yaml", ".yml", ".toml", ".html", ".css", ".rs", ".go", ".java"}
SKIP_DIRS = {".git", "node_modules", "dist", "build", "__pycache__", ".next",
             ".venv", "venv", ".idea", ".vscode"}
# Never pack credential-looking files into a prompt, even from a public repo.
SECRET_NAME_PARTS = (".env", "credential", "secret", "private_key", "id_rsa")
SECRET_SUFFIXES = {".pem", ".key", ".p12", ".pfx"}
MAX_FILE_BYTES = 200_000
MAX_TOTAL_CHARS = 3_500_000  # 留余量, 不顶满 4M 上下文


def collect_files(repo_path: Path):
    collected = []
    total_characters = 0
    for file_path in sorted(repo_path.rglob("*")):
        if not file_path.is_file():
            continue
        if any(part in SKIP_DIRS for part in file_path.parts):
            continue
        lower_name = file_path.name.lower()
        if file_path.suffix.lower() in SECRET_SUFFIXES:
            continue
        if any(part in lower_name for part in SECRET_NAME_PARTS):
            continue
        if file_path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if file_path.stat().st_size > MAX_FILE_BYTES:
            continue
        try:
            file_text = file_path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if total_characters + len(file_text) > MAX_TOTAL_CHARS:
            print(f"已达字符上限, 跳过剩余文件 (当前 {total_characters} 字符)", file=sys.stderr)
            break
        relative_path = file_path.relative_to(repo_path)
        collected.append((str(relative_path), file_text))
        total_characters += len(file_text)
    return collected, total_characters


def build_prompt(collected_files):
    sections = [
        "你是一名发布说明编辑。下面是一个公开代码仓库的全部主要文本文件。",
        "请输出一份 Markdown 变更说明草稿: 按功能模块分组, 每组写清做了什么、",
        "影响哪些文件、用户能感知到的变化。没有依据的地方标「待确认」, 不要编造版本号或日期。",
        "",
    ]
    for relative_path, file_text in collected_files:
        sections.append(f"\n===== 文件: {relative_path} =====\n")
        sections.append(file_text)
    return "\n".join(sections)


def call_savant(prompt_text: str) -> str:
    api_key = os.environ.get("SUBQ_API_KEY", "").strip()
    if not api_key:
        raise SystemExit("没有读到环境变量 SUBQ_API_KEY。不要把 key 发到聊天里, 在自己终端里设置后再跑。")
    request_body = json.dumps({"model": MODEL, "input": prompt_text}).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=request_body,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=300) as response:
        response_data = json.loads(response.read().decode("utf-8"))
    if isinstance(response_data.get("output_text"), str):
        return response_data["output_text"]
    # 兼容 Responses API 的 output 数组结构
    text_parts = []
    for output_item in response_data.get("output", []):
        for content_item in output_item.get("content", []):
            if isinstance(content_item.get("text"), str):
                text_parts.append(content_item["text"])
    if text_parts:
        return "\n".join(text_parts)
    raise SystemExit(f"接口返回里没找到文本字段, 原始结构键: {list(response_data.keys())}")


def main():
    parser = argparse.ArgumentParser(description="Savant 全库 Changelog 生成器")
    parser.add_argument("--repo", help="公开仓库的本地目录")
    parser.add_argument("--out", default="CHANGELOG-draft.md", help="输出 Markdown 路径")
    parser.add_argument("--dry-run", action="store_true", help="只统计并写提示词包, 不联网")
    parser.add_argument("--ping", action="store_true", help="只发一句话验证 key 与额度")
    arguments = parser.parse_args()

    if arguments.ping:
        print(call_savant("只回复两个字: 可用"))
        return
    if not arguments.repo:
        parser.error("需要 --repo 指定公开仓库目录, 或用 --ping 先验证")
    repo_path = Path(arguments.repo).expanduser().resolve()
    if not repo_path.is_dir():
        raise SystemExit(f"目录不存在: {repo_path}")
    collected_files, total_characters = collect_files(repo_path)
    print(f"收集到 {len(collected_files)} 个文本文件, 共 {total_characters} 字符")
    if not collected_files:
        raise SystemExit("没有收集到文本文件, 检查目录是否正确")
    prompt_text = build_prompt(collected_files)
    if arguments.dry_run:
        prompt_path = Path("prompt-bundle.txt")
        prompt_path.write_text(prompt_text, encoding="utf-8")
        print(f"干跑完成, 提示词包已写到 {prompt_path} (未联网、未花额度)")
        return
    changelog_text = call_savant(prompt_text)
    Path(arguments.out).write_text(changelog_text, encoding="utf-8")
    print(f"已生成 {arguments.out}")


if __name__ == "__main__":
    main()
