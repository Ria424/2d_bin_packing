from collections.abc import Iterable, Mapping

from PIL import Image, ImageDraw, ImageFont

from src.base import Bin, get_bounding_box

DEF_FONT = ImageFont.truetype(
    "assets/font/pixeldroidConsoleRegular.ttf",
    size=32,
    layout_engine=ImageFont.Layout.BASIC,
)


def gen_image(
    bins: Iterable[Bin], colors: Mapping[int, tuple[int, int, int]]
) -> list[Image.Image]:
    bin_images = []

    i = 0

    for bin in bins:
        bin_image = Image.new(
            "RGBA", (round(bin.width), round(bin.height)), (255, 255, 255)
        )

        draw = ImageDraw.Draw(bin_image)
        draw.fontmode = "1"  # Disable anti-aliasing

        placements = tuple(bin.get_placements())
        for placement in placements:
            i += 1

            draw.rectangle(
                (
                    placement.x,
                    placement.y,
                    placement.x + placement.width - 1,
                    placement.y + placement.height - 1,
                ),
                colors[placement.id],
                width=0,
            )
            draw.text(
                (placement.x, placement.y + 1),
                str(i),
                anchor="lt",
                font=DEF_FONT,
            )
            # draw.text(
            #     (
            #         placement.x,
            #         draw.textbbox(
            #             (placement.x, placement.y + 1), "0", font=DEF_FONT, anchor="lt"
            #         )[3]
            #         + 1,
            #     ),
            #     str(i),
            #     anchor="lt",
            #     font=DEF_FONT,
            #     fill=(255, 0, 0),
            # )

        bbox_placement = get_bounding_box(placements)
        draw.rectangle(
            (
                bbox_placement.x,
                bbox_placement.y,
                bbox_placement.x + bbox_placement.width - 1,
                bbox_placement.y + bbox_placement.height - 1,
            ),
            outline=(255, 0, 0),
            width=1,
        )

        bin_images.append(bin_image)

    return bin_images
