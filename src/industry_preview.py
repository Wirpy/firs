"""Render completed AXIS industries for the manual on flat, snow-free ground."""

import json
import re
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

from PIL import Image
from nml import palette
from nml.actions.real_sprite import translate_w2d
from nml.global_constants import constant_numbers

# Match tmpl_ground_tile in templates/ground_tiles.pynml.
GROUND = Path("src/graphics/other/ground_tiles.png")
GROUND_X = {
    "mud": 0, "concrete": 80, "cobble": 150, "slab": 290,
    "dirty_concrete": 360, "hard_standing_dirt": 430,
}
BASE = Path("src/graphics/opengfx2")
# direction, neighbour, sprite, offset within the tile (see spritelayouts.pynml)
BACK = (("ne", -1, 0, 1302, 0, 0), ("nw", 0, -1, 1301, 0, 0))
FRONT = (("se", 0, 1, 1301, 0, 16), ("sw", 1, 0, 1302, 16, 0))


def base_number(expression):
    """Resolve the base-set references used by AXIS at frame and slope zero."""
    value = str(expression)
    if value.isdecimal():
        return int(value)
    if value.startswith("GROUNDSPRITE_"):
        return constant_numbers[value]
    if "TILETYPE_SNOW" in value:
        condition, choices = value.split("?")
        yes, no = choices.split(":")
        return int(yes if "!=" in condition else no)
    number, _, offset = value.partition(" + ")
    # The large smoke plume has a per-chimney phase even at frame zero.
    if match := re.fullmatch(r"\(\(animation_frame \+ (\d+)\)%8\)", offset):
        return int(number) + int(match[1]) % 8
    if offset in (
        "slope_to_sprite_offset(nearby_tile_slope(0,0))",
        "(animation_frame / 4)",
        "(((animation_frame % 11) < 6) ? (animation_frame % 11) : 10 - (animation_frame % 11))",
    ):
        return int(number)
    raise ValueError(f"Unknown preview sprite expression: {value}")


def sprite_source(industry, sprite, ground=False):
    """Return a base sprite number or (sheet, NML crop and drawing offsets)."""
    if hasattr(sprite, "sprite_number"):
        return base_number(sprite.sprite_number)
    if sprite.type == "empty":
        return None
    if sprite.type:
        return GROUND, (GROUND_X[sprite.type], 10, 64, 31, -31, 0)
    date = 0 if ground else len(industry.graphics_change_dates)
    sheet = Path(industry.get_graphics_file_path(date).strip('"'))
    return sheet, sprite.sprites[0]


def layers(industry):
    """Yield projected anchors and sprite sources in back-to-front order."""
    layouts = {s.id: s for s in industry.spritelayouts}
    for switch in industry.extra_graphics_switches:
        flat = switch.slope_spritelayout_mapping.get(0, switch.default_result)
        layouts[switch.id] = layouts[flat]

    # Tile 255 reserves empty space around offshore industries. Tile 24 is water.
    tiles = {
        (x, y): None if str(tile) == "24" else layouts[name]
        for x, y, tile, name in industry.industry_layouts[0].layout
        if str(tile) != "255"
    }
    ground, objects = [], []
    for x, y in sorted(tiles, key=sum):
        tile = tiles[x, y]
        # Each 16x16 map tile projects to a 64x32 diamond.
        left, top = 32 * (y - x), 16 * (x + y)
        if tile is None:
            ground.append((left, top, constant_numbers["GROUNDSPRITE_WATER"]))
            continue
        surface = (constant_numbers["GROUNDSPRITE_NORMAL"] if tile.terrain_aware_ground
                   else sprite_source(industry, tile.ground_sprite, ground=True))
        ground.append((left, top, surface))
        ground.append((left, top, sprite_source(industry, tile.ground_overlay, ground=True)))

        def place(source, dx, dy, dz=0):
            objects.append((left + 2 * (dy - dx), top + dx + dy - dz, source))

        def fences(edges):
            for direction, nx, ny, number, dx, dy in edges:
                if direction in tile.fences and (x + nx, y + ny) not in tiles:
                    place(number, dx, dy)

        fences(BACK)
        for sprite in tile.building_sprites:
            place(sprite_source(industry, sprite), sprite.xoffset, sprite.yoffset, sprite.zoffset)
        for tree in tile.magic_trees:
            place(tree.default, tree.xoffset, tree.yoffset)
        for smoke in tile.smoke_sprites:
            # Small puffs rise with animation_frame, which is zero here.
            z = int(str(smoke.zoffset).removesuffix("+ animation_frame"))
            place(base_number(smoke.sprite_number), smoke.xoffset, smoke.yoffset, z)
        fences(FRONT)

    yield from ground
    yield from objects


@lru_cache(maxsize=8)
def sheet_pixels(path):
    # Work in palette indices so index zero is transparent even in opaque PNGs.
    with Image.open(path) as image:
        pixels = image.tobytes()
        if palette.validate_palette(image, str(path)) == "LEGACY":
            pixels = pixels.translate(translate_w2d)
        return Image.frombytes("L", image.size, pixels)


def render(industry, base):
    parts = []
    for x, y, source in layers(industry):
        if source is None:
            continue
        if isinstance(source, int):
            if str(source) not in base:
                raise ValueError(f"{industry.id}: missing OpenGFX2 sprite {source}")
            path, rect = BASE.with_suffix(".png"), base[str(source)]
        else:
            path, rect = source
        sx, sy, w, h, ox, oy = rect
        sheet = sheet_pixels(path)
        if sx < 0 or sy < 0 or sx + w > sheet.width or sy + h > sheet.height:
            raise ValueError(f"{industry.id}: sprite {rect} outside {path}")
        parts.append((x + ox, y + oy, sheet.crop((sx, sy, sx + w, sy + h))))

    left = min(x for x, y, image in parts)
    top = min(y for x, y, image in parts)
    right = max(x + image.width for x, y, image in parts)
    bottom = max(y + image.height for x, y, image in parts)
    canvas = Image.new("L", (right - left, bottom - top))
    for x, y, image in parts:
        canvas.paste(image, (x - left, y - top), image.point([0] + [255] * 255))
    bounds = canvas.getbbox()
    if not bounds:
        raise ValueError(f"{industry.id}: empty industry preview")
    result = canvas.crop(bounds)
    result.putpalette(palette.palette_data[0])
    return result


def render_previews(industries, directory):
    sheet_pixels.cache_clear()
    directory.mkdir(parents=True, exist_ok=True)
    base = json.loads(BASE.with_suffix(".json").read_text())
    previews = {}
    for industry in industries:
        image = render(industry, base)
        output = directory / (industry.id + ".png")
        image.save(output, transparency=0)
        version = sha256(output.read_bytes()).hexdigest()[:12]
        previews[industry.id] = {
            "src": f"static/img/industries/{output.name}?v={version}",
            "width": image.width,
            "height": image.height,
        }
    return previews
