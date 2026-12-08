"""Compatibility entry point for phase1.publication.tables."""

import sys

from phase1.publication import tables as _implementation

sys.modules[__name__] = _implementation
