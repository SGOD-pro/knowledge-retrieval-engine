"""Compatibility entry point for phase1.publication.replay."""

import sys

from phase1.publication import replay as _implementation

sys.modules[__name__] = _implementation
