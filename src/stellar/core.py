from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Iterable
import json
import math
import statistics


class Phase(str, Enum):
    NURSERY = "stellar-nursery"
    MAIN_SEQUENCE = "main-sequence"
    RED_GIANT = "red-giant"
    SUPERNOVA = "supernova"
    PLANETARY_NEBULA = "planetary-nebula"
    WHITE_DWARF = "white-dwarf"
    NEUTRON_STAR = "neutron-star"
    BLACK_HOLE = "black-hole"


PHASE_HELP = {
    Phase.NURSERY: "Potential is condensing; protect small beginnings and tolerate creative chaos.",
    Phase.MAIN_SEQUENCE: "Stable burn; sustain what works without over-fueling it.",
    Phase.RED_GIANT: "Expansion and overreach; bright, generous, but at risk of instability.",
    Phase.SUPERNOVA: "Transformational rupture; something old is dying so heavier elements can form.",
    Phase.PLANETARY_NEBULA: "Afterglow and release; notice the beauty left by an ending.",
    Phase.WHITE_DWARF: "Quiet endurance after burnout; smaller radius, durable light.",
    Phase.NEUTRON_STAR: "Dense mastery; expertise compressed by years of pressure.",
    Phase.BLACK_HOLE: "Unknown horizon; pause, map uncertainty, and avoid pretending you know the shape yet.",
}

LIGHT_ELEMENTS = {"light", "joy", "hydrogen", "helium", "simple", "spark"}
HEAVY_ELEMENTS = {"heavy", "iron", "carbon", "oxygen", "wisdom", "hard-won", "scar"}


@dataclass
class GratitudeItem:
    text: str
    element: str = "light"

    @property
    def is_heavy(self) -> bool:
        return self.element.lower() in HEAVY_ELEMENTS

    def to_dict(self) -> dict:
        return {"text": self.text, "element": self.element}

    @classmethod
    def from_dict(cls, data: dict) -> "GratitudeItem":
        return cls(text=str(data.get("text", "")), element=str(data.get("element", "light")))


