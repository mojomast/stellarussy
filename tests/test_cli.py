import json
from pathlib import Path
from stellar.cli import main


def test_init_creates_file(tmp_path, capsys):
    path=tmp_path/"j.json"
    assert main(["--data", str(path), "init"]) == 0
    assert path.exists()
    assert "Initialized" in capsys.readouterr().out


def test_add_entry_persists(tmp_path, capsys):
    path=tmp_path/"j.json"
    main(["--data", str(path), "add", "--intensity", "7", "--impact", "8", "--created", "a ritual", "--gratitude", "heavy=lesson"])
    out=capsys.readouterr().out
    assert "Added" in out
    data=json.loads(path.read_text())
    assert data["entries"][0]["creation"] == "a ritual"


def test_list_json_outputs_valid_json(tmp_path, capsys):
    path=tmp_path/"j.json"
    main(["--data", str(path), "add", "--intensity", "5", "--impact", "6"])
    capsys.readouterr()
    main(["--data", str(path), "list", "--json"])
    assert json.loads(capsys.readouterr().out)[0]["intensity"] == 5


def test_phases_prints_detected(tmp_path, capsys):
    path=tmp_path/"j.json"
    main(["--data", str(path), "add", "--phase", "red-giant", "--intensity", "9", "--impact", "4"])
    capsys.readouterr()
    main(["--data", str(path), "phases"])
    out=capsys.readouterr().out
    assert "Detected: red-giant" in out


def test_diagram_prints_chart(tmp_path, capsys):
    path=tmp_path/"j.json"
    main(["--data", str(path), "add", "--intensity", "5", "--impact", "5"])
    capsys.readouterr()
    main(["--data", str(path), "diagram"])
    assert "Impact/Luminosity" in capsys.readouterr().out


def test_synthesize_empty_message(tmp_path, capsys):
    path=tmp_path/"j.json"
    main(["--data", str(path), "init"]); capsys.readouterr()
    main(["--data", str(path), "synthesize"])
    assert "No pressure" in capsys.readouterr().out


def test_synthesize_with_chain(tmp_path, capsys):
    path=tmp_path/"j.json"
    main(["--data", str(path), "add", "--intensity", "5", "--impact", "5", "--pressure", "loss", "--created", "compassion"])
    capsys.readouterr()
    main(["--data", str(path), "synthesize"])
    assert "loss -> compassion" in capsys.readouterr().out


def test_supernova_command(tmp_path, capsys):
    path=tmp_path/"j.json"
    main(["--data", str(path), "supernova", "--title", "Breakthrough", "--before", "stuck", "--after", "free", "--element", "carbon"])
    out=capsys.readouterr().out
    assert "Recorded supernova" in out
    assert json.loads(path.read_text())["supernovae"][0]["title"] == "Breakthrough"


def test_nursery_add_and_list(tmp_path, capsys):
    path=tmp_path/"j.json"
    main(["--data", str(path), "nursery", "learn piano"])
    capsys.readouterr()
    main(["--data", str(path), "nursery"])
    assert "learn piano" in capsys.readouterr().out


def test_demo_does_not_require_data(capsys):
    assert main(["demo"]) == 0
    out=capsys.readouterr().out
    assert "Stellar Report" in out
    assert "Impact/Luminosity" in out


def test_demo_save_writes_data(tmp_path, capsys):
    path=tmp_path/"demo.json"
    main(["--data", str(path), "demo", "--save"])
    assert path.exists()
    assert len(json.loads(path.read_text())["entries"]) == 3


def test_default_no_subcommand_reports(tmp_path, capsys):
    path=tmp_path/"j.json"
    main(["--data", str(path), "init"]); capsys.readouterr()
    assert main(["--data", str(path)]) == 0
    assert "Stellar Report" in capsys.readouterr().out
