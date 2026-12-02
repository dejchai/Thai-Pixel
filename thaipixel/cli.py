"""Command-line interface for Thai-Pixel."""

import argparse
import difflib
import os
import re
import shutil
import sys
import unicodedata
from typing import Optional, Sequence

from .banner import render_banner
from .core import render_thai
from .palette import PALETTES
from .shaping import BUNDLED_FONTS


def _positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"expected a positive integer, got {value!r}; for example, use 100") from error
    if number <= 0:
        raise argparse.ArgumentTypeError(f"value must be greater than zero, got {number}; use a positive value such as 100")
    return number


def _non_negative_float(value: str) -> float:
    try:
        number = float(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"expected a number, got {value!r}; for example, use 0.4") from error
    if number < 0:
        raise argparse.ArgumentTypeError(f"value must not be negative, got {number}; try --glitch 0.4 or --glitch 0")
    return number


def _palette_name(value: str) -> str:
    if value in PALETTES:
        return value
    palette_names = tuple(PALETTES)
    if value.lower() in ("blue-white", "bluewhite"):
        suggestion = "cyan-white"
    else:
        match = difflib.get_close_matches(value.lower(), palette_names, n=1, cutoff=0.4)
        suggestion = match[0] if match else None
    message = f"unknown palette {value!r}. Available palettes: {', '.join(palette_names)}."
    if suggestion:
        message += f" Did you mean {suggestion!r}?"
    raise argparse.ArgumentTypeError(message)


def _supports_ansi(stream) -> bool:
    """Return whether colored ANSI output is appropriate for this terminal."""
    try:
        if not stream.isatty():
            return False
    except (AttributeError, OSError, ValueError):
        return False
    term = os.environ.get("TERM")
    if term and term.lower() == "dumb":
        return False
    if sys.platform == "win32":
        # Windows Terminal advertises ANSI support with WT_SESSION; TERM is
        # commonly unset there, so it cannot be required on Windows.
        return bool(os.environ.get("WT_SESSION"))
    return bool(term)


def _clamp_ansi_width(pixel_cols: int, reserve: int = 0) -> int:
    """Keep ANSI output clear of the terminal's right edge."""
    terminal_width = shutil.get_terminal_size().columns
    maximum = max(1, terminal_width - 2 - reserve)
    if pixel_cols > maximum:
        print(
            f"Warning: clamped --pixel-cols from {pixel_cols} to {maximum} to fit terminal width.",
            file=sys.stderr,
        )
        return maximum
    return pixel_cols


def _warn_risky_cell_glyphs(cell_glyphs: Optional[str]) -> None:
    if not cell_glyphs:
        return
    has_combining = any(unicodedata.combining(char) for char in cell_glyphs)
    has_thai = any("\u0e00" <= char <= "\u0e7f" for char in cell_glyphs)
    if has_combining or has_thai:
        print(
            "Warning: --cell-glyphs contains Thai or combining characters; "
            "they may shift the PowerShell cursor. Prefer single-width glyphs without vowel marks.",
            file=sys.stderr,
        )


def _write_ansi_art(rendered: str, use_ansi: bool) -> None:
    """Write completed art and leave a best-effort color reset on the terminal."""
    try:
        sys.stdout.write(rendered + "\n")
        sys.stdout.flush()
    finally:
        if use_ansi:
            try:
                sys.stdout.write("\x1b[0m")
                sys.stdout.flush()
            except (OSError, ValueError):
                # A broken output pipe may also reject the reset sequence.
                pass


class HelpfulArgumentParser(argparse.ArgumentParser):
    """Argument parser that adds practical hints to command-line errors."""

    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        self._print_message(f"{self.prog}: error: {message}\n", sys.stderr)
        unknown_option = re.search(r"unrecognized arguments: (\S+)", message)
        if unknown_option:
            option = unknown_option.group(1)
            if option.startswith("--"):
                valid_options = [item for action in self._actions for item in action.option_strings if item.startswith("--")]
                match = difflib.get_close_matches(option, valid_options, n=1, cutoff=0.55)
                if match:
                    self._print_message(f"Suggestion: did you mean {match[0]}?\n", sys.stderr)
        if "required: text" in message:
            self._print_message('Suggestion: add the text to render, for example: thaipixel "แพ้ = ชนะ" --mode ansi\n', sys.stderr)
        self._print_message("Suggestion: run 'thaipixel --help' to see options and examples.\n", sys.stderr)
        self.exit(2)


