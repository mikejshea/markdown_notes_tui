from dataclasses import dataclass
from pathlib import Path


@dataclass
class DocumentState:
    path: Path
    saved_text: str
    edited_text: str
