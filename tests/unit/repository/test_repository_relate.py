import asyncio

from surorm.data_model import String
from surorm.orm.models import Model, Relation
from surorm.repository import Repository


class User(Model):
    __table__ = 'user'
    name: String


class Post(Model):
    __table__ = 'post'
    title: String


class Likes(Relation):
    __table__ = 'likes'


class UserRepository(Repository[User]):
    pass


class FakeSession:
    def __init__(self) -> None:
        self.executed_statements = []

    async def execute(self, stmt, vars=None):
        self.executed_statements.append(stmt)

        class FakeResult:
            @staticmethod
            def first():
                return None

            @staticmethod
            def all():
                return []

        return FakeResult()


def test_relate_builds_relate_statement_from_endpoint_ids():
    session = FakeSession()
    repo = UserRepository(session)
    alice = User(id='user:alice', name='Alice')
    post = Post(id='post:1', title='Hello')

    asyncio.run(repo.relate(alice, Likes, post))

    stmt = session.executed_statements[0]
    assert stmt.sql() == 'RELATE user:alice->likes->post:1 RETURN AFTER'


def test_relate_passes_extra_fields_via_set_clause():
    session = FakeSession()
    repo = UserRepository(session)
    alice = User(id='user:alice', name='Alice')
    post = Post(id='post:1', title='Hello')

    asyncio.run(repo.relate(alice, Likes, post, rating=5))

    stmt = session.executed_statements[0]
    assert stmt._set_clause.fields == {'rating': 5}
    assert stmt.sql() == 'RELATE user:alice->likes->post:1 SET rating = 5 RETURN AFTER'


def test_relate_omits_set_clause_when_no_fields_given():
    session = FakeSession()
    repo = UserRepository(session)
    alice = User(id='user:alice', name='Alice')
    post = Post(id='post:1', title='Hello')

    asyncio.run(repo.relate(alice, Likes, post))

    stmt = session.executed_statements[0]
    assert stmt._set_clause is None