def main(argv: Optional[Sequence[str]] = None) -> int:
    palette_help = "color palette: " + ", ".join(PALETTES)
    parser = HelpfulArgumentParser(
        prog="thaipixel",
        description="Render Thai text as pixel art for images or terminal output.",
        epilog=('Examples:\n'
                '  thaipixel "แพ้ = ชนะ" --mode image --palette cyan-white --output pae.png\n'
                '  thaipixel "แพ้ = ชนะ" --mode ansi --glitch-text rgb\n'
                '  thaipixel "แพ้ = ชนะ" --mode text --glitch-text rgb --font noto-sans-thai --cell-glyphs "x"'),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("text", help='Thai text, for example "แพ้ = ชนะ"')
    parser.add_argument("--mode", default="ansi", choices=("image", "text", "ansi", "banner"))
    parser.add_argument("--pixel-cols", type=_positive_int, default=80)
    parser.add_argument("--banner-font", default="ansi_shadow",
                        help="FIGlet font for banner mode (default: ansi_shadow)")
    parser.add_argument("--banner-width", type=_positive_int, default=80,
                        help="maximum banner width in columns (default: 80)")
    parser.add_argument("--output-width", type=_positive_int, default=None, help="final image width in pixels (image mode only)")
    parser.add_argument("--output", default=None, help="output image or text path (image default: out.png)")
    parser.add_argument("--palette", type=_palette_name, metavar="NAME", help=palette_help)
    font_options = parser.add_mutually_exclusive_group()
    font_options.add_argument("--font", choices=tuple(BUNDLED_FONTS), default="sarabun-bold",
                              help="bundled Thai font (default: sarabun-bold)")
    font_options.add_argument("--font-path", default=None,
                              help="path to a .ttf/.otf font file; overrides the bundled default")
    parser.add_argument("--cell-glyphs", default=None, metavar="CHARS",
                        help="optional repeating glyph pattern for filled cells or image texture, e.g. กขฮ๑")
    parser.add_argument("--shadow", action="store_true", help="add a dark shadow down and right")
    parser.add_argument("--shadow-palette", type=_palette_name, metavar="NAME",
                        help="palette used for the shadow (requires --shadow)")
    parser.add_argument("--glitch", type=_non_negative_float, default=0.0)
    parser.add_argument("--seed", type=int, default=None, help="lock glitch randomness for reproducible output")
    parser.add_argument("--glitch-text", default="off", choices=("off", "rgb", "full"))
    parser.add_argument("--safe", action="store_true",
                        help="plain ansi-mode output, clamped width, and built-in single-cell glyphs")
    parser.add_argument("--plain", "--no-ansi", dest="plain", action="store_true",
                        help="disable ANSI colors in ansi mode")
    args = parser.parse_args(argv)
    font_options = {"font_name": args.font} if args.font_path is None else {"font_path": args.font_path}

    if args.shadow_palette is not None and not args.shadow:
        parser.error("--shadow-palette requires --shadow")
    if args.mode != "image" and args.output_width is not None:
        parser.error("--output-width is available only in image mode")
    if args.mode == "banner" and args.cell_glyphs is not None:
        parser.error("--cell-glyphs is not used in banner mode")
    if args.mode != "ansi" and (args.safe or args.plain):
        parser.error("--safe and --plain/--no-ansi are available only in ansi mode")

    if args.mode == "banner":
        try:
            rendered = render_banner(args.text, font=args.banner_font, width=args.banner_width)
        except (RuntimeError, ValueError) as error:
            print(f"error: {error}", file=sys.stderr)
            return 1
        if args.output:
            try:
                with open(args.output, "w", encoding="utf-8", newline="") as output_file:
                    output_file.write(rendered + "\n")
            except OSError as error:
                print(f"error: could not save banner to {args.output!r}: {error}", file=sys.stderr)
                return 1
            print(f"saved banner {args.output}")
        else:
            print(rendered)
        return 0

    if args.mode == "ansi":
        _warn_risky_cell_glyphs(args.cell_glyphs)
        if args.safe and args.cell_glyphs:
            print("Warning: --safe uses built-in block glyphs and ignores --cell-glyphs.", file=sys.stderr)
        ansi_pixel_cols = _clamp_ansi_width(args.pixel_cols, reserve=2 if args.shadow else 0)
        use_ansi = (
            not args.safe
            and not args.plain
            and args.output is None
            and _supports_ansi(sys.stdout)
        )
        ansi_cell_glyphs = None if args.safe else args.cell_glyphs
    else:
        ansi_pixel_cols = args.pixel_cols
        use_ansi = False
        ansi_cell_glyphs = args.cell_glyphs

    if args.mode == "image":
        try:
            image = render_thai(args.text, mode="image", pixel_cols=args.pixel_cols,
                                output_width=args.output_width or 1200, palette=args.palette,
                                glitch=args.glitch, seed=args.seed,
                                cell_glyphs=args.cell_glyphs, shadow=args.shadow,
                                shadow_palette=args.shadow_palette, **font_options)
        except (OSError, ValueError, RuntimeError) as error:
            print(f"error: {error}", file=sys.stderr)
            print('Suggestion: install optional shaping support with python -m pip install -e ".[thai-shaping]" and ensure a Thai font is installed.', file=sys.stderr)
            return 1
        try:
            image.save(args.output or "out.png")
        except OSError as error:
            print(f"error: could not save image to {(args.output or 'out.png')!r}: {error}", file=sys.stderr)
            print("Suggestion: choose an existing writable folder with --output, for example --output pae.png.", file=sys.stderr)
            return 1
        print(f"saved {args.output or 'out.png'} size={image.size}")
    else:
        render_mode = "ansi" if args.mode == "ansi" and use_ansi else "text"
        try:
            rendered = render_thai(
                args.text,
                mode=render_mode,
                pixel_cols=ansi_pixel_cols,
                palette=args.palette,
                glitch_text=args.glitch_text,
                seed=args.seed,
                cell_glyphs=ansi_cell_glyphs,
                allow_combining_glyphs=(args.mode == "ansi"),
                shadow=args.shadow,
                shadow_palette=args.shadow_palette,
                **font_options,
            )
        except (OSError, ValueError, RuntimeError) as error:
            print(f"error: {error}", file=sys.stderr)
            print('Suggestion: install optional support with python -m pip install -e ".[thai-shaping]".', file=sys.stderr)
            return 1
        if args.output:
            try:
                with open(args.output, "w", encoding="utf-8", newline="") as output_file:
                    output_file.write(rendered)
            except OSError as error:
                print(f"error: could not save text to {args.output!r}: {error}", file=sys.stderr)
                return 1
            message_stream = sys.stderr if args.mode == "ansi" else sys.stdout
            print(f"saved text {args.output}", file=message_stream)
        elif args.mode == "ansi":
            _write_ansi_art(rendered, use_ansi)
        else:
            print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
