"""Compatibility entry point for phase1.extraction.service."""

import sys

from phase1.extraction import service as _implementation

sys.modules[__name__] = _implementation
