"""Su Takibi: a small test module for Command Center. Standard library only."""
from datetime import date
import json
import os
from pathlib import Path
import sys

GOAL = 8


def data_file():
    root = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share"
    return Path(root) / "water-tracker" / "water.json"


def read_count():
    """Today's glasses. Only reads: the dashboard must never create files."""
    try:
        saved = json.loads(data_file().read_text(encoding="utf-8"))
        if saved["day"] == date.today().isoformat():
            return int(saved["count"])
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return 0


def save_count(count):
    path = data_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"day": date.today().isoformat(), "count": count}), encoding="utf-8")


def panel():
    count = read_count()
    left = max(0, GOAL - count)
    return {"title": "Su Takibi",
            "lines": [f"Bugün: {count} / {GOAL} bardak",
                      "■" * min(count, GOAL) + "□" * left,
                      "Hedef tamam!" if not left else f"{left} bardak kaldı"]}


def rows():
    count = read_count()
    return {"rows": [{"text": f"{n}. bardak", "done": n <= count} for n in range(1, GOAL + 1)]}


def interactive():
    while True:
        print("\n" + "\n".join(panel()["lines"]))
        try:
            answer = input("[+] ekle  [-] çıkar  [q] çık > ").strip()
        except (EOFError, KeyboardInterrupt):
            return
        if answer == "q":
            return
        if answer in ("+", "-"):
            save_count(max(0, read_count() + (1 if answer == "+" else -1)))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    command = sys.argv[1] if len(sys.argv) > 1 else ""
    if command == "panel":
        print(json.dumps(panel(), ensure_ascii=False))
    elif command == "list":
        print(json.dumps(rows(), ensure_ascii=False))
    elif not command:
        interactive()
    else:
        sys.exit(f"Bilinmeyen komut: {command}")
