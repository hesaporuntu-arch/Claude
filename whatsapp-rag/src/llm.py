"""Claude CLI sarmalayıcı — 'yazan' katman.

Mevcut üyeliğinle, yerel makinede, ekstra API ücreti olmadan çalışır.
Claude CLI'ın kurulu ve giriş yapılmış olması gerekir (`claude` komutu PATH'te).
"""
from __future__ import annotations
import json
import shutil
import subprocess


class ClaudeCLINotFound(RuntimeError):
    pass


def available() -> bool:
    return shutil.which("claude") is not None


def ask(prompt: str, system: str | None = None, timeout: int = 120) -> str:
    """Claude CLI'ı headless (-p) modda çağırır, cevabı düz metin döner."""
    if not available():
        raise ClaudeCLINotFound(
            "`claude` komutu bulunamadı. Claude CLI'ı kurup giriş yapın:\n"
            "  https://docs.claude.com/claude-code  (kurulum sonrası `claude` ile giriş)"
        )
    cmd = ["claude", "-p", prompt]
    if system:
        cmd += ["--append-system-prompt", system]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if res.returncode != 0:
        raise RuntimeError(f"Claude CLI hata verdi:\n{res.stderr.strip()}")
    return res.stdout.strip()


def ask_json(prompt: str, system: str | None = None, timeout: int = 120):
    """Cevabı JSON olarak bekler; ilk { veya [ ile başlayan bloğu ayıklar."""
    out = ask(prompt, system=system, timeout=timeout)
    start = min([i for i in (out.find("{"), out.find("[")) if i != -1], default=-1)
    if start == -1:
        raise ValueError(f"JSON bulunamadı:\n{out[:400]}")
    depth, instr, esc = 0, False, False
    open_ch = out[start]
    close_ch = "}" if open_ch == "{" else "]"
    for i in range(start, len(out)):
        c = out[i]
        if esc:
            esc = False; continue
        if c == "\\":
            esc = True; continue
        if c == '"':
            instr = not instr
        elif not instr:
            if c == open_ch:
                depth += 1
            elif c == close_ch:
                depth -= 1
                if depth == 0:
                    return json.loads(out[start:i + 1])
    raise ValueError("JSON kapanmadı")
