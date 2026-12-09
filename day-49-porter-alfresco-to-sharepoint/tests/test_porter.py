import pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import porter  # noqa: E402

subprocess.run([sys.executable, str(ROOT / "scripts" / "make_sample_data.py")], check=True, capture_output=True)
ROWS = porter.load(ROOT / "data" / "alfresco_inventory.csv")
REPORT, SEV = porter.assess(ROWS)


def codes(level=None):
    return {x["code"] for x in REPORT if level is None or x["level"] == level}


def test_blockers_found():
    assert {"invalid-characters", "path-too-long", "file-too-large", "unmapped-authority"} <= codes("BLOCK")


def test_lock_file_skipped_and_versions_warned():
    assert "lock-file" in codes("SKIP")
    assert "deep-versions" in codes("WARN")


def test_leaver_and_unique_permissions_warned():
    assert {"leaver-author", "unique-permissions"} <= codes("WARN")


def test_waves_hold_back_blocked_items():
    waves = {w["site"]: w for w in porter.plan(ROWS, REPORT)}
    assert waves["finance"]["held_back"] == 3
    assert waves["hr"]["unique_permission_items"] == 31
    assert list(waves) == ["quality", "projects", "finance", "hr"]


def test_validate_catches_missing_size_and_versions():
    res = porter.validate(ROWS, "finance", porter.load(ROOT / "out" / "target_manifest_finance.csv"), REPORT)
    assert res["missing"] == ["wks-1151"]
    assert res["size_mismatch"] and res["version_mismatch"]
    assert res["pass"] is False


def test_target_path_limit():
    long_row = next(r for r in ROWS if r["node_id"] == "wks-1041")
    assert len(porter.target_path(long_row)) > porter.MAX_PATH
