"""Compatibility entry point for phase2.chunking.narrative."""

import sys

from phase2.chunking import narrative as _implementation

sys.modules[__name__] = _implementation
