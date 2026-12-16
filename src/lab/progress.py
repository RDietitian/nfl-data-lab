"""Tracks what you've passed, which hints you've unlocked, your row-count predictions,
and the spaced-review schedule. Everything lives in `.lab/state.json` (git-ignored)."""

import json
import random
import tomllib
from datetime import date, datetime, timedelta
from pathlib import Path

from lab import MODULES_DIR, STATE_FILE

_DEFAULT_STATE = {
    "passed": {},        # module -> exercise -> timestamp first passed
    "hints": {},         # "module/exercise" -> tiers unlocked
    "manual_done": [],   # modules with no exercises you marked complete (lab done 00)
    "predictions": {},   # "module/exercise" -> list of {predicted, actual, ok, at}
    "review": {},        # card key -> {box, due, last, seen}
    "activity": [],      # recent events for the dashboard (capped)
}

# Leitner boxes: how many days until a card comes back, by box. Box 0 = new.
INTERVALS = {0: 0, 1: 1, 2: 3, 3: 7, 4: 14, 5: 30}


def load_state() -> dict:
    state = json.loads(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.exists() else {}
    for key, default in _DEFAULT_STATE.items():
        state.setdefault(key, json.loads(json.dumps(default)))
    return state


def save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def _log(state: dict, event: str) -> None:
    state["activity"].append({"at": datetime.now().isoformat(timespec="seconds"), "event": event})
    state["activity"] = state["activity"][-200:]


# ---------------------------------------------------------------- modules & exercises

def list_modules() -> list[Path]:
    return sorted(p for p in MODULES_DIR.iterdir() if p.is_dir() and p.name[:2].isdigit())


def find_module(ref: str) -> Path:
    """Accepts '1', '01' or the full folder name '01_sql_foundations'."""
    modules = list_modules()
    for module in modules:
        if module.name == ref:
            return module
    number = ref.zfill(2)
    for module in modules:
        if module.name.startswith(number + "_"):
            return module
    raise SystemExit(f"No module matching '{ref}'. Run `uv run lab status` to see the list.")


def load_hints(module: Path) -> dict[str, list[str]]:
    hints_file = module / "hints.toml"
    if not hints_file.exists():
        return {}
    data = tomllib.loads(hints_file.read_text(encoding="utf-8"))
    return {exercise: entry["tiers"] for exercise, entry in data.items()}


def exercises_for(module: Path) -> list[str]:
    return list(load_hints(module).keys())


def passed_exercises(module: Path, state: dict | None = None) -> dict[str, str]:
    state = state or load_state()
    return state["passed"].get(module.name, {})


def is_module_done(module: Path, state: dict | None = None) -> bool:
    state = state or load_state()
    exercises = exercises_for(module)
    if not exercises:
        return module.name in state["manual_done"]
    return all(e in passed_exercises(module, state) for e in exercises)


def mark_passed(module: Path, exercise: str) -> None:
    state = load_state()
    state["passed"].setdefault(module.name, {})
    if exercise not in state["passed"][module.name]:
        state["passed"][module.name][exercise] = datetime.now().isoformat(timespec="seconds")
        _log(state, f"passed {module.name}/{exercise}")
    save_state(state)


def mark_manual_done(module: Path) -> None:
    state = load_state()
    if module.name not in state["manual_done"]:
        state["manual_done"].append(module.name)
        _log(state, f"completed {module.name}")
    save_state(state)


def reset(module: Path, exercise: str | None = None) -> None:
    """Forget passes, hints and predictions for a module (or one exercise). Review cards are kept."""
    state = load_state()
    if exercise:
        state["passed"].get(module.name, {}).pop(exercise, None)
        state["hints"].pop(f"{module.name}/{exercise}", None)
        state["predictions"].pop(f"{module.name}/{exercise}", None)
    else:
        state["passed"].pop(module.name, None)
        for bucket in ("hints", "predictions"):
            for key in [k for k in state[bucket] if k.startswith(module.name + "/")]:
                state[bucket].pop(key)
        if module.name in state["manual_done"]:
            state["manual_done"].remove(module.name)
    _log(state, f"reset {module.name}" + (f"/{exercise}" if exercise else ""))
    save_state(state)


# ---------------------------------------------------------------- hints

def hints_used(module: Path, exercise: str, state: dict | None = None) -> int:
    state = state or load_state()
    return state["hints"].get(f"{module.name}/{exercise}", 0)


def unlocked_hints(module: Path, exercise: str) -> list[str]:
    tiers = load_hints(module).get(exercise, [])
    return tiers[: hints_used(module, exercise)]


def next_hint(module: Path, exercise: str) -> tuple[int, int, str | None]:
    """Reveal one more hint tier. Returns (tier shown, total tiers, text)."""
    tiers = load_hints(module).get(exercise)
    if not tiers:
        raise SystemExit(f"No hints found for {exercise} in {module.name}.")
    state = load_state()
    key = f"{module.name}/{exercise}"
    used = state["hints"].get(key, 0)
    if used >= len(tiers):
        return used, len(tiers), None
    state["hints"][key] = used + 1
    _log(state, f"hint {used + 1} for {key}")
    save_state(state)
    return used + 1, len(tiers), tiers[used]


# ---------------------------------------------------------------- predictions (calibration)

def record_prediction(module: Path, exercise: str, predicted: int, actual: int | None, ok: bool) -> None:
    state = load_state()
    key = f"{module.name}/{exercise}"
    state["predictions"].setdefault(key, []).append(
        {"predicted": predicted, "actual": actual, "ok": ok, "at": datetime.now().isoformat(timespec="seconds")}
    )
    save_state(state)


def calibration(state: dict | None = None) -> tuple[int, int]:
    """(predictions that matched the actual row count, total predictions with a known actual)."""
    state = state or load_state()
    hits = total = 0
    for attempts in state["predictions"].values():
        for a in attempts:
            if a["actual"] is not None:
                total += 1
                hits += a["predicted"] == a["actual"]
    return hits, total


# ---------------------------------------------------------------- spaced review

def load_cards(module: Path) -> list[dict]:
    """Cards from modules/NN/review.toml: [[card]] id, prompt, answer, kind (concept | recall | write)."""
    path = module / "review.toml"
    if not path.exists():
        return []
    cards = tomllib.loads(path.read_text(encoding="utf-8")).get("card", [])
    for card in cards:
        card["module"] = module.name
        card["key"] = f"{module.name}/{card['id']}"
        card.setdefault("kind", "concept")
        card.setdefault("answer", "")
    return cards


def module_started(module: Path, state: dict) -> bool:
    return bool(passed_exercises(module, state)) or module.name in state["manual_done"] or any(
        k.startswith(module.name + "/") for k in state["hints"]
    )


def active_cards(state: dict | None = None) -> list[dict]:
    """Cards whose module you've started. Earlier modules stay in the deck: that's the interleaving."""
    state = state or load_state()
    return [c for m in list_modules() if module_started(m, state) for c in load_cards(m)]


def due_cards(today: date | None = None, state: dict | None = None) -> list[dict]:
    today = today or date.today()
    state = state or load_state()
    due = []
    for card in active_cards(state):
        entry = state["review"].get(card["key"])
        if entry is None or date.fromisoformat(entry["due"]) <= today:
            card["box"] = entry["box"] if entry else 0
            due.append(card)
    random.Random(today.toordinal()).shuffle(due)  # same shuffle all day, different tomorrow
    return due


def review_summary(state: dict | None = None) -> dict:
    state = state or load_state()
    cards = active_cards(state)
    due = due_cards(state=state)
    return {
        "active": len(cards),
        "due": len(due),
        "new": sum(1 for c in due if c["box"] == 0),
        "mastered": sum(1 for c in cards if state["review"].get(c["key"], {}).get("box", 0) >= 4),
    }


def rate_card(key: str, rating: str, today: date | None = None) -> dict:
    """rating: again | hard | good | easy. Returns the updated entry."""
    today = today or date.today()
    state = load_state()
    entry = state["review"].get(key, {"box": 0, "seen": 0})
    box = entry["box"]
    if rating == "again":
        box, due = 1, today
    elif rating == "hard":
        box, due = max(1, box), today + timedelta(days=1)
    elif rating == "good":
        box = min(5, box + 1)
        due = today + timedelta(days=INTERVALS[box])
    elif rating == "easy":
        box = min(5, box + 2)
        due = today + timedelta(days=INTERVALS[box])
    else:
        raise ValueError(f"unknown rating {rating!r}")
    entry.update({"box": box, "due": due.isoformat(), "last": today.isoformat(), "seen": entry.get("seen", 0) + 1})
    state["review"][key] = entry
    save_state(state)
    return entry
