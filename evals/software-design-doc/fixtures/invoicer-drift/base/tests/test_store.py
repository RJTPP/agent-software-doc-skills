from invoicer.models import ValidationError, validate_items
from invoicer.store import Store


def test_fr_001_add_returns_open_invoice(tmp_path):
    invoice = Store(tmp_path / "i.json").add("Acme", [{"description": "Work", "amount": 200.0}], "2026-11-25")
    assert invoice.number == 1 and invoice.status == "open"


def test_fr_002_rejects_negative_amount():
    try:
        validate_items([{"description": "Refund", "amount": -5}])
    except ValidationError:
        return
    raise AssertionError("negative amount accepted")


def test_fr_003_mark_paid_records_date(tmp_path):
    store = Store(tmp_path / "i.json")
    store.add("Acme", [{"description": "Work", "amount": 1.0}], "2026-11-25")
    assert store.mark_paid(1, "2026-11-26")["paid_on"] == "2026-11-26"
