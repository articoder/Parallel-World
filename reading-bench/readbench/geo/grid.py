"""Grid coordinates and the shared benchmark/gridcheck image renderer."""

from __future__ import annotations

from typing import TYPE_CHECKING

from PIL import Image, ImageDraw, ImageFont
from shapely import box

from ..config import Protocol
if TYPE_CHECKING:
    from .render import Bounds

CELLS = tuple(f"{column}{row}" for row in range(1, 5) for column in "ABCD")


def cell_polygons(bounds: Bounds, n: int = 4) -> dict:
    dx, dy = bounds.width / n, bounds.height / n
    return {
        f"{chr(65 + col)}{row + 1}": box(
            bounds.xmin + col * dx, bounds.ymax - (row + 1) * dy,
            bounds.xmin + (col + 1) * dx, bounds.ymax - row * dy,
        )
        for row in range(n) for col in range(n)
    }


def cell_pixel_boxes(px: int = 1000, n: int = 4) -> dict[str, tuple[int, int, int, int]]:
    return {
        f"{chr(65 + col)}{row + 1}": (
            round(col * px / n), round(row * px / n), round((col + 1) * px / n), round((row + 1) * px / n)
        )
        for row in range(n) for col in range(n)
    }


def draw_item(tile: Image.Image, protocol: Protocol) -> Image.Image:
    config = protocol.render
    px, margin, n = config.image_px, config.margin_px, config.grid_n
    if tile.size != (px, px):
        raise ValueError(f"Expected a {px} x {px} clean tile")
    result = Image.new("RGB", (px + 2 * margin, px + 2 * margin), "white")
    overlay = Image.new("RGBA", (px, px))
    lines = ImageDraw.Draw(overlay)
    for i in range(1, n):
        point = round(i * px / n)
        lines.line((point, 0, point, px - 1), fill=tuple(config.grid_line_rgba), width=config.grid_line_px)
        lines.line((0, point, px - 1, point), fill=tuple(config.grid_line_rgba), width=config.grid_line_px)
    result.paste(Image.alpha_composite(tile.convert("RGBA"), overlay).convert("RGB"), (margin, margin))
    draw = ImageDraw.Draw(result)
    font = ImageFont.load_default(size=config.label_font_px)
    for i in range(n):
        centre = margin + (i + 0.5) * px / n
        draw.text((centre, margin / 2), chr(65 + i), font=font, fill="black", anchor="mm")
        draw.text((margin / 2, centre), str(i + 1), font=font, fill="black", anchor="mm")
    if config.label_mode == "cell":
        small = ImageFont.load_default(size=max(12, round(config.label_font_px * 0.7)))
        for name, (x0, y0, _, _) in cell_pixel_boxes(px, n).items():
            x, y = margin + x0 + 6, margin + y0 + 6
            bbox = draw.textbbox((x, y), name, font=small, anchor="lt")
            draw.rectangle((bbox[0] - 2, bbox[1] - 2, bbox[2] + 2, bbox[3] + 2), fill="white")
            draw.text((x, y), name, font=small, fill="black", anchor="lt")
    return result
