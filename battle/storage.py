"""Persistent save data: players, XP, stats and settings (stored as JSON)."""
import json
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "data" / "save.json"
FALLBACK_PATH = Path.home() / ".cpu_scheduling_battle.json"

XP_PER_LEVEL = 100
LEVEL_TITLES = [
    "Rookie Scheduler",
    "Context Switcher",
    "Queue Master",
    "Gantt Guru",
    "Kernel Commander",
    "OS Legend",
]

PLAYER_DEFAULTS = {
    "xp": 0,
    "battles": 0,
    "correct_predictions": 0,
    "challenges": 0,
    "best_challenge": 0,
    "tournaments": 0,
    "quizzes": 0,
    "best_quiz": 0,
}

SETTINGS_DEFAULTS = {"animations": True, "quantum": 2}


def level_info(xp: int):
    """Return (level, title, xp_into_level, xp_needed_for_next)."""
    level = xp // XP_PER_LEVEL + 1
    title = LEVEL_TITLES[min(level - 1, len(LEVEL_TITLES) - 1)]
    return level, title, xp % XP_PER_LEVEL, XP_PER_LEVEL


class Store:
    def __init__(self, path=None):
        self.path = Path(path) if path else DEFAULT_PATH
        self.data = {"players": {}, "last_player": None, "settings": dict(SETTINGS_DEFAULTS)}
        self.load()

    def load(self) -> None:
        for candidate in (self.path, FALLBACK_PATH):
            try:
                raw = json.loads(candidate.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(raw, dict):
                self.data["players"] = raw.get("players", {}) or {}
                self.data["last_player"] = raw.get("last_player")
                self.data["settings"].update(raw.get("settings", {}) or {})
                self.path = candidate
                return

    def save(self) -> None:
        payload = json.dumps(self.data, indent=2)
        for target in (self.path, FALLBACK_PATH):
            try:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(payload, encoding="utf-8")
                self.path = target
                return
            except OSError:
                continue

    @property
    def settings(self) -> dict:
        return self.data["settings"]

    def player(self, name: str) -> dict:
        p = self.data["players"].setdefault(name, {})
        for key, value in PLAYER_DEFAULTS.items():
            p.setdefault(key, value)
        return p

    def reset(self) -> None:
        self.data = {"players": {}, "last_player": None, "settings": dict(SETTINGS_DEFAULTS)}
        self.save()
