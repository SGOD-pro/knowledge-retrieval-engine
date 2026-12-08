"""Immutable identity, timing, and mode for one repair job."""

import resource
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RepairRun:
    t_start: float
    active_job_id: str
    active_version: str
    workspace_id: str
    region: str
    stubbed: bool
    deterministic_only: bool
    upload_ms: float
    odl_ms: float
    deadline: float


def _peak_rss_bytes() -> int | None:
    try:
        # On Linux ru_maxrss is in KiB.
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024
    except Exception:
        return None
