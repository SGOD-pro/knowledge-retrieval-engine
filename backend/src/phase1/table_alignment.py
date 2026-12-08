"""Compatibility entry point for phase1.repair.structure.table_alignment."""

import sys

from phase1.repair.structure import table_alignment as _implementation

sys.modules[__name__] = _implementation
