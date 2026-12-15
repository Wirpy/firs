registered_economies = []

# specify economies in the order that they should appear in parameter list in-game (and also in docs)
# economies have a numeric ID which maps parameter values and avoids breaking savegames when this list changes
# !! ^ that doesn't appear to work, action 14 param doesn't seem to be able to abstract name value from name orde??



from economies import basic_temperate
basic_temperate.economy.register()

from economies import steeltown
steeltown.economy.register()

from economies import basic_tropic
basic_tropic.economy.register()


# Industry files still define variations for economies under development.
# Load those definitions without registering them for the GRF or manual.
from economies import basic_arctic, better_living_through_chemistry, in_a_hot_country

defined_economies = registered_economies + [
    basic_arctic.economy,
    better_living_through_chemistry.economy,
    in_a_hot_country.economy,
]
