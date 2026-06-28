from surorm.data_model import Int, String
from surorm.orm.models import Model


class User(Model):
    __table__ = 'user'
    name: String
    age: Int
