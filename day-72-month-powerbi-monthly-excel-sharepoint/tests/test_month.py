import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import month  # noqa: E402


def test_only_pattern_files_are_used():
    use, skip = month.scan()
    names = [p.name for p, _ in use]
    assert names == [f"Sales_2027-{m:02d}.xlsx" for m in range(1, 7)]
    assert any("Copy" in p.name for p, _ in skip)


def test_renamed_column_is_mapped():
    use, _ = month.scan()
    april = [p for p, m in use if m == "2027-04"][0]
    header, missing, _ = month.read_table(april)
    assert "Revenue" in header and not missing


def test_every_month_present_and_month_comes_from_file_name():
    use, _ = month.scan()
    rows, _ = month.combine(use)
    assert sorted({r["Month"] for r in rows}) == [f"2027-{m:02d}" for m in range(1, 7)]
    assert all(r["Date"].strftime("%Y-%m") == r["Month"] for r in rows)


def test_extra_column_is_reported_not_fatal():
    use, _ = month.scan()
    _, problems = month.combine(use)
    assert any("Notes" in p for p in problems)


def test_month_on_month_change():
    use, _ = month.scan()
    rows, _ = month.combine(use)
    s = month.summary(rows)
    assert s[0][2] == "" and all(c.startswith(("+", "-")) for _, _, c in s[1:])
