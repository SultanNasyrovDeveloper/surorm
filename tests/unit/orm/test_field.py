import pytest

from surorm.orm.computed import ComputedMeta
from surorm.orm.field import Field


def test_plain_field_has_no_computed_meta():
    field_info = Field(default='x')
    assert not any(isinstance(m, ComputedMeta) for m in field_info.metadata)


def test_computed_field_attaches_computed_meta():
    builder = lambda cls: cls  # noqa: E731
    field_info = Field(computed=builder, computed_in='orm')

    markers = [m for m in field_info.metadata if isinstance(m, ComputedMeta)]
    assert len(markers) == 1
    assert markers[0].computed is builder
    assert markers[0].computed_in == 'orm'


def test_computed_field_defaults_default_to_none():
    field_info = Field(computed=lambda cls: cls, computed_in='orm')
    assert field_info.default is None


def test_computed_field_respects_explicit_default():
    field_info = Field(computed=lambda cls: cls, computed_in='orm', default='explicit')
    assert field_info.default == 'explicit'


def test_invalid_computed_in_raises():
    with pytest.raises(ValueError, match='computed_in'):
        Field(computed=lambda cls: cls, computed_in='bogus')


def test_missing_computed_in_raises():
    with pytest.raises(ValueError, match='computed_in'):
        Field(computed=lambda cls: cls)


def test_computed_in_without_computed_raises():
    with pytest.raises(ValueError, match='computed'):
        Field(computed_in='orm')


def test_computed_field_metadata_survives_model_json_schema():
    from pydantic import BaseModel

    # Isolated from surorm's DataType/RecordID schema quirks (which independently
    # break model_json_schema() for any real Model) — this only exercises whether
    # attaching ComputedMeta via FieldInfo.metadata (rather than json_schema_extra,
    # which raises PydanticSerializationError for non-JSON values like a lambda)
    # keeps schema generation working.
    class Plain(BaseModel):
        name: str
        upper_name: str | None = Field(computed=lambda cls: cls.name, computed_in='orm')

    Plain.model_json_schema()
