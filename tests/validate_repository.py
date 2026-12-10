"""验证候选仓库的 UTF-8、空白、末尾换行和 Markdown 相对链接。"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
TEXT_NAMES = {".gitattributes", ".gitignore"}
TEXT_SUFFIXES = {".json", ".md", ".py", ".yaml", ".yml"}
LINK_PATTERN = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")


def text_files() -> list[Path]:
    return sorted(
        path
        for path in ROOT.rglob("*")
        if path.is_file()
        and ".git" not in path.parts
        and path.relative_to(ROOT).parts[0] != "tmp"
        and (path.name in TEXT_NAMES or path.suffix.lower() in TEXT_SUFFIXES)
    )


def relative_link_failures(path: Path, text: str) -> list[str]:
    failures = []
    fenced = False
    for line_number, line in enumerate(text.splitlines(), start=1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        for match in LINK_PATTERN.finditer(line):
            raw_target = match.group(1).strip().split(maxsplit=1)[0].strip("<>")
            target = unquote(raw_target.split("#", maxsplit=1)[0])
            if not target or target.startswith(("http://", "https://", "codex://", "/")):
                continue
            if re.match(r"^[A-Za-z]:[\\/]", target):
                continue
            resolved = (path.parent / target).resolve()
            if not resolved.exists():
                failures.append(
                    f"{path.relative_to(ROOT)}:{line_number}: missing link {raw_target}"
                )
    return failures


def main() -> int:
    failures = []
    checked = text_files()
    for path in checked:
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as error:
            failures.append(f"{path.relative_to(ROOT)}: invalid UTF-8: {error}")
            continue

        if text and not text.endswith("\n"):
            failures.append(f"{path.relative_to(ROOT)}: missing final newline")
        for line_number, line in enumerate(text.splitlines(), start=1):
            if line.rstrip(" \t") != line:
                failures.append(
                    f"{path.relative_to(ROOT)}:{line_number}: trailing whitespace"
                )
        if path.suffix.lower() == ".md":
            failures.extend(relative_link_failures(path, text))

    if failures:
        print("REPOSITORY_VALIDATION_FAIL")
        for failure in failures:
            print(failure)
        return 1

    print(f"REPOSITORY_VALIDATION_PASS files={len(checked)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
