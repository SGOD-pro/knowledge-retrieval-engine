"""Compatibility entry point for phase1.publication.coverage."""

import sys

from phase1.publication import coverage as _implementation

sys.modules[__name__] = _implementation
