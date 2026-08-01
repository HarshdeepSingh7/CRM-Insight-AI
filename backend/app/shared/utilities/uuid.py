import uuid


def generate_uuid() -> uuid.UUID:
    """Generate a random UUID v4."""
    return uuid.uuid4()


def uuid_to_string(uid: uuid.UUID) -> str:
    """Convert a UUID object to string representation."""
    return str(uid)


def string_to_uuid(uid_str: str) -> uuid.UUID:
    """Parse a UUID string into a UUID object."""
    return uuid.UUID(uid_str)
