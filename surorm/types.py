from enum import nonmember
from typing import Literal

from .base import Renderable
from .data_model import record

type TransactionReturnType = Literal['']
type RecordDataSetMode = Literal['set', 'values', 'content']
type Expression = int | float | str | Renderable
type TableType = Literal['any', 'normal', 'relation']
type SearchAnalyzer = Literal['']


