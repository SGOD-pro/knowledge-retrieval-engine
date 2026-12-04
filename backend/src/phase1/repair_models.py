"""Shared data models for Phase One PDF repair."""

from dataclasses import dataclass, field
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any, Literal
from urllib.parse import unquote, urlsplit
import re

from phase1.page_audit import PageAuditRecord
from phase1.telemetry import JobTelemetry

__all__ = [
    "PDFRepairResult",
    "RepairIssue",
    "RepairPatch",
    "_DamagedRegion",
    "_Heading",
    "_ImageAsset",
]

_S3_HOST = r"s3(?:[.-][a-z0-9-]+)*\.amazonaws\.com"


@dataclass(frozen=True, slots=True)
class RepairIssue:
    kind: Literal["heading", "image", "extraction", "table", "formula", "key_value", "missing_page"]
    line: int | None = None
    page: int | None = None
    target_id: str | None = None
    reason: str | None = None


@dataclass(frozen=True, slots=True)
class RepairPatch:
    target_id: str
    workspace_id: str
    source_version: str
    kind: str
    replacement: str
    evidence_text: str | None = None


@dataclass(frozen=True, slots=True)
class PDFRepairResult:
    markdown: str
    unresolved: tuple[RepairIssue, ...] = ()
    source_version: str | None = None
    published_version: str | None = None
    blocks: tuple[dict[str, Any], ...] = ()
    headings: tuple[dict[str, Any], ...] = ()
    figure_descriptions: dict[str, dict[str, Any]] = field(default_factory=dict, compare=False)
    telemetry: JobTelemetry | None = field(default=None, compare=False)
    page_report: tuple[PageAuditRecord, ...] = field(default=(), compare=False)
    source_sha256: str | None = field(default=None, compare=False)
    document_status: Literal["COMPLETE", "PARTIAL"] = field(default="COMPLETE", compare=False)

    def write_markdown(self, path: Path) -> None:
        """Publish the complete Markdown with an atomic replacement."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8", newline="", delete=False) as pending:
            staged = Path(pending.name)
            try:
                pending.write(self.markdown)
                pending.close()
                staged.replace(path)
            finally:
                staged.unlink(missing_ok=True)


@dataclass(frozen=True, slots=True)
class _Heading:
    line: int
    level: int
    text: str
    page: int | None
    odl_level: int | None
    target_id: str = ""
    bbox: tuple[float, float, float, float] | list[float] | None = None

    @property
    def markdown(self) -> str:
        return f"{'#' * self.level} {self.text}" if self.level else self.text

    def repair_with(self, proposal: object) -> str | None:
        if not isinstance(proposal, dict):
            return None
        level, title = proposal.get("level"), proposal.get("title")
        if type(level) is not int or not 0 <= level <= 6 or not isinstance(title, str):
            return None
        if title == self.text:
            return f"{'#' * level} {title}" if level else title
        rest = self.text.removeprefix(title)
        if level and title.strip() == title and title and rest != self.text and rest[:1].isspace():
            return f"{'#' * level} {title}\n\n{rest.lstrip()}"
        return None


@dataclass(frozen=True, slots=True)
class _DamagedRegion:
    target_id: str
    kind: Literal["table", "formula", "key_value", "missing_page"]
    start_line: int  # 0-based inclusive
    end_line: int    # 0-based exclusive
    suspect_text: str
    page: int | None
    bbox: list[float] | tuple[float, float, float, float] | None = None


@dataclass(frozen=True, slots=True)
class _ImageAsset:
    uri: str
    url: str = field(compare=False, repr=False)

    @classmethod
    def from_odl(cls, data: dict[str, object]) -> "_ImageAsset | None":
        uri, url = data.get("s3_uri"), data.get("url")
        if not isinstance(uri, str) or not isinstance(url, str):
            return None
        try:
            source, target = urlsplit(uri), urlsplit(url)
            if (source.scheme != "s3" or not source.hostname or not source.path
                    or target.scheme != "https" or target.username or target.password
                    or target.port not in (None, 443)):
                return None
        except ValueError:
            return None
        host = target.hostname or ""
        path = unquote(target.path)
        source_path = unquote(source.path)
        if (re.fullmatch(rf"{re.escape(source.hostname)}\.{_S3_HOST}", host) and path == source_path
                or re.fullmatch(_S3_HOST, host) and path == f"/{source.hostname}{source_path}"):
            return cls(uri, url)
        return None
