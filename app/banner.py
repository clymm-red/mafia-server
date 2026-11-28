import os
import sys


_BANNER = (
    "   ▄▄▄▄███▄▄▄▄      ▄████████    ▄████████  ▄█     ▄████████",
    " ▄██▀▀▀███▀▀▀██▄   ███    ███   ███    ███ ███    ███    ███",
    " ███   ███   ███   ███    ███   ███    █▀  ███▌   ███    ███",
    " ███   ███   ███   ███    ███  ▄███▄▄▄     ███▌   ███    ███",
    " ███   ███   ███ ▀███████████ ▀▀███▀▀▀     ███▌ ▀███████████",
    " ███   ███   ███   ███    ███   ███        ███    ███    ███",
    " ███   ███   ███   ███    ███   ███        ███    ███    ███",
    "  ▀█   ███   █▀    ███    █▀    ███        █▀     ███    █▀\n",
)

_GRAY_TOP = 253
_GRAY_BOTTOM = 238
_RESET = "\033[0m"


def _is_tty() -> bool:
    isatty = getattr(sys.stdout, "isatty", None)

    if isatty is None or not isatty():
        return False

    return os.getenv("TERM") != "dumb"


def _stdout_supports_color() -> bool:
    return _is_tty() and not os.getenv("NO_COLOR")


def _clear_screen() -> None:
    """Очищает видимую область терминала, не трогая scrollback."""

    if _is_tty():
        print("\033[2J\033[H", end="", flush=True)


def _print_banner() -> None:
    """Печатает ASCII-баннер с градиентом от светлого к тёмному."""
    print()

    if not _stdout_supports_color():
        print("\n".join(_BANNER))
        return

    last = len(_BANNER) - 1

    for index, line in enumerate(_BANNER):
        gray = round(_GRAY_TOP + (_GRAY_BOTTOM - _GRAY_TOP) * index / last)
        print(f"\033[38;5;{gray}m{line}{_RESET}")


def refresh():
    _clear_screen()
    _print_banner()
