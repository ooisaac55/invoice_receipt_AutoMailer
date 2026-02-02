import json
from datetime import datetime
from pathlib import Path
from typing import TypedDict


class State(TypedDict):
    year: int
    invoice_next: int
    receipt_next: int


class StateRepo:
    def __init__(self, path: Path):
        self.path = path

    def load(self) -> State:
        if not self.path.exists():
            year = datetime.now().year
            return {"year": year, "invoice_next": 1, "receipt_next": 1}
        return json.loads(self.path.read_text(encoding="utf-8"))

    def save(self, state: State) -> None:
        self.path.write_text(json.dumps(state, indent=2), encoding="utf-8")
