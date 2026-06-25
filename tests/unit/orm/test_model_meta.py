import pytest

from surorm.orm.models import _RELATION_REGISTRY, Model, Relation


class User(Model):
    __table__ = 'user'
    name: str


class Post(Model):
    __table__ = 'post'
    title: str


class Likes(Relation):
    __table__ = 'likes'


def test_relation_registered():
    assert Likes in _RELATION_REGISTRY


def test_relation_registry_entry_shape():
    entry = _RELATION_REGISTRY[Likes]
    assert 'in_' in entry
    assert 'out' in entry


def test_plain_model_not_registered():
    assert User not in _RELATION_REGISTRY
    assert Post not in _RELATION_REGISTRY


def test_missing_attribute_raises():
    with pytest.raises(AttributeError):
        _ = User.nonexistent
