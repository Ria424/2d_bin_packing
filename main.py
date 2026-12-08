import copy
import csv
import math
import os
import random
from collections import defaultdict
from collections.abc import Iterable
from typing import Any

from src.algorithm.shelf_bfdh import ShelfBFDHPacker
from src.algorithm.shelf_ffdh import ShelfFFDHPacker
from src.base import Bin, Rectangle, get_bounding_box
from src.gen_image import gen_image

BIN_WIDTH = 512
BIN_HEIGHT = 512

RECTANGLE_COUNT = 50
REPEAT_COUNT = 30

COMPLEXITIES = tuple(round(i * 0.1, 1) for i in range(11))

TOTAL_AREA = BIN_WIDTH * BIN_HEIGHT

OUTPUT_DIR = "output"


def generate_rectangles(
    count: int, complexity: float, total_area: float, seed: int | None = None
) -> list[Rectangle]:
    """
    Generate rectangles with a given shape complexity.

    complexity = 0.0:
        All rectangles are squares.

    complexity = 1.0:
        Aspect ratios range from 1/3 to 3.
    """
    if not 0.0 <= complexity <= 1.0:
        raise ValueError("complexity must be between 0.0 and 1.0")

    rng = random.Random(seed)

    # Generate rectangle areas.
    area_weights = [rng.uniform(0.5, 1.5) for _ in range(count)]

    scale = total_area / sum(area_weights)
    areas = [weight * scale for weight in area_weights]

    # Generate aspect ratios.
    aspect_ratios = []

    for _ in range(count):
        u = rng.uniform(0.0, 1.0)
        direction = rng.choice((-1, 1))

        ratio = 3 ** (complexity * u * direction)
        aspect_ratios.append(ratio)

    # Generate rectangles.
    rectangles = []

    for i, (area, ratio) in enumerate(zip(areas, aspect_ratios)):
        width = math.sqrt(area * ratio)
        height = math.sqrt(area / ratio)

        if width > BIN_WIDTH or height > BIN_HEIGHT:
            raise ValueError(
                f"Rectangle {i} exceeds bin dimensions: {width:.2f} x {height:.2f}"
            )

        rectangles.append(Rectangle(i, width, height))

    return rectangles


def calculate_metrics(
    rectangles: Iterable[Rectangle], bins: Iterable[Bin]
) -> dict[str, float]:
    rectangles = tuple(rectangles)
    bins = tuple(bins)

    total_area = sum(rectangle.width * rectangle.height for rectangle in rectangles)

    bbox_area = 0.0

    for bin in bins:
        placements = tuple(bin.get_placements())

        if not placements:
            continue

        bbox = get_bounding_box(placements)
        bbox_area += bbox.width * bbox.height

    efficiency = total_area / bbox_area * 100 if bbox_area > 0 else 0.0

    bin_area = len(bins) * BIN_WIDTH * BIN_HEIGHT

    bin_efficiency = total_area / bin_area * 100 if bin_area > 0 else 0.0

    return {
        "total_area": total_area,
        "bbox_area": bbox_area,
        "efficiency": efficiency,
        "bin_efficiency": bin_efficiency,
        "bin_count": len(bins),
    }


def run(
    complexity: float, seed: int | None = None
) -> tuple[list[Rectangle], dict[str, list[Bin]]]:
    """
    Run FFDH and BFDH using the same rectangles.
    """
    rectangles = generate_rectangles(RECTANGLE_COUNT, complexity, TOTAL_AREA, seed)

    # Use separate copies in case the packers modify the input.
    shelf_ffdh_bins = ShelfFFDHPacker(BIN_WIDTH, BIN_HEIGHT).pack(
        copy.deepcopy(rectangles)
    )

    shelf_bfdh_bins = ShelfBFDHPacker(BIN_WIDTH, BIN_HEIGHT).pack(
        copy.deepcopy(rectangles)
    )

    return rectangles, {"shelf_ffdh": shelf_ffdh_bins, "shelf_bfdh": shelf_bfdh_bins}


def create_colors(
    count: int,
    seed: int = 42,
) -> dict[int, tuple[int, int, int]]:
    rng = random.Random(seed)

    return {
        i: (
            rng.randint(0, 255),
            rng.randint(0, 255),
            rng.randint(0, 255),
        )
        for i in range(count)
    }


def gen_images(
    bins: Iterable[Bin],
    output_path: str,
    colors: dict[int, tuple[int, int, int]],
) -> None:
    os.makedirs(
        os.path.dirname(output_path),
        exist_ok=True,
    )

    for i, pil_image in enumerate(gen_image(bins, colors)):
        destination = output_path % i
        pil_image.save(destination, "PNG")


def save_results(results: list[dict], summary: list[dict]) -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    with open(
        os.path.join(OUTPUT_DIR, "results.csv"), "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())

        writer.writeheader()
        writer.writerows(results)

    with open(
        os.path.join(OUTPUT_DIR, "summary.csv"), "w", newline="", encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=summary[0].keys())

        writer.writeheader()
        writer.writerows(summary)


def main() -> None:
    results = []
    grouped_results: defaultdict[tuple[float, str], list[dict[str, Any]]] = defaultdict(
        list
    )
    colors = create_colors(RECTANGLE_COUNT)

    for trial in range(REPEAT_COUNT):
        for complexity in COMPLEXITIES:
            rectangles, packed_bins = run(complexity, seed=trial)

            for algorithm, bins in packed_bins.items():
                metrics = calculate_metrics(rectangles, bins)

                result = {
                    "complexity": complexity,
                    "trial": trial,
                    "algorithm": algorithm,
                    **metrics,
                }

                results.append(result)

                grouped_results[(complexity, algorithm)].append(result)

                output_path = os.path.join(
                    OUTPUT_DIR,
                    algorithm,
                    f"{complexity:.1f}",
                    str(trial),
                    "placement_%s.png",
                )

                gen_images(bins, output_path, colors)

            print(f"[{trial + 1}/{REPEAT_COUNT}] complexity={complexity:.1f} completed")

    summary: list[dict[str, Any]] = []

    for (complexity, algorithm), data in sorted(grouped_results.items()):
        efficiencies = tuple(result["efficiency"] for result in data)
        bin_counts = tuple(result["bin_count"] for result in data)

        summary.append(
            {
                "complexity": complexity,
                "algorithm": algorithm,
                "mean_efficiency": sum(efficiencies) / len(efficiencies),
                "mean_bin_count": sum(bin_counts) / len(bin_counts),
            }
        )

    save_results(results, summary)

    print("\nExperiment completed.")
    print(f"Results saved to '{OUTPUT_DIR}'.")


if __name__ == "__main__":
    main()
