"""简历纯文本 -> 结构化章节。零依赖，只做规则切分。

设计取舍：线上解析由第三方服务完成，失败时才走这里。既然是兜底，
就不能再引入模型和外部依赖——只用关键词边界切章节，宁可丢细节，也要保证一定能返回结果。
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

PHONE = re.compile(r"1[3-9]\d{9}")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

SECTION_TITLES = (
    "教育经历",
    "工作经历",
    "实习经历",
    "项目经历",
    "技能特长",
    "技能",
    "荣誉奖项",
    "获奖",
    "自我评价",
    "求职意向",
    "基本信息",
)


def parse(text: str) -> dict:
    lines = [line.strip() for line in (text or "").splitlines() if line.strip()]
    if not lines:
        return {"errorMessage": "未从文件中提取到文本"}
    return {
        "BASIC_INFO": {
            "name": lines[0] if len(lines[0]) <= 20 else "",
            "phone": _first(text, PHONE),
            "email": _first(text, EMAIL),
        },
        "SKILLS": section(text, "技能") or section(text, "技能特长"),
        "EDUCATION": section(text, "教育经历"),
        "WORK_EXPERIENCE": section(text, "工作经历"),
        "INTERNSHIP_EXPERIENCE": section(text, "实习经历"),
        "PROJECT_EXPERIENCE": section(text, "项目经历"),
        "AWARDS": section(text, "获奖") or section(text, "荣誉奖项"),
        "SELF_EVALUATION": section(text, "自我评价"),
    }


def section(text: str, title: str) -> list[str]:
    """从标题行开始收集，遇到下一个章节标题或冒号结尾的行就停。

    「无冒号标题」是线上真实踩到的坑：简历里写「教育经历」而不是「教育经历：」，
    如果只用冒号判断边界，后面的实习经历会被吞进教育经历里。
    """
    out: list[str] = []
    active = False
    for line in (text or "").splitlines():
        line = line.strip()
        if not line:
            continue
        if not active:
            if title in line:
                active = True
                rest = line.split(title, 1)[-1].strip("：: ")
                if rest:
                    out.append(rest)
            continue
        if _is_boundary(line, title):
            break
        out.append(line)
    return out


def _is_boundary(line: str, current: str) -> bool:
    if line.endswith("：") or line.endswith(":"):
        return True
    return any(t != current and line.startswith(t) for t in SECTION_TITLES)


def _first(text: str, pattern: re.Pattern) -> str | None:
    match = pattern.search(text or "")
    return match.group() if match else None


def main(argv: list[str] | None = None) -> int:
    cli = argparse.ArgumentParser(
        description="把简历纯文本按章节切分并输出 JSON。"
    )
    cli.add_argument(
        "path",
        nargs="?",
        help="UTF-8 文本文件；省略或传入 - 时从标准输入读取。",
    )
    args = cli.parse_args(argv)

    try:
        if args.path and args.path != "-":
            text = Path(args.path).read_text(encoding="utf-8")
        else:
            text = sys.stdin.read()
    except OSError as exc:
        print(f"无法读取输入：{exc}", file=sys.stderr)
        return 2

    print(json.dumps(parse(text), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
