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


class ShelfFFDHBin(Bin):
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.shelves: list[Shelf] = []

    def insert(self, rect: Rectangle) -> bool:
        for shelf in self.shelves:
            if (
                rect.height <= shelf.height
                and rect.width <= self.width - shelf.used_width
            ):
                shelf.placements.append(
                    Placement(
                        rect.id, shelf.used_width, shelf.y, rect.width, rect.height
                    )
                )
                shelf.used_width += rect.width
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


class ShelfFFDHPacker:
    def __init__(self, width: int, height: int) -> None:
        self.width: int = width
        self.height: int = height
        self.bins: list[ShelfFFDHBin] = []

    def pack(self, rectangles: Iterable[Rectangle]) -> list[ShelfFFDHBin]:
        rectangles = sorted(rectangles, key=attrgetter("height"), reverse=True)

        for rect in rectangles:
            for bin in self.bins:
                if bin.insert(rect):
                    break
            else:
                bin = ShelfFFDHBin(self.width, self.height)

                if not bin.insert(rect):
                    raise ValueError("Rectangle is too large")

                self.bins.append(bin)

        return self.bins
