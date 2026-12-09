"""README 목차를 분야별 폴더의 마크다운 파일로부터 다시 만든다.

- 최상위 폴더 하나가 분야 하나다. 점으로 시작하는 폴더와 tools 는 건너뛴다.
- 파일 제목은 첫 번째 `# ` 줄, 없으면 파일 이름.
- README 의 TOC 표식 사이만 바꾼다. 표식이 없으면 아무것도 쓰지 않고 실패한다.
"""
import sys
from pathlib import Path
from urllib.parse import quote

START = "<!-- TOC:START -->"
END = "<!-- TOC:END -->"
SKIP_DIRS = {"tools"}


def title_of(path: Path) -> str:
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem


def collect(root: Path) -> dict[str, list[tuple[str, str]]]:
    entries: dict[str, list[tuple[str, str]]] = {}
    for d in sorted(p for p in root.iterdir() if p.is_dir()):
        if d.name.startswith(".") or d.name in SKIP_DIRS:
            continue
        items = [
            (title_of(f), f.relative_to(root).as_posix())
            for f in d.rglob("*.md")
        ]
        if items:
            entries[d.name] = sorted(items, key=lambda t: t[0].lower())
    return entries


def render(entries: dict[str, list[tuple[str, str]]]) -> str:
    total = sum(len(v) for v in entries.values())
    lines = [f"총 {total}개"]
    for category, items in entries.items():
        lines += ["", f"### {category} ({len(items)})", ""]
        lines += [f"- [{title}]({quote(path)})" for title, path in items]
    return "\n".join(lines)


def update(readme_text: str, toc: str) -> str:
    start = readme_text.find(START)
    end = readme_text.find(END)
    if start < 0 or end < 0 or end < start:
        raise ValueError("README 에 TOC 표식이 없습니다")
    return readme_text[: start + len(START)] + "\n" + toc + "\n" + readme_text[end:]


def main(root: Path) -> int:
    readme = root / "README.md"
    old = readme.read_text(encoding="utf-8")
    try:
        new = update(old, render(collect(root)))
    except ValueError as e:
        print(e, file=sys.stderr)
        return 1
    if new != old:
        readme.write_text(new, encoding="utf-8")
        print("README 목차 갱신")
    return 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")))
