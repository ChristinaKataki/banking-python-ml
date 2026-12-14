"""Bank field checks shared by API and form handlers."""


def validate_bank(data):
    """Return the first field error, or None if both fields are valid."""
    for field, limit in (("name", 150), ("location", 255)):
        value = data.get(field)
        if not isinstance(value, str) or not value.strip():
            return f"{field} must be a non-empty string."

        # SQL Server measures NVARCHAR capacity in UTF-16 code units.
        try:
            length = len(value.strip().encode("utf-16-le")) // 2
        except UnicodeEncodeError:
            return f"{field} contains invalid Unicode."
        if length > limit:
            return f"{field} exceeds the limit of {limit} UTF-16 units."
    return None
