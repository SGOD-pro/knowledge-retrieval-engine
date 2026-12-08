"""Compatibility entry point for phase1.ingestion.upload."""

import sys

from phase1.ingestion import upload as _implementation

sys.modules[__name__] = _implementation
