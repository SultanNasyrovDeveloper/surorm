from typing import Annotated

from surorm.data_model import Number, String
from surorm.orm.field import Field
from surorm.orm.models import Model


class User(Model):
    __table__ = 'user'
    name: Annotated[str, Field(String)]
    age: Annotated[int, Field(Number)]
