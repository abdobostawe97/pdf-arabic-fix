"""Command line: fix Arabic text for PDF output, or build the demo page."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .core import fix, reshape


def _fix_line(line: str, args) -> str:
    if args.shape_only:
        return reshape(line, ligatures=not args.no_ligatures, tashkeel=args.tashkeel)
    return fix(
        line,
        tashkeel=args.tashkeel,
        ligatures=not args.no_ligatures,
        direction=args.direction,
    )


def _common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--tashkeel",
        choices=("keep", "strip"),
        default="keep",
        help="keep harakat (default) or strip them",
    )
    parser.add_argument(
        "--direction",
        choices=("auto", "rtl", "ltr"),
        default="auto",
        help="base direction for the bidirectional pass (default: auto)",
    )
    parser.add_argument(
        "--no-ligatures",
        action="store_true",
        help="do not merge lam+alef into the lam-alef ligature",
    )


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="pdf-arabic-fix",
        description="Fix Arabic text so a PDF writer draws it correctly "
        "(letter joining, lam-alef, bidirectional order).",
    )
    parser.add_argument("--version", action="version", version=f"pdf-arabic-fix {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    text_cmd = sub.add_parser("text", help="print the fixed form of one string")
    text_cmd.add_argument("value", help="the text to fix (quote it in the shell)")
    text_cmd.add_argument(
        "--shape-only",
        action="store_true",
        help="only reshape letters, do not reorder (debugging)",
    )
    _common(text_cmd)

    file_cmd = sub.add_parser("file", help="fix a UTF-8 text file, one line at a time")
    file_cmd.add_argument("input", help="input file, or - for stdin")
    file_cmd.add_argument("-o", "--output", help="output file (default: stdout)")
    file_cmd.add_argument("--shape-only", action="store_true", help="only reshape letters")
    _common(file_cmd)

    demo_cmd = sub.add_parser("demo", help="write the before/after demo PDF")
    demo_cmd.add_argument("-o", "--output", default="arabic-before-after.pdf")
    demo_cmd.add_argument("--font-file", default=None, help="use another .ttf for the demo")

    args = parser.parse_args(argv)

    if args.command == "text":
        print(_fix_line(args.value, args))
        return 0

    if args.command == "file":
        if args.input == "-":
            raw = sys.stdin.read()
        else:
            raw = Path(args.input).read_text(encoding="utf-8")
        fixed = "\n".join(_fix_line(line, args) for line in raw.split("\n"))
        if args.output:
            Path(args.output).write_text(fixed, encoding="utf-8")
            print(f"wrote {args.output}", file=sys.stderr)
        else:
            sys.stdout.write(fixed)
        return 0

    if args.command == "demo":
        try:
            from .demo import build
        except ImportError:  # pragma: no cover - reportlab missing
            print("the demo needs reportlab: pip install 'pdf-arabic-fix[reportlab]'", file=sys.stderr)
            return 1
        path = build(args.output, font_file=args.font_file)
        print(f"wrote {path}", file=sys.stderr)
        return 0

    return 2


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
