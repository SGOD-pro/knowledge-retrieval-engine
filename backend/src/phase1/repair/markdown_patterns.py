"""Markdown markers shared by repair planning and publication."""

import re

_HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(\S.*)$")
_IMAGE = re.compile(r'^ {0,3}!\[((?:\\.|[^\]\\])*)\]\((<[^>]+>|[^\s)]+)(?:\s+"[^"]*")?\)[ \t]*$')
