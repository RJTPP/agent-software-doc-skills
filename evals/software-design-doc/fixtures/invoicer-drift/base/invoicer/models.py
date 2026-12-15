from dataclasses import dataclass, field


class ValidationError(ValueError):
    pass


@dataclass
class Invoice:
    number: int
    client: str
    items: list[dict]
    status: str = "open"
    paid_on: str | None = None
    created_on: str = ""
    total: float = field(init=False)

    def __post_init__(self) -> None:
        self.total = round(sum(item["amount"] for item in self.items), 2)


def validate_items(items: list[dict]) -> None:
    if not items:
        raise ValidationError("an invoice needs at least one line item")
    for index, item in enumerate(items, start=1):
        if not item.get("description"):
            raise ValidationError(f"item {index} has no description")
        if item.get("amount", 0) < 0:
            raise ValidationError(f"item {index} has a negative amount")
