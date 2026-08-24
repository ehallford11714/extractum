from extractum.cli import main


def test_map_prints_the_context_map(mini_project, capsys, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "1")
    assert main(["map", str(mini_project), "--no-research", "--no-visual"]) == 0
    out = capsys.readouterr()
    assert "## this project" in out.out
    assert "purpose: enrich this project" in out.out
    assert "OAuth" in out.out or "oauth" in out.out.lower()
    assert "node_count" not in out.out
    assert "context_map.md" in out.err
    assert (mini_project / ".extractum" / "context_map.md").is_file()


def test_graph_json_is_opt_in(mini_project, capsys, monkeypatch):
    monkeypatch.setenv("EXTRACTUM_SKIP_HF", "1")
    monkeypatch.setenv("EXTRACTUM_DISABLE_WEB", "1")
    assert main(["graph", str(mini_project), "--no-research", "--no-visual", "--json"]) == 0
    out = capsys.readouterr().out
    assert '"context_map"' in out
    assert "## this project" in out
    assert "pack_md" in out
