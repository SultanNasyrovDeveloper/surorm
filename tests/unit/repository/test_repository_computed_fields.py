import asyncio

from surorm.data_model import Int, String
from surorm.data_model.option import Option
from surorm.orm.field import Field
from surorm.orm.models import Model
from surorm.repository import Repository


class Contact(Model):
    __table__ = 'contact'
    first_name: String
    last_name: String
    age: Int
    full_name: Option[String] = Field(
        computed=lambda cls: cls.first_name + ' ' + cls.last_name, computed_in='orm'
    )
    slug: Option[String] = Field(computed=lambda cls: cls.first_name, computed_in='surreal')


class ContactRepository(Repository[Contact]):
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


def test_save_create_excludes_computed_fields_from_content():
    session = FakeSession()
    repo = ContactRepository(session)
    # id=None passed explicitly: a pre-existing, unrelated bug (present on
    # master before this feature) means the OMITTED default for `id` resolves
    # to a Column object instead of None, which would wrongly route save()
    # into the UPDATE branch instead of CREATE.
    contact = Contact(first_name='John', last_name='Doe', age=30, id=None)

    asyncio.run(repo.save(contact))

    stmt = session.executed_statements[0]
    data = stmt._content_clause.data
    assert 'full_name' not in data
    assert 'slug' not in data
    assert 'id' not in data
    assert data == {'first_name': 'John', 'last_name': 'Doe', 'age': 30}


def test_save_update_never_includes_computed_fields():
    session = FakeSession()
    repo = ContactRepository(session)
    contact = Contact(id='contact:1', first_name='John', last_name='Doe', age=30)
    contact.reset_snapshot()
    contact.age = 31

    asyncio.run(repo.save(contact))

    stmt = session.executed_statements[0]
    fields = stmt._set_clause.fields
    assert fields == {'age': 31}
    assert 'full_name' not in fields
    assert 'slug' not in fields
