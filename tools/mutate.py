"""Мутанты на законы 2.2.1 InstallerModels (чек-лист 25.10): нарочно ломаем одно место - законы обязаны покраснеть.

    python tools\\mutate.py            (--check - только проверить, что каждое место находится)

Файл перед мутантом копируется во временную папку и возвращается копией (не git checkout).
Законы - python tests.py (окно настоящее, но WA_DontShowOnScreen).
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MUTANTS = [
    ("серый как раньше", "gui.py", "    GREY: (\"#575757\", \"#b4b4b4\"),", "    GREY: (\"#8a8a8a\", \"#8a8a8a\"),"),
    ("цвет без учёта темы", "gui.py", "    return dark_c if dark else light_c", "    return light_c"),
    ("полоса без процента", "gui.py", "            bar.setTextVisible(True)\n", "            bar.setTextVisible(False)\n"),
    ("«Скачать» без выбора жива", "gui.py", "            self.download_button.setEnabled(picked)\n", "            self.download_button.setEnabled(True)\n"),
    ("«Удалить» без выбора жива", "gui.py", "            self.remove_button.setEnabled(picked)\n", "            self.remove_button.setEnabled(True)\n"),
    ("после закачки кнопки не по выбору", "gui.py", "            self.update_selection()       # «Скачать/Удалить выбранное»", "            pass       # «Скачать/Удалить выбранное»"),
]

def run_tests() -> int:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run([sys.executable, "-B", "-X", "utf8", "tests.py"], cwd=ROOT, env=env,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode


def main() -> int:
    check = "--check" in sys.argv
    backup = Path(tempfile.mkdtemp(prefix="cp-mutate-"))
    killed, bad = 0, 0
    for name, rel, old, new in MUTANTS:
        path = ROOT / rel
        raw = path.read_bytes().decode("utf-8")
        crlf = "\r\n" in raw
        text = raw.replace("\r\n", "\n")
        if text.count(old) != 1:
            bad += 1
            print(f"  ?? {name}: место найдено {text.count(old)} раз")
            continue
        if check:
            continue
        shutil.copy2(path, backup / Path(rel).name)
        try:
            m = text.replace(old, new)
            path.write_bytes((m.replace("\n", "\r\n") if crlf else m).encode("utf-8"))
            caught = run_tests() != 0
        finally:
            shutil.copy2(backup / Path(rel).name, path)
        killed += caught
        print(f"  {'пойман ' if caught else 'ВЫЖИЛ  '} {name}")
    if check:
        print(f"мутантов {len(MUTANTS)}, не находится {bad}")
        return 1 if bad else 0
    print(f"мутанты {killed}/{len(MUTANTS)}")
    return 0 if killed == len(MUTANTS) and not bad else 1


if __name__ == "__main__":
    sys.exit(main())
