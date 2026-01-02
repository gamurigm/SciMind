from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, Optional


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def format_duration(seconds: float) -> str:
    m = int(seconds // 60)
    s = int(seconds % 60)
    return f"{m}m {s}s"

@dataclass
class WorkflowTiming:
    """Simple per-session timing collector."""

    session_id: str
    started_at: str = field(default_factory=_now_iso)
    _t0: float = field(default_factory=time.perf_counter)
    phases: Dict[str, Dict[str, Any]] = field(default_factory=dict)

    def start_phase(self, name: str) -> None:
        self.phases.setdefault(name, {})
        self.phases[name]["started_at"] = _now_iso()
        self.phases[name]["_t0"] = time.perf_counter()

    def end_phase(self, name: str, **extra: Any) -> float:
        if name not in self.phases or "_t0" not in self.phases[name]:
            # allow end without explicit start
            self.start_phase(name)
        t0 = float(self.phases[name].get("_t0", time.perf_counter()))
        dt = time.perf_counter() - t0
        self.phases[name]["ended_at"] = _now_iso()
        self.phases[name]["seconds"] = round(dt, 6)
        self.phases[name]["duration"] = format_duration(dt)
        self.phases[name].pop("_t0", None)
        if extra:
            self.phases[name].update(extra)
        return dt

    def total_seconds(self) -> float:
        return round(time.perf_counter() - self._t0, 6)

    def to_dict(self, **extra: Any) -> Dict[str, Any]:
        total_s = self.total_seconds()
        out = {
            "session_id": self.session_id,
            "started_at": self.started_at,
            "ended_at": _now_iso(),
            "total_seconds": total_s,
            "total_minutes": round(total_s / 60, 2),
            "total_duration": format_duration(total_s),
            "phases": self.phases,
        }
        if extra:
            out.update(extra)
        return out


def merge_timings(existing: Optional[Dict[str, Any]], update: Dict[str, Any]) -> Dict[str, Any]:
    base = dict(existing or {})
    for k, v in (update or {}).items():
        if k == "phases" and isinstance(v, dict):
            base.setdefault("phases", {})
            # merge phase dicts shallowly
            for phase, pdata in v.items():
                base["phases"].setdefault(phase, {})
                if isinstance(pdata, dict):
                    base["phases"][phase].update(pdata)
                else:
                    base["phases"][phase] = pdata
        else:
            base[k] = v
            
    # Recalculate total_minutes if total_seconds is present
    if "total_seconds" in base:
        base["total_minutes"] = round(base["total_seconds"] / 60, 2)
        base["total_duration"] = format_duration(base["total_seconds"])
        
    # Also update phases duration if seconds is present
    if "phases" in base:
        for phase, data in base["phases"].items():
            if isinstance(data, dict) and "seconds" in data:
                data["duration"] = format_duration(data["seconds"])
        
    return base


def write_timing_log(session_id: str, payload: Dict[str, Any], log_dir: str = "logs") -> str:
    os.makedirs(log_dir, exist_ok=True)
    path = os.path.join(log_dir, f"timing_{session_id}.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    return path
