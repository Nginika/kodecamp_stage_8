def sanitize_slug(text: str) -> str:
    """Converts a string into a clean URL-friendly slug."""
    return text.lower().strip().replace(" ", "-")
''')