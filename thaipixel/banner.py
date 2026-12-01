"""FIGlet-style text banner rendering."""


def render_banner(text: str, font: str = "ansi_shadow", width: int = 80) -> str:
    """Render text as a plain FIGlet banner using the selected FIGfont."""
    if not text.strip():
        raise ValueError("banner text must not be empty")
    if width <= 0:
        raise ValueError("banner width must be greater than zero")
    try:
        from pyfiglet import Figlet
    except ImportError as error:
        raise RuntimeError(
            "Banner mode needs optional support; install it with "
            "python -m pip install -e \".[banner]\""
        ) from error
    try:
        return Figlet(font=font, width=width).renderText(text).rstrip("\n")
    except Exception as error:
        raise ValueError(f"could not render banner using font {font!r}: {error}") from error
