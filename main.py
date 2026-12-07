import random
from collections.abc import Iterable

from src.algorithm.shelf_bfdh import ShelfBFDHPacker
from src.algorithm.shelf_ffdh import ShelfFFDHPacker
from src.base import Bin, Rectangle, get_bounding_box
from src.gen_image import gen_image

BIN_WIDTH = 800
BIN_HEIGHT = 800


def generate_rectangles(count, seed) -> tuple[Rectangle, ...]:
    rng = random.Random(seed)

    return tuple(
        Rectangle(
            i,
            rng.randint(15, 80),
            rng.randint(15, 80),
            # rng.randint(5, 15),
            # rng.randint(5, 15)
        )
        for i in range(count)
    )


def calculate_efficiency(rectangles: Iterable[Rectangle], bins: Iterable[Bin]) -> float:
    total_area = sum(r.width * r.height for r in rectangles)

    # used_area = len(bins) * BIN_WIDTH * BIN_HEIGHT

    used_area = []
    for bin in bins:
        bbox = get_bounding_box(tuple(bin.get_placements()))
        used_area.append(bbox.width * bbox.height)

    return total_area / sum(used_area)

def run(seed: int | None = None) -> tuple[float, float]:
    RECTANGLES = generate_rectangles(100, seed=seed)
    # print("\n".join(f"{i}: {rect}" for i, rect in enumerate(RECTANGLES)))

    shelf_ffdh_bins = ShelfFFDHPacker(BIN_WIDTH, BIN_HEIGHT).pack(RECTANGLES)
    shelf_ffdh_efficiency = calculate_efficiency(RECTANGLES, shelf_ffdh_bins)

    # print(
    #     "".join(
    #         "\n".join(
    #             f"bin {i}: rect {j}: {rect}" for j, rect in enumerate(bin.get_placements())
    #         )
    #         for i, bin in enumerate(shelf_ffdh_bins)
    #     )
    # )

    # print("Shelf FFDH")
    # print("Bin count:", len(shelf_ffdh_bins))
    # print("Efficiency:", shelf_ffdh_efficiency)

    shelf_bfdh_bins = ShelfBFDHPacker(BIN_WIDTH, BIN_HEIGHT).pack(RECTANGLES)
    shelf_bfdh_efficiency = calculate_efficiency(RECTANGLES, shelf_bfdh_bins)

    # print(
    #     "".join(
    #         "\n".join(
    #             f"bin {i}: rect {j}: {rect}" for j, rect in enumerate(bin.get_placements())
    #         )
    #         for i, bin in enumerate(shelf_bfdh_bins)
    #     )
    # )

    # print("Shelf BFDH")
    # print("Bin count:", len(shelf_bfdh_bins))
    # print("Efficiency:", shelf_bfdh_efficiency)

    # COLORS: dict[int, tuple[int, int, int]] = {}
    # color_rand = random.Random(42)

    # for rect in RECTANGLES:
    #     COLORS[rect.id] = (color_rand.randint(0, 255), color_rand.randint(0, 255), color_rand.randint(0, 255))

    # for i, pil_image in enumerate(gen_image(shelf_ffdh_bins, COLORS)):
    #     pil_image.save(f"output/shelf_ffdh/placement_{i}.png", "PNG")

    # for i, pil_image in enumerate(gen_image(shelf_bfdh_bins, COLORS)):
    #     pil_image.save(f"output/shelf_bfdh/placement_{i}.png", "PNG")

    return (shelf_ffdh_efficiency, shelf_bfdh_efficiency)

def main() -> None:
    results: list[tuple[float, float]] = []
    for i in range(100000):
        results.append(run(seed=None))

    print(f"SHELF FFDH E: {sum(result[0] for result in results) / len(results)}")
    print(f"SHELF BFDH E: {sum(result[1] for result in results) / len(results)}")

main()