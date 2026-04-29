from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path
import json
import sys

from .core import Entry, Phase, StellarJournal, Supernova, split_items, PHASE_HELP, demo_journal, parse_date


def default_data_path() -> Path:
    return Path.home() / ".stellar" / "journal.json"


def build_parser() -> argparse.ArgumentParser:
    p=argparse.ArgumentParser(prog="stellar", description="Stellar evolution gratitude and milestone tracker")
    p.add_argument("--data", type=Path, default=default_data_path(), help="journal JSON path (default: ~/.stellar/journal.json)")
    sub=p.add_subparsers(dest="command")

    sub.add_parser("init", help="create an empty journal")

    add=sub.add_parser("add", help="add a gratitude/life phase entry")
    add.add_argument("--date", default=date.today().isoformat())
    add.add_argument("--phase", choices=[x.value for x in Phase], default=Phase.MAIN_SEQUENCE.value)
    add.add_argument("--intensity", type=int, required=True)
    add.add_argument("--impact", type=int, required=True)
    add.add_argument("--pressure", default="")
    add.add_argument("--created", default="")
    add.add_argument("--gratitude", action="append", default=[], help="item or element=item; can repeat")
    add.add_argument("--notes", default="")

    ls=sub.add_parser("list", help="list recent entries")
    ls.add_argument("--json", action="store_true")

    sub.add_parser("phases", help="show phase counts and detected phase")
    sub.add_parser("diagram", help="render an ASCII Hertzsprung-Russell diagram")
    sub.add_parser("synthesize", help="show what pressure has created")
    sub.add_parser("report", help="print a full markdown report")

    sn=sub.add_parser("supernova", help="record a major transformation")
    sn.add_argument("--date", default=date.today().isoformat())
    sn.add_argument("--title", required=True)
    sn.add_argument("--before", required=True)
    sn.add_argument("--after", required=True)
    sn.add_argument("--element", action="append", default=[])

    nr=sub.add_parser("nursery", help="add or list nascent dreams")
    nr.add_argument("dream", nargs="?")

    demo=sub.add_parser("demo", help="show a sample stellar journal")
    demo.add_argument("--save", action="store_true", help="save demo to --data")
    return p


def load(path: Path) -> StellarJournal:
    return StellarJournal.load(path)


def main(argv: list[str] | None = None) -> int:
    args=build_parser().parse_args(argv)
    cmd=args.command or "report"

    if cmd == "demo":
        j=demo_journal()
        if args.save:
            j.save(args.data)
            print(f"Saved demo stellar journal to {args.data}")
        print(j.report())
        print()
        print(j.ascii_hr_diagram())
        return 0

    j=load(args.data)

    if cmd == "init":
        j.save(args.data)
        print(f"Initialized stellar journal at {args.data}")
        return 0

    if cmd == "add":
        grat=[]
        for raw in args.gratitude:
            grat.extend(split_items(raw))
        e=Entry(parse_date(args.date), Phase(args.phase), args.intensity, args.impact, args.pressure, args.created, grat, args.notes)
        j.add_entry(e); j.save(args.data)
        print(f"Added {e.phase.value} entry at intensity {e.intensity}/10, impact {e.impact}/10")
        print(f"Nucleosynthesis yield: {e.nucleosynthesis_yield}")
        print(j.balance_warning())
        return 0

    if cmd == "list":
        if args.json:
            print(json.dumps([e.to_dict() for e in j.entries], indent=2))
        else:
            for e in j.entries:
                print(f"{e.entry_date.isoformat()}  {e.phase.value:18} I={e.intensity} Impact={e.impact} Yield={e.nucleosynthesis_yield}")
                if e.creation:
                    print(f"  created: {e.creation}")
        return 0

    if cmd == "phases":
        print(f"Detected: {j.detect_phase().value}")
        for phase, count in j.phase_counts().items():
            print(f"{phase}: {count}")
        print(PHASE_HELP[j.detect_phase()])
        return 0

    if cmd == "diagram":
        print(j.ascii_hr_diagram())
        print(j.balance_warning())
        return 0

    if cmd == "synthesize":
        chain=j.nucleosynthesis_chain()
        if not chain:
            print("No pressure-to-meaning chain yet. Add entries with --pressure and --created.")
        for item in chain:
            print(f"{item['date']}: {item['pressure']} -> {item['created']} (yield {item['yield']})")
        return 0

    if cmd == "supernova":
        s=Supernova(parse_date(args.date), args.title, args.before, args.after, args.element)
        j.add_supernova(s); j.save(args.data)
        print(f"Recorded supernova '{s.title}' with transformation score {s.transformation_score}/100")
        return 0

    if cmd == "nursery":
        if args.dream:
            j.add_dream(args.dream); j.save(args.data)
            print(f"Added nursery dream: {args.dream}")
        else:
            if not j.nursery:
                print("No nursery dreams yet.")
            for idx,dream in enumerate(j.nursery, 1):
                print(f"{idx}. {dream}")
        return 0

    if cmd == "report":
        print(j.report())
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
