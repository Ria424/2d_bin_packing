from collections.abc import Iterable
from dataclasses import dataclass, field
from operator import attrgetter

from src.base import Bin, Placement, Rectangle


@dataclass(slots=True)
class Shelf:
    y: float
    height: float
    used_width: float = 0
    placements: list[Placement] = field(default_factory=list)


class ShelfBFDHBin(Bin):
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.shelves: list[Shelf] = []

    def insert(self, rect: Rectangle) -> bool:
        best_shelf = max(
            (
                shelf
                for shelf in self.shelves
                if rect.height <= shelf.height
                and rect.width <= self.width - shelf.used_width
            ),
            key=attrgetter("used_width"),
            default=None,
        )

        if best_shelf is not None:
            best_shelf.placements.append(
                Placement(rect.id, best_shelf.used_width, best_shelf.y, rect.width, rect.height)
            )
            best_shelf.used_width += rect.width
            return True

        next_y = sum(shelf.height for shelf in self.shelves)

        if rect.width <= self.width and rect.height <= self.height - next_y:
            shelf = Shelf(next_y, rect.height)
            shelf.placements.append(
                Placement(rect.id, 0, next_y, rect.width, rect.height)
            )
            shelf.used_width = rect.width

            self.shelves.append(shelf)
            return True

        return False

    def get_placements(self) -> Iterable[Placement]:
        return (*shelf.placements for shelf in self.shelves)


class ShelfBFDHPacker:
    def __init__(self, width: int, height: int) -> None:
        self.width: int = width
        self.height: int = height
        self.bins: list[ShelfBFDHBin] = []

    def pack(self, rectangles: Iterable[Rectangle]) -> list[ShelfBFDHBin]:
        rectangles = sorted(rectangles, key=attrgetter("height"), reverse=True)

        for rect in rectangles:
            for bin in self.bins:
                if bin.insert(rect):
                    break
            else:
                bin = ShelfBFDHBin(self.width, self.height)

                if not bin.insert(rect):
                    raise ValueError("Rectangle is too large")

                self.bins.append(bin)

        return self.bins
