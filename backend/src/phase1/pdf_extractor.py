"""Compatibility entry point for phase1.extraction.odl."""

import sys

from phase1.extraction import odl as _implementation

sys.modules[__name__] = _implementation
