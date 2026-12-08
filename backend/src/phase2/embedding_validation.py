"""Compatibility entry point for phase2.embedding.preparation.validation."""

import sys

from phase2.embedding.preparation import validation as _implementation

sys.modules[__name__] = _implementation
