from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Business:
    id: Optional[int] = None
    name: str = ""
    category: str = ""
    category_group: str = ""
    address: str = ""
    area: str = ""
    phone: str = ""
    whatsapp: str = ""
    has_website: bool = False
    website_url: str = ""
    google_maps_url: str = ""
    google_place_id: str = ""
    google_rating: Optional[float] = None
    status: str = "new"  # new, contacted, interested, converted, not_interested
    priority: str = "warm"  # hot, warm, cold
    lead_score: int = 0
    source: str = "manual"
    business_hours: str = ""
    image_path: str = ""
    menu_image_path: str = ""
    last_contacted: str = ""
    next_followup: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        d = dict(row)
        # Only pass fields that exist on the dataclass
        valid = {f.name for f in cls.__dataclass_fields__.values()}
        return cls(**{k: v for k, v in d.items() if k in valid})


@dataclass
class Note:
    id: Optional[int] = None
    business_id: int = 0
    content: str = ""
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(**{k: row[k] for k in row.keys()})
