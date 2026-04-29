from datetime import date
import json
from stellar.core import Entry, Phase, GratitudeItem, StellarJournal, Supernova, split_items, demo_journal


def test_gratitude_item_heavy_detection():
    assert GratitudeItem("lesson", "iron").is_heavy is True
    assert GratitudeItem("tea", "light").is_heavy is False


def test_split_items_supports_element_equals_text():
    items = split_items("heavy=patience; light=tea")
    assert [i.element for i in items] == ["heavy", "light"]
    assert items[0].text == "patience"


def test_split_items_defaults_to_light():
    assert split_items("warm socks")[0].element == "light"


def test_entry_clamps_scores():
    e = Entry(date.today(), Phase.MAIN_SEQUENCE, 99, -3)
    assert e.intensity == 10
    assert e.impact == 1


def test_entry_luminosity_rewards_heavy_elements():
    light = Entry(date.today(), Phase.MAIN_SEQUENCE, 5, 5, gratitudes=[GratitudeItem("tea", "light")])
    heavy = Entry(date.today(), Phase.MAIN_SEQUENCE, 5, 5, gratitudes=[GratitudeItem("wisdom", "iron")])
    assert heavy.luminosity > light.luminosity


def test_nucleosynthesis_yield_increases_with_creation():
    e = Entry(date.today(), Phase.RED_GIANT, 8, 6, "hard week", "clear boundary and useful ritual", [GratitudeItem("help", "light")])
    assert e.nucleosynthesis_yield > 1


def test_entry_roundtrip_dict():
    e = Entry(date(2026,4,1), Phase.SUPERNOVA, 9, 9, "pressure", "meaning", [GratitudeItem("lesson", "iron")], "note")
    assert Entry.from_dict(e.to_dict()).to_dict() == e.to_dict()


def test_supernova_transformation_score_uses_elements():
    s = Supernova(date.today(), "shift", "small", "much larger identity", ["carbon", "iron"])
    assert s.transformation_score > 40


def test_journal_add_sorts_entries():
    j = StellarJournal()
    j.add_entry(Entry(date(2026,4,2), Phase.MAIN_SEQUENCE, 5, 5))
    j.add_entry(Entry(date(2026,4,1), Phase.MAIN_SEQUENCE, 5, 5))
    assert [e.entry_date.day for e in j.entries] == [1,2]


def test_phase_counts():
    j=demo_journal()
    counts=j.phase_counts()
    assert counts[Phase.SUPERNOVA.value] == 1
    assert counts[Phase.RED_GIANT.value] == 1


def test_detect_phase_empty_is_nursery():
    assert StellarJournal().detect_phase() == Phase.NURSERY


def test_detect_phase_red_giant_for_hot_low_impact():
    j=StellarJournal([Entry(date.today(), Phase.RED_GIANT, 9, 4)])
    assert j.detect_phase() == Phase.RED_GIANT


def test_detect_phase_neutron_star_for_cool_high_impact():
    j=StellarJournal([Entry(date.today(), Phase.NEUTRON_STAR, 3, 9)])
    assert j.detect_phase() == Phase.NEUTRON_STAR


def test_detect_phase_supernova_for_recent_supernova():
    j=StellarJournal([Entry(date.today(), Phase.SUPERNOVA, 6, 6)])
    assert j.detect_phase() == Phase.SUPERNOVA


def test_nucleosynthesis_chain_filters_blank_entries():
    j=StellarJournal([Entry(date.today(), Phase.MAIN_SEQUENCE, 5, 5), Entry(date.today(), Phase.MAIN_SEQUENCE, 5, 5, "stress", "skill")])
    assert len(j.nucleosynthesis_chain()) == 1


def test_hr_points_include_phase_and_date():
    j=demo_journal()
    temp, lum, phase, iso = j.hr_points()[0]
    assert isinstance(temp, float)
    assert phase in Phase
    assert iso.startswith("2026-")


def test_ascii_hr_diagram_has_axes():
    chart=demo_journal().ascii_hr_diagram()
    assert "Impact/Luminosity" in chart
    assert "Intensity/Temperature" in chart


def test_balance_warning_for_hot_dim():
    j=StellarJournal([Entry(date.today(), Phase.RED_GIANT, 9, 3)])
    assert "Burning hot" in j.balance_warning()


def test_report_mentions_detected_phase_and_entries():
    report=demo_journal().report()
    assert "Entries: 3" in report
    assert "Detected phase:" in report
    assert "Supernova log" in report


def test_journal_save_load(tmp_path):
    path=tmp_path/"journal.json"
    j=demo_journal(); j.save(path)
    loaded=StellarJournal.load(path)
    assert len(loaded.entries) == 3
    assert len(loaded.supernovae) == 1
    assert loaded.nursery


def test_to_dict_json_serializable():
    data=demo_journal().to_dict()
    assert json.loads(json.dumps(data))["entries"]


def test_add_dream_ignores_blank():
    j=StellarJournal(); j.add_dream("   ")
    assert j.nursery == []
