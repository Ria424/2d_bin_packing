from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import Protocol


@dataclass(slots=True)
class Rectangle:
    id: int
    width: float
    height: float

@dataclass
class Placement:
    id: int
    x: float
    y: float
    width: float
    height: float

class Bin(Protocol):
    width: float
    height: float

    def get_placements(self) -> Iterable[Placement]: ...

def get_bounding_box(placements: Sequence[Placement]) -> Placement:
    min_x = min(p.x for p in placements)
    min_y = min(p.y for p in placements)

    max_x = max(p.x + p.width for p in placements)
    max_y = max(p.y + p.height for p in placements)

    bbox_width = max_x - min_x
    bbox_height = max_y - min_y

    return Placement(-1, min_x, min_y, bbox_width, bbox_height)

def calculate_bbox_efficiency(bins: Iterable[Bin]):
    total_rect_area = 0
    total_bbox_area = 0

    for bin in bins:
        placements = tuple(bin.get_placements())

        if not placements:
            continue

        min_x = min(p.x for p in placements)
        min_y = min(p.y for p in placements)

        max_x = max(p.x + p.width for p in placements)
        max_y = max(p.y + p.height for p in placements)

        bbox_width = max_x - min_x
        bbox_height = max_y - min_y

        total_rect_area += sum(
            p.width * p.height for p in placements
        )

        total_bbox_area += bbox_width * bbox_height

    return total_rect_area / total_bbox_area * 100