from typing import Optional


class Option:
    """Marker for nullable fields. Option[T] resolves to Optional[T] at runtime."""

    def __class_getitem__(cls, item_type):
        return Optional[item_type]
