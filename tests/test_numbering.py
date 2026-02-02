from storage.state_repo import StateRepo
from services.numbering_service import NumberingService
from pathlib import Path
import tempfile


def test_invoice_number_increments():
    with tempfile.TemporaryDirectory() as tmp:
        repo = StateRepo(Path(tmp) / "state.json")
        service = NumberingService(repo)

        first = service.next_invoice_id()
        second = service.next_invoice_id()

        assert first != second
        assert first.endswith("0001")
        assert second.endswith("0002")
