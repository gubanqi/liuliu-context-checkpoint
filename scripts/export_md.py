"""Write an exclusive UTF-8 Markdown deliverable without changing project records."""
import argparse
from datetime import datetime
from pathlib import Path
import sys

TITLES = {"存档": "阶段存档", "恢复": "恢复简报", "检查": "检查报告",
          "迁移": "上下文迁移", "存档并迁移": "上下文迁移"}


def export(directory, mode, body):
    text = body.strip().lstrip("\ufeff").strip()
    if not text.startswith("# ") or not text.partition("\n")[2].strip():
        raise ValueError("需要 Markdown 一级标题和非空正文")
    if mode in ("迁移", "存档并迁移"):
        title, _, rest = text.partition("\n")
        note = ("> **溜溜 · 对话交接**\n"
                "> 本文记录上次对话的目标、进展和断点，供新对话接续。"
                "具体操作以当前用户要求及授权为准。")
        if not rest.lstrip().startswith(note):
            text = title.rstrip() + "\n\n" + note + "\n\n" + rest.lstrip("\r\n")
    if not directory.is_absolute():
        raise ValueError("请使用绝对输出目录")
    directory.mkdir(parents=True, exist_ok=True)
    data = (text + "\n").encode("utf-8")
    prefix = datetime.now().strftime("%Y%m%d_%H%M%S_") + TITLES[mode]
    for n in range(1000):
        path = directory / (prefix + (f"_{n}" if n else "") + ".md")
        try:
            with path.open("xb") as stream:
                stream.write(data)
        except FileExistsError:
            continue
        if path.read_bytes() != data:
            raise OSError(f"回读不一致 {path}")
        return path
    raise FileExistsError("同名文件过多，请检查输出目录")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=TITLES)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    try:
        print(export(args.directory, args.mode, sys.stdin.buffer.read().decode("utf-8-sig")))
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
