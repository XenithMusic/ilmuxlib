import sys
from typing import TextIO

out:TextIO = sys.stdout

def setOutputSource(source:TextIO):
    global out
    """
    Changes which stream regions will be drawn to.
    Defaults to sys.stdout.

    Arguments:
        source (TextIO)
            The stream regions will be drawn to.
            This is, most commonly, sys.stdout or sys.stderr.

    Errors:
        TypeError: source is not a TextIO.

    Returns:
        The new source, for chaining.
    """
    if not isinstance(source,TextIO):
        raise TypeError("source is not TextIO")
    out = source