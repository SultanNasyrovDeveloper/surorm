from ..base import DataType


class Null(DataType):
    name = 'null'

    def sql(self) -> str:
        return 'null'

    @classmethod
    def to_surreal(cls, value) -> str:
        return 'null'

    @classmethod
    def to_python(cls, raw):
        return None
