from dataclasses import dataclass, field, fields
from typing import Optional


@dataclass
class Lead:
    name: str
    category: str = ""
    address: str = ""
    city: str = ""
    phone: str = ""
    website: str = ""
    email: str = ""
    lat: Optional[float] = None
    lon: Optional[float] = None
    source: str = ""

    def dedupe_key(self) -> str:
        if self.website:
            return self.website.lower().rstrip("/")
        return f"{self.name.strip().lower()}|{self.address.strip().lower()}"

    @staticmethod
    def fieldnames() -> list[str]:
        return [f.name for f in fields(Lead)]

    def as_row(self) -> dict:
        return {name: getattr(self, name) for name in self.fieldnames()}
