from ..data_model import Datetime, String
from ..orm.models import Model


class Migration(Model):
    __table__ = 'migrations'

    app: String
    migration: String
    applied_at: Datetime
