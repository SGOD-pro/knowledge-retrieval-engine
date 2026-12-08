"""Compatibility entry point for phase1.repair.service."""

import sys

from phase1.repair import service as _implementation

if __name__ == "__main__":
    _implementation.main()
else:
    sys.modules[__name__] = _implementation
