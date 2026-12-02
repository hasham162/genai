"""Roman Urdu normalization utilities."""


def normalize_roman_urdu(text: str) -> str:
    """
    Normalize Roman Urdu spelling variations.

    Examples:
        kitna → kitna
        kitni → kitna
        kithni → kitna
        hai → hai
        hy → hai
        chahiye → chahiye
        chaheye → chahiye
    """
    text = text.lower()

    # Normalization rules
    normalizations = {
        # Numbers/quantity variations
        "kithni": "kitni",
        "kith": "kit",
        "kitne": "kitna",
        # Verb variations
        "hy": "hai",
        "hae": "hai",
        # Want/need variations
        "chaheye": "chahiye",
        "chahi": "chahiye",
        "cahiye": "chahiye",
        # Available variations
        "availble": "available",
        "availabel": "available",
        # Payment method
        "cod": "cod",
        "cid": "cod",
    }

    for incorrect, correct in normalizations.items():
        text = text.replace(incorrect, correct)

    return text


def extract_key_terms(text: str) -> list[str]:
    """Extract key terms from text."""
    # TODO: Implement in Phase 4
    return text.split()
