"""Compatibility entry point for phase1.ingestion.validation."""

import sys

from phase1.ingestion import validation as _implementation

sys.modules[__name__] = _implementation
