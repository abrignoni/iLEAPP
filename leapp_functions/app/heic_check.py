"""
Whether this computer can show HEIC photos, asked in the background before a run. The report shows
them with the decoder of the computer. Without one it links the original files, and nothing else in
the run changes, so this only ever adds a line: it delays nothing and stops nothing.
"""

import threading

import heicreader

LINE = "This computer can't open HEIC photos. The report will link the originals."
_answer = {"steps": []}


def _look():
    try:
        _answer["steps"] = heicreader.what_to_install()
    except OSError:  # the check itself failed, which says nothing about HEIC
        pass


def start(then=None):
    """ Ask once, in a thread that does not keep the program open. then is called from that
    thread with the steps, only when HEIC photos cannot be opened. """
    def look():
        _look()
        if then and steps():
            then(steps())
    thread = threading.Thread(target=look, name="heic-check", daemon=True)
    thread.start()
    return thread


def steps():
    """ What to install so that HEIC photos open, line by line. Empty while the check runs, when
    they open already, and when the check itself failed. """
    return _answer["steps"]


def print_steps(lines):
    """ The same advice, on the command line. """
    print("\n".join([LINE, "To see them in the report, install what this computer needs before the next run:"]
                    + [f"  {line}" for line in lines]), flush=True)
