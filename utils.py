"""Utility helpers for the assistant.

Keep helpers small and well-documented.
"""
import os
import re
import subprocess
import sys
from typing import Optional


def sanitize_for_speech(text: str) -> str:
    """Remove emojis and extra whitespace for TTS so speech is clean."""
    # remove emoji ranges, nonprintable symbols
    text = re.sub(r"[\U00010000-\U0010ffff]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def split_into_sentences(text: str, max_sentences: int = 2) -> str:
    """Return the first `max_sentences` sentences (for concise speech output)."""
    parts = re.split(r'(?<=[.!?])\s+', text)
    return ' '.join(parts[:max_sentences])


def safe_run_command(cmd: str, shell: bool = False, cwd: Optional[str] = None) -> tuple:
    """Run a shell command safely and return (returncode, stdout, stderr).

    Use `shell=True` only when necessary.
    """
    try:
        proc = subprocess.run(
            cmd if shell else cmd.split(),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            cwd=cwd,
            shell=shell,
            encoding='utf-8',
            timeout=30,
        )
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
    except Exception as e:
        return 1, "", str(e)


def confirm_action(prompt: str) -> bool:
    """Ask for textual confirmation from the user.

    Returns True only if user types 'yes' or 'y'."""
    resp = input(f"{prompt} (yes/no): ").strip().lower()
    return resp in ("y", "yes")
