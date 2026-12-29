"""Local checkpoint storage. Read one UTF-8 JSON object from stdin for save."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
from datetime import datetime


def require(ok, message):
    if not ok:
        raise ValueError(message)


def safe(path, directory=False):
    try:
        info = path.lstat()
    except FileNotFoundError:
        return
    require(not stat.S_ISLNK(info.st_mode) and
            not getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT,
            f"拒绝链接或重解析点 {path}")
    if directory:
        require(stat.S_ISDIR(info.st_mode), f"需要目录 {path}")
    else:
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, f"需要独立普通文件 {path}")


def inspect(folder, owned=False):
    history = folder / "history"
    safe(folder, True)
    safe(history, True)
    pending = folder / "CURRENT.pending"
    safe(pending)
    require(owned or not pending.exists(), "存在 CURRENT.pending，请核对未完成的存档")
    digest = hashlib.sha256()
    version = 0
    for name in ("CURRENT.md", "DECISIONS.md", "PROGRESS.md"):
        path = folder / name
        safe(path)
        if path.exists():
            data = path.read_bytes()
            data.decode("utf-8-sig")
            digest.update(name.encode() + hashlib.sha256(data).digest())
    if history.exists():
        for path in sorted(history.iterdir()):
            digest.update(os.fsencode(path.name) + b"\0")
            match = re.search(r"_v(\d+)", path.name, re.I)
            if match:
                version = max(version, int(match[1]))
    return digest.hexdigest(), version


def create(path, data):
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    require(path.read_bytes() == data, f"写入校验失败 {path}")


def save(folder, payload):
    require(isinstance(payload, dict) and set(payload) == {"expected", "current", "decisions", "progress"}
            and all(isinstance(s, str) for s in payload.values()), "需要四个字符串字段")
    body = payload["current"].strip()
    require(body, "交接正文为空")
    history = folder / "history"
    current = folder / "CURRENT.md"
    pending = folder / "CURRENT.pending"
    stamp = datetime.now().astimezone()
    state, number = inspect(folder)
    require(state == payload["expected"], "记录已变化，请重新读取")
    label = f"{stamp:%Y-%m-%d_%H%M}_v{number+1:04d}"
    header = f"{stamp.isoformat(timespec='seconds')} · v{number+1:04d}"
    content = f"<!-- {header} -->\n{body}\n".encode()
    history.mkdir(parents=True, exist_ok=True)
    # Exclusive creation serializes writers. Leave pending for inspection on failure.
    create(pending, content)
    original = current.read_bytes() if current.exists() else None
    require(inspect(folder, owned=True)[0] == state, "写入前记录已变化")
    if original is not None:
        create(history / (label + "_before.md"), original)
    snapshot = history / (label + ".md")
    create(snapshot, content)
    for key in ("decisions", "progress"):
        path = folder / (key.upper() + ".md")
        fragment = payload[key].strip()
        before = path.read_bytes() if path.exists() else b""
        extra = b"" if before else f"# {key.upper()}\n".encode()
        if fragment:
            extra += f"\n## {header}\n\n{fragment}\n".encode()
        if extra:
            with path.open("ab") as stream:
                stream.write(extra)
                stream.flush()
                os.fsync(stream.fileno())
        require(path.read_bytes() == before + extra, f"日志校验失败 {path}")
    require(pending.read_bytes() == content, "待写入内容已变化")
    safe(current)
    require((current.read_bytes() if current.exists() else None) == original, "CURRENT 已变化")
    os.replace(pending, current)
    require(current.read_bytes() == snapshot.read_bytes() == content, "快照不一致")
    print(snapshot)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["status", "save"])
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    try:
        require(args.root.is_absolute() and args.root.is_dir(), "请指定已存在的项目绝对路径")
        folder = args.root.resolve(strict=True) / "AI交接记录"
        if args.mode == "status":
            print(inspect(folder)[0])
        else:
            save(folder, json.loads(sys.stdin.buffer.read().decode("utf-8-sig")))
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
