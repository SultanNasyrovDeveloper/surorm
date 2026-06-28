from .string import String


class File(String):
    name = 'file'

    @classmethod
    def validate(cls, value: str) -> str:
        v = str(value)
        if ':/' not in v:
            raise ValueError(f'Invalid file reference: {value!r}')
        return v

    @classmethod
    def to_surreal(cls, value) -> str:
        escaped = str(value).replace('"', '\\"')
        return f'f"{escaped}"'

    @classmethod
    def to_python(cls, raw) -> 'File':
        s = str(raw)
        if s.startswith('f"') and s.endswith('"'):
            s = s[2:-1]
        return cls(s)
