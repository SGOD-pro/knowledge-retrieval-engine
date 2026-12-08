"""Resolve numbered evidence within the source's main or appendix numbering."""

import re
from collections import defaultdict

from phase2.contracts import SourceId
from phase2.embedding.preparation.serializers.evidence import (
    reference_labels,
    references,
)

_APPENDIX = re.compile(r"^\s*(?:[A-Z]\s+)?append(?:ix|ices)\b", re.I)


class EvidenceReferences:
    def __init__(self, blocks, memberships, caption_for, unavailable: set[str]):
        self.blocks = blocks
        self.unavailable = unavailable
        self.labels = defaultdict(set)
        self.alphabetic_labels = defaultdict(set)
        for key, block in blocks.items():
            scope = self._appendix(memberships.get(key, ()))
            for label in reference_labels(block, caption_for(block)):
                self.labels[scope, label].add(key)
                if label[1][0].isalpha():
                    self.alphabetic_labels[label].add(key)

    def _appendix(self, heading_ids) -> SourceId | None:
        return next((key for key in reversed(heading_ids)
                     if _APPENDIX.match(self.blocks[str(key)].get("content") or "")), None)

    def resolve(self, text: str, anchor: SourceId, heading_ids) -> set[str]:
        scope = self._appendix(heading_ids)
        resolved = set()
        for label in references(text):
            candidates = (self.alphabetic_labels.get(label, ()) if label[1][0].isalpha()
                          else self.labels.get((scope, label), ()))
            if len(candidates) == 1:
                target = next(iter(candidates))
                if (target != str(anchor) and target not in self.unavailable
                        and self.blocks[target]["status"] == "evidence"):
                    resolved.add(target)
        return resolved
