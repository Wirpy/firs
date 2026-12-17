from industries.coastal_layouts import add_coastal_layouts
from industry import IndustryPrimaryOrganic, TileLocationChecks

industry = IndustryPrimaryOrganic(
    id="seaweed_farm",
    accept_cargo_types=[],
    prod_cargo_types_with_multipliers=[("BIOM", 8), ("ENUM", 6)],
    prob_in_game="14",
    prob_map_gen="14",
    substitute="5",
    map_colour="160",
    life_type="IND_LIFE_TYPE_EXTRACTIVE",
    special_flags=[
        "IND_FLAG_BUILT_ON_WATER",
        "IND_FLAG_NO_PRODUCTION_INCREASE",
        "IND_FLAG_AI_CREATES_AIR_AND_SHIP_ROUTES",
    ],
    location_checks=dict(
        cluster=[60, 5], location_check_industry_disallow_too_far_from_coast=True
    ),
    prospect_chance="0.75",
    name="string(STR_IND_SEAWEED_FARM)",
    nearby_station_name="string(STR_STATION_SHOALS)",
    fund_cost_multiplier="88",
)


industry.economy_variations["BASIC_TROPIC"].enabled = True

industry.economy_variations["STEELTOWN"].enabled = True
industry.economy_variations["STEELTOWN"].prod_cargo_types_with_multipliers = [
    ("FRUT", 16)
]

industry.economy_variations["BASIC_TEMPERATE"].enabled = True
industry.economy_variations["BASIC_TEMPERATE"].prod_cargo_types_with_multipliers = [
    ("BIOM", 18),
]



# industry.economy_variations['IN_A_HOT_COUNTRY'].enabled = True

industry.add_tile(
    id="seaweed_farm_tile_1",
    location_checks=TileLocationChecks(
        disallow_industry_adjacent=True, disallow_slopes=True
    ),
)
industry.add_tile(
    id="seaweed_farm_tile_2",
    foundations="return CB_RESULT_NO_FOUNDATIONS",
    location_checks=TileLocationChecks(always_allow_founder=False, require_coast=True),
)

sprite_ground = industry.add_sprite(
    sprite_number="GROUNDSPRITE_WATER",
)
spriteset_ground_empty = industry.add_spriteset(type="empty")
spriteset_concrete = industry.add_spriteset(
    sprites=[(10, 10, 64, 39, -31, -8)],
    always_draw=1,
)
spriteset_warehouse = industry.add_spriteset(
    sprites=[(80, 10, 64, 39, -31, -16)],
)
spriteset_jetty_se_nw = industry.add_spriteset(
    sprites=[(10, 60, 64, 39, -31, -7)],
    always_draw=1,
)
spriteset_jetty_ne_sw = industry.add_spriteset(
    sprites=[(80, 60, 64, 39, -31, -7)], always_draw=1
)
spriteset_jetty_slope_nw_se = industry.add_spriteset(
    sprites=[(150, 60, 64, 39, -31, -7)],
)
spriteset_jetty_slope_ne_sw = industry.add_spriteset(
    sprites=[(220, 60, 64, 39, -31, -7)],
)
spriteset_jetty_slope_se_nw = industry.add_spriteset(
    sprites=[(290, 60, 64, 39, -31, -7)],
)
spriteset_jetty_slope_sw_ne = industry.add_spriteset(
    sprites=[(360, 60, 64, 39, -31, -7)],
)
spriteset_tank_1 = industry.add_spriteset(
    sprites=[(10, 110, 64, 31, -31, 0)],
)
spriteset_tank_2 = industry.add_spriteset(
    sprites=[(80, 110, 64, 31, -31, 0)],
)
spriteset_tank_3 = industry.add_spriteset(
    sprites=[(150, 110, 64, 31, -31, 0)],
)
spriteset_tank_4 = industry.add_spriteset(
    sprites=[(220, 110, 64, 31, -31, 0)],
)
spriteset_station_bouy = industry.add_spriteset(
    sprites=[(290, 110, 64, 31, -31, -32)],
)

industry.add_spritelayout(
    id="seaweed_farm_spritelayout_1",
    ground_sprite=sprite_ground,
    ground_overlay=spriteset_ground_empty,
    building_sprites=[spriteset_tank_1],
)
industry.add_spritelayout(
    id="seaweed_farm_spritelayout_2",
    ground_sprite=sprite_ground,
    ground_overlay=spriteset_ground_empty,
    building_sprites=[spriteset_tank_2],
)
industry.add_spritelayout(
    id="seaweed_farm_spritelayout_3",
    ground_sprite=sprite_ground,
    ground_overlay=spriteset_ground_empty,
    building_sprites=[spriteset_tank_3],
)
industry.add_spritelayout(
    id="seaweed_farm_spritelayout_4",
    ground_sprite=sprite_ground,
    ground_overlay=spriteset_station_bouy,
    building_sprites=[spriteset_tank_4],
)
industry.add_magic_spritelayout(
    type="harbour_coast_foundations",
    base_id="seaweed_farm_spritelayout_coast_warehouse",
    config={
        "ground_sprite": spriteset_ground_empty,  # should alqways be empty for this magic spritelayout
        "building_sprites": [spriteset_concrete, spriteset_warehouse],
        "foundation_sprites": {
            "ne_sw": spriteset_jetty_ne_sw,
            "se_nw": spriteset_jetty_se_nw,
            "slope_nw_se": spriteset_jetty_slope_nw_se,
            "slope_ne_sw": spriteset_jetty_slope_ne_sw,
            "slope_se_nw": spriteset_jetty_slope_se_nw,
            "slope_sw_ne": spriteset_jetty_slope_sw_ne,
        },
    },
)

add_coastal_layouts(industry)
