from pydantic import Field as BaseField
from pydantic.fields import FieldInfo


def Field(*args, **kwargs) -> FieldInfo:  # noqa: N802
    return BaseField(*args, **kwargs)
