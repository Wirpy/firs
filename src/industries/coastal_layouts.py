"""Shared layouts for the fish farm, seaweed farm and salt evaporator."""

# Each row has a fixed x and increasing y. Keep the two station tiles (D) at the
# same x and consecutive y coordinates so OpenTTD creates the dock.
# Digits select tank sprites and dots require flat, unoccupied water.
_WATER_LAYOUTS = (
    (
        ".......",
        ".......",
        "..DD...",
        "..142..",
        "...3...",
        ".......",
        ".......",
    ),
    (
        ".......",
        ".......",
        "...DD..",
        "..124..",
        "....3..",
        "....3..",
        ".......",
        ".......",
    ),
    (
        ".......",
        ".......",
        "...3...",
        ".......",
        "..DD...",
        "..242..",
        ".......",
        ".......",
    ),
    (
        ".......",
        ".......",
        "..DD.3.",
        "..2431.",
        ".......",
        ".......",
    ),
)


def _layout(industry_id, water, shore):
    max_x, max_y = len(water) - 1, len(water[0]) - 1
    coast_x, coast_y = {
        "N": (0, 0),
        "E": (0, max_y),
        "S": (max_x, max_y),
        "W": (max_x, 0),
        "NE": (0, max_y // 2),
        "SE": (max_x // 2, max_y),
        "SW": (max_x, max_y // 2),
        "NW": (max_x // 2, 0),
    }[shore]

    tiles = []
    for x, row in enumerate(water):
        for y, cell in enumerate(row):
            if (x, y) == (coast_x, coast_y):
                tile = f"{industry_id}_tile_2"
                sprite = f"{industry_id}_spritelayout_coast_warehouse"
            elif cell == ".":
                # Leave the shoreline free of flat-water checks. At a corner
                # both adjoining edges can be coast, e.g. inside a bay.
                if x == coast_x and x in (0, max_x):
                    continue
                if y == coast_y and y in (0, max_y):
                    continue
                tile, sprite = "255", "spritelayout_null"
            elif cell == "D":
                tile, sprite = "24", "spritelayout_null"
            else:
                tile = f"{industry_id}_tile_1"
                sprite = f"{industry_id}_spritelayout_{cell}"
            tiles.append((x, y, tile, sprite))
    return tiles


def add_coastal_layouts(industry):
    # Keep the original north-corner layouts at indices 1–4 for saved games.
    for shore in ("N", "E", "S", "W", "NE", "SE", "SW", "NW"):
        for water in _WATER_LAYOUTS:
            industry.add_industry_layout(
                id=f"{industry.id}_industry_layout_{len(industry.industry_layouts) + 1}",
                layout=_layout(industry.id, water, shore),
            )
