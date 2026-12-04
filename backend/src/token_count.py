"""Offline token bounds shared by text pipelines."""


def proven_token_upper_bound(text: str) -> int:
    """Calculate mathematically proven upper bound on BPE tokens.

    In UTF-8 byte encoding, every BPE token represents at least one byte.
    Therefore, len(text.encode('utf-8')) is a mathematically proven upper bound on token count.
    """
    if not text:
        return 0
    return len(text.encode("utf-8"))