@dataclass
class Entry:
    entry_date: date
    phase: Phase
    intensity: int
    impact: int
    pressure: str = ""
    creation: str = ""
    gratitudes: list[GratitudeItem] = field(default_factory=list)
    notes: str = ""

    def __post_init__(self) -> None:
        self.intensity = clamp_int(self.intensity, 1, 10)
        self.impact = clamp_int(self.impact, 1, 10)
        if not isinstance(self.phase, Phase):
            self.phase = Phase(str(self.phase))

    @property
    def luminosity(self) -> float:
        heavy_bonus = sum(0.35 for g in self.gratitudes if g.is_heavy)
        return round(self.impact * (1 + heavy_bonus / max(1, len(self.gratitudes))), 2)

    @property
    def temperature(self) -> float:
        return float(self.intensity)

    @property
    def nucleosynthesis_yield(self) -> float:
        pressure_words = len([w for w in self.pressure.split() if w.strip()])
        creation_words = len([w for w in self.creation.split() if w.strip()])
        return round((creation_words + len(self.gratitudes) * 1.5) / max(1, pressure_words), 2)

    def to_dict(self) -> dict:
        return {
            "entry_date": self.entry_date.isoformat(),
            "phase": self.phase.value,
            "intensity": self.intensity,
            "impact": self.impact,
            "pressure": self.pressure,
            "creation": self.creation,
            "gratitudes": [g.to_dict() for g in self.gratitudes],
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Entry":
        return cls(
            entry_date=parse_date(data.get("entry_date")),
            phase=Phase(data.get("phase", Phase.MAIN_SEQUENCE.value)),
            intensity=int(data.get("intensity", 5)),
            impact=int(data.get("impact", 5)),
            pressure=str(data.get("pressure", "")),
            creation=str(data.get("creation", "")),
            gratitudes=[GratitudeItem.from_dict(x) for x in data.get("gratitudes", [])],
            notes=str(data.get("notes", "")),
        )


@dataclass
class Supernova:
    event_date: date
    title: str
    before: str
    after: str
    elements: list[str] = field(default_factory=list)

    @property
    def transformation_score(self) -> int:
        return min(100, 20 + len(self.elements) * 12 + min(40, abs(len(self.after) - len(self.before)) // 6))

    def to_dict(self) -> dict:
        return {"event_date": self.event_date.isoformat(), "title": self.title, "before": self.before, "after": self.after, "elements": self.elements}

    @classmethod
    def from_dict(cls, data: dict) -> "Supernova":
        return cls(parse_date(data.get("event_date")), str(data.get("title", "Untitled")), str(data.get("before", "")), str(data.get("after", "")), list(data.get("elements", [])))


def clamp_int(value: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, int(value)))


def parse_date(value) -> date:
    if isinstance(value, date):
        return value
    if not value:
        return date.today()
    return datetime.strptime(str(value), "%Y-%m-%d").date()


def split_items(raw: str | Iterable[str]) -> list[GratitudeItem]:
    if isinstance(raw, str):
        pieces = [p.strip() for p in raw.split(";") if p.strip()]
    else:
        pieces = [str(p).strip() for p in raw if str(p).strip()]
    items=[]
    for piece in pieces:
        if "=" in piece:
            element, text = piece.split("=", 1)
            items.append(GratitudeItem(text=text.strip(), element=element.strip() or "light"))
        elif ":" in piece and piece.split(":",1)[0].strip().lower() in LIGHT_ELEMENTS | HEAVY_ELEMENTS:
            element, text = piece.split(":", 1)
            items.append(GratitudeItem(text=text.strip(), element=element.strip()))
        else:
            items.append(GratitudeItem(text=piece, element="light"))
    return items


class StellarJournal:
    def __init__(self, entries: list[Entry] | None = None, supernovae: list[Supernova] | None = None, nursery: list[str] | None = None):
        self.entries = sorted(entries or [], key=lambda e: e.entry_date)
        self.supernovae = sorted(supernovae or [], key=lambda s: s.event_date)
        self.nursery = list(nursery or [])

    def add_entry(self, entry: Entry) -> None:
        self.entries.append(entry)
        self.entries.sort(key=lambda e: e.entry_date)

    def add_supernova(self, event: Supernova) -> None:
        self.supernovae.append(event)
        self.supernovae.sort(key=lambda s: s.event_date)

    def add_dream(self, text: str) -> None:
        clean = text.strip()
        if clean:
            self.nursery.append(clean)

    @classmethod
    def load(cls, path: str | Path) -> "StellarJournal":
        p=Path(path)
        if not p.exists():
            return cls()
        data=json.loads(p.read_text())
        return cls([Entry.from_dict(x) for x in data.get("entries", [])], [Supernova.from_dict(x) for x in data.get("supernovae", [])], data.get("nursery", []))

    def save(self, path: str | Path) -> None:
        p=Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(self.to_dict(), indent=2, sort_keys=True) + "\n")

    def to_dict(self) -> dict:
        return {"entries": [e.to_dict() for e in self.entries], "supernovae": [s.to_dict() for s in self.supernovae], "nursery": self.nursery}

    def recent(self, days: int = 30) -> list[Entry]:
        if not self.entries:
            return []
        cutoff = max(e.entry_date for e in self.entries) - timedelta(days=days)
        return [e for e in self.entries if e.entry_date >= cutoff]

    def phase_counts(self) -> dict[str, int]:
        counts={p.value:0 for p in Phase}
        for e in self.entries:
            counts[e.phase.value]+=1
        return {k:v for k,v in counts.items() if v}

    def detect_phase(self, days: int = 30) -> Phase:
        entries=self.recent(days)
        if not entries:
            return Phase.NURSERY
        avg_i=statistics.mean(e.intensity for e in entries)
        avg_imp=statistics.mean(e.impact for e in entries)
        yield_avg=statistics.mean(e.nucleosynthesis_yield for e in entries)
        if any(e.phase == Phase.SUPERNOVA for e in entries[-2:]) or (avg_i >= 8 and avg_imp >= 8 and yield_avg >= 1.2):
            return Phase.SUPERNOVA
        if avg_i >= 8 and avg_imp < 7:
            return Phase.RED_GIANT
        if avg_i <= 3 and avg_imp <= 4:
            return Phase.WHITE_DWARF
        if avg_i <= 4 and avg_imp >= 8:
            return Phase.NEUTRON_STAR
        if avg_i >= 7 and avg_imp <= 3:
            return Phase.BLACK_HOLE
        return Phase.MAIN_SEQUENCE

    def nucleosynthesis_chain(self) -> list[dict]:
        chain=[]
        for e in self.entries:
            if e.pressure or e.creation:
                chain.append({"date": e.entry_date.isoformat(), "pressure": e.pressure, "created": e.creation, "yield": e.nucleosynthesis_yield})
        return chain

    def hr_points(self) -> list[tuple[float,float,Phase,str]]:
        return [(e.temperature, e.luminosity, e.phase, e.entry_date.isoformat()) for e in self.entries]

    def balance_warning(self) -> str:
        if not self.entries:
            return "No stars charted yet. Add an entry to establish your first coordinates."
        latest=self.entries[-1]
        if latest.intensity >= 8 and latest.impact <= 5:
            return "Burning hot but dim: reduce fuel load or redirect effort toward meaningful impact."
        if latest.intensity <= 4 and latest.impact >= 7:
            return "Cool but luminous: protect the quiet competence that is producing real value."
        if latest.intensity >= 8 and latest.impact >= 8:
            return "Supergiant conditions: spectacular output, but watch for collapse risk."
        return "Stable luminosity: keep the burn sustainable."

    def ascii_hr_diagram(self, width: int = 32, height: int = 12) -> str:
        grid=[["·" for _ in range(width)] for _ in range(height)]
        for idx,e in enumerate(self.entries[-26:]):
            x=round((e.intensity-1)/9*(width-1))
            y=height-1-round((e.luminosity-1)/9*(height-1))
            y=max(0,min(height-1,y)); x=max(0,min(width-1,x))
            grid[y][x]=chr(ord('A') + (idx % 26))
        lines=["Impact/Luminosity ↑", "  +" + "-"*width + "+"]
        for row in grid:
            lines.append("  |"+"".join(row)+"|")
        lines.append("  +" + "-"*width + "+")
        lines.append("   Intensity/Temperature →")
        return "\n".join(lines)

    def report(self) -> str:
        lines=["# Stellar Report", ""]
        lines.append(f"Entries: {len(self.entries)} | Supernovae: {len(self.supernovae)} | Nursery dreams: {len(self.nursery)}")
        phase=self.detect_phase()
        lines.append(f"Detected phase: {phase.value} — {PHASE_HELP[phase]}")
        lines.append(f"Balance: {self.balance_warning()}")
        if self.entries:
            latest=self.entries[-1]
            lines.append(f"Latest coordinates: intensity {latest.intensity}/10, luminosity {latest.luminosity}/10, nucleosynthesis yield {latest.nucleosynthesis_yield}")
        chain=self.nucleosynthesis_chain()[-5:]
        if chain:
            lines.append("")
            lines.append("Recent nucleosynthesis:")
            for item in chain:
                lines.append(f"- {item['date']}: pressure '{item['pressure']}' created '{item['created']}' (yield {item['yield']})")
        if self.supernovae:
            lines.append("")
            lines.append("Supernova log:")
            for s in self.supernovae[-5:]:
                lines.append(f"- {s.event_date.isoformat()} {s.title}: {', '.join(s.elements) or 'new elements'} (score {s.transformation_score})")
        return "\n".join(lines)


def demo_journal() -> StellarJournal:
    j=StellarJournal()
    j.add_dream("Write letters to people who helped me survive the hard season")
    j.add_dream("Create a weekend ritual for quiet gratitude")
    j.add_entry(Entry(date(2026,4,1), Phase.MAIN_SEQUENCE, 5, 6, "steady demands at home", "a dependable evening walk", split_items("light=warm tea; heavy=patience learned from waiting"), "ordinary but meaningful"))
    j.add_entry(Entry(date(2026,4,8), Phase.RED_GIANT, 9, 5, "said yes to too many people", "a boundary script", split_items("heavy=clarity from overwhelm; light=sunlight on the porch"), "too much fuel"))
    j.add_entry(Entry(date(2026,4,15), Phase.SUPERNOVA, 9, 9, "leaving an old role", "permission to become smaller and truer", split_items("iron=a hard decision; helium=friend's message"), "rupture with gifts"))
    j.add_supernova(Supernova(date(2026,4,15), "Left the old orbit", "I measured worth by availability", "I measure worth by aliveness", ["carbon", "iron", "oxygen"]))
    return j
