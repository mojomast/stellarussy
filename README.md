# Stellarussy

Stellarussy is a Python CLI gratitude and life-milestone tracker that uses stellar evolution as a deeper reflection framework. Instead of repeating a shallow daily gratitude prompt, it asks: what phase of your life-star are you in, what pressure is fusing into meaning, and where do your entries sit on a personal Hertzsprung-Russell diagram of intensity versus impact?

## Why it exists

Gratitude journals can become rote. Stellar turns reflection into a map of transformation:

- **Main sequence** — stable, sustainable burn
- **Red giant** — expansion, overcommitment, bright instability
- **Supernova** — rupture that creates new elements
- **White dwarf** — post-burnout endurance
- **Neutron star** — dense competence compressed by pressure
- **Black hole** — unknown horizon that deserves caution and curiosity
- **Nucleosynthesis** — what struggle created
- **H-R diagram** — terminal map of impact/luminosity vs intensity/temperature

## Install

```bash
git clone https://github.com/mojomast/stellarussy.git
cd stellarussy
python3 -m venv .venv
. .venv/bin/activate
pip install -e .
```

For development:

```bash
pip install -e .[dev]
pytest tests/ -q
```

## Usage

Create a journal:

```bash
stellar init
```

Add an entry:

```bash
stellar add \
  --phase red-giant \
  --intensity 9 \
  --impact 5 \
  --pressure "said yes to too many people" \
  --created "a boundary script" \
  --gratitude "heavy=clarity from overwhelm" \
  --gratitude "light=sunlight on the porch"
```

Record a major transformation:

```bash
stellar supernova \
  --title "Left the old orbit" \
  --before "I measured worth by availability" \
  --after "I measure worth by aliveness" \
  --element carbon --element iron --element oxygen
```

Show your phase, chart, and synthesis chain:

```bash
stellar phases
stellar diagram
stellar synthesize
stellar report
```

Try a complete sample journal without touching your data:

```bash
stellar demo
```

Use a custom data file for experiments:

```bash
stellar --data /tmp/stellar.json init
stellar --data /tmp/stellar.json add --intensity 5 --impact 7 --created "a calm ritual"
stellar --data /tmp/stellar.json report
```

## Data model

Stellar stores local JSON only; there is no network service and no account. Entries include date, phase, intensity, impact, pressure, creation, gratitude items tagged as light/heavy elements, and notes. Supernova events separately capture before/after identity shifts and the new elements produced by transformation.

## Test command

```bash
pytest tests/ -q
```

The suite covers serialization, phase detection, nucleosynthesis scoring, H-R diagram rendering, CLI workflows, JSON output, and report generation.
