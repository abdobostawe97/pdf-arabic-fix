import subprocess
import sys
from pathlib import Path

from pdf_arabic_fix import fix
from pdf_arabic_fix.cli import main


def test_text_command_prints_fixed_string(capsys):
    assert main(["text", "سلام"]) == 0
    out = capsys.readouterr().out.strip()
    assert out == fix("سلام")


def test_text_command_shape_only_keeps_logical_order(capsys):
    from pdf_arabic_fix import reshape

    assert main(["text", "--shape-only", "سلام"]) == 0
    out = capsys.readouterr().out.strip()
    assert out == reshape("سلام")


def test_file_command_roundtrip(tmp_path, capsys):
    source = tmp_path / "in.txt"
    target = tmp_path / "out.txt"
    source.write_text("سلام\nعليكم\n", encoding="utf-8")
    assert main(["file", str(source), "-o", str(target)]) == 0
    assert target.read_text(encoding="utf-8") == fix("سلام") + "\n" + fix("عليكم") + "\n"


def test_demo_command_writes_pdf(tmp_path, capsys):
    output = tmp_path / "demo.pdf"
    assert main(["demo", "-o", str(output)]) == 0
    assert output.exists()
    assert output.read_bytes()[:4] == b"%PDF"


def test_module_entry_point_runs():
    result = subprocess.run(
        [sys.executable, "-m", "pdf_arabic_fix.cli", "--version"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "pdf-arabic-fix" in result.stdout


def test_unknown_command_exits_with_usage():
    result = subprocess.run(
        [sys.executable, "-m", "pdf_arabic_fix.cli", "nope"],
        capture_output=True,
        text=True,
    )
    assert result.returncode != 0
