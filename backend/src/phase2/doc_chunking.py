"""Compatibility entry point for phase2.chunking.service."""

import sys

from phase2.chunking import service as _implementation

sys.modules[__name__] = _implementation
