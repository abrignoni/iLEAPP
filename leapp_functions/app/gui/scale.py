"""
How large to draw the window on a Windows display with a scale above 100 %.
Unless a program says it can deal with the scale, Windows draws it at 100 % and stretches the
picture, which blurs it. This module says so as it is imported, before there is a window, and
px() gives the sizes of the window at that scale. macOS and Linux keep the sizes as written.
"""

import ctypes
import sys

STANDARD_DPI = 96  # the pixels per inch of a scale of 100 %
SYSTEM_AWARE = 1


def factor(platform=sys.platform):
    """ The scale of the main display, 1 for 100 %, once the program has declared that it draws
    at that scale. 1 where it cannot be declared: Windows then goes on stretching the window.
    https://learn.microsoft.com/en-us/windows/win32/hidpi/high-dpi-desktop-application-development-on-windows """
    if platform != "win32":
        return 1
    try:
        # Both looked up first: Windows before 10 version 1607 has only the second, and
        # declaring the scale without knowing it would make the window small
        dpi, declare = ctypes.windll.user32.GetDpiForSystem, ctypes.windll.shcore.SetProcessDpiAwareness
    except (AttributeError, OSError):
        return 1
    try:
        declare(SYSTEM_AWARE)
    except OSError:
        pass  # already declared
    # A program that has not declared it is told STANDARD_DPI, whatever the scale
    return max(dpi() / STANDARD_DPI, 1)


FACTOR = factor()


def px(size):
    """ A size in pixels at the scale of the display. """
    return round(size * FACTOR)
