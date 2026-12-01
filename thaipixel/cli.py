"""Command-line interface for Thai-Pixel."""

import argparse
import difflib
import re
import sys
from typing import Optional, Sequence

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
            self._print_message('Suggestion: add the text to render, for example: thaipixel "แพ้ = CE+" --mode ansi\n', sys.stderr)
        self._print_message("Suggestion: run 'thaipixel --help' to see options and examples.\n", sys.stderr)
        self.exit(2)


def main(argv: Optional[Sequence[str]] = None) -> int:
    palette_help = "color palette: " + ", ".join(PALETTES)
    parser = HelpfulArgumentParser(
        prog="thaipixel",
        description="Render Thai text as pixel art for images or terminal output.",
        epilog=('Examples:\n'
                '  thaipixel "แพ้ = CE+" --mode image --palette cyan-white --output pae.png\n'
                '  thaipixel "แพ้ = CE+" --mode ansi --glitch-text rgb'),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("text", help='Thai text, for example "แพ้ = CE+"')
    parser.add_argument("--mode", default="ansi", choices=("image", "text", "ansi"))
    parser.add_argument("--pixel-cols", type=_positive_int, default=80)
    parser.add_argument("--output-width", type=_positive_int, default=None, help="final image width in pixels (image mode only)")
    parser.add_argument("--output", default=None, help="output image or text path (image default: out.png)")
    parser.add_argument("--palette", type=_palette_name, metavar="NAME", help=palette_help)
    font_options = parser.add_mutually_exclusive_group()
    font_options.add_argument("--font", choices=tuple(BUNDLED_FONTS), default="sarabun-bold",
                              help="bundled Thai font (default: sarabun-bold)")
    font_options.add_argument("--font-path", default=None,
                              help="path to a .ttf/.otf font file; overrides the bundled default")
    parser.add_argument("--cell-glyphs", default=None, metavar="CHARS",
                        help="cycle these letters/numbers through filled text cells, e.g. กขฮ๑")
    parser.add_argument("--glitch", type=_non_negative_float, default=0.0)
    parser.add_argument("--seed", type=int, default=None, help="lock glitch randomness for reproducible output")
    parser.add_argument("--glitch-text", default="off", choices=("off", "rgb", "full"))
    args = parser.parse_args(argv)
    font_options = {"font_name": args.font} if args.font_path is None else {"font_path": args.font_path}

    if args.mode == "image" and args.cell_glyphs is not None:
        parser.error("--cell-glyphs is available only in text and ansi modes")
    if args.mode in ("text", "ansi") and args.output_width is not None:
        parser.error("โหมดนี้ใช้ --pixel-cols แทน; --output-width ใช้ได้เฉพาะโหมด image")

    if args.mode == "image":
        try:
            image = render_thai(args.text, mode="image", pixel_cols=args.pixel_cols,
                                output_width=args.output_width or 1200, palette=args.palette,
                                glitch=args.glitch, seed=args.seed, **font_options)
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
        try:
            rendered = render_thai(args.text, mode=args.mode, pixel_cols=args.pixel_cols,
                                   palette=args.palette, glitch_text=args.glitch_text, seed=args.seed,
                                   cell_glyphs=args.cell_glyphs, **font_options)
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
            print(f"saved text {args.output}")
        else:
            print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
