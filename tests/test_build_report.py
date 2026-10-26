import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_report", ROOT / "scripts" / "build_report.py")
build_report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_report)


def test_markers_are_resolved():
    src = ("# T\n\nKeep.\n\n<!-- full:start -->\n> [!NOTE]\n> $x$\n<!-- full:end -->\n\n"
           "See <!-- full:start -->(Figure A1)<!-- full:end --><!-- report: (Figure A1 in the full report) -->.\n")
    out = build_report.build(src)
    assert "[!NOTE]" not in out and "full:" not in out
    assert "See (Figure A1 in the full report)." in out and "\n\n\n" not in out
    assert out.startswith(build_report.HEADER)


def test_unbalanced_markers_raise():
    with pytest.raises(ValueError):
        build_report.build("<!-- full:start --> text")


def test_report_is_up_to_date():
    if not build_report.TARGET.exists():
        pytest.skip("REPORT.md not generated yet")
    assert build_report.TARGET.read_text(encoding="utf-8") == build_report.build(build_report.SOURCE.read_text(encoding="utf-8"))
