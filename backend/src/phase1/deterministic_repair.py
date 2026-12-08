"""Compatibility entry point for phase1.repair.deterministic.service."""

import sys

from phase1.repair.deterministic import service as _implementation

sys.modules[__name__] = _implementation
