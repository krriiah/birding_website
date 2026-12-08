"""Maps species slugs to real photo files.

Never touched by scripts/import_ebird.py — this is yours to edit by hand and
it survives every eBird re-import.

How to add a photo:
  1. Drop the image file into images/species/ (e.g. images/species/black-kite.jpg)
  2. Add a line below: "black-kite": ["black-kite.jpg"],
  3. Run: python3 scripts/build.py

Got more than one photo of the same bird — a female, a juvenile, just another
good shot? List them all. The FIRST one in the list is the one that's
"featured" — it's what shows as the hero photo on that bird's page, and
anywhere else that bird appears (home page, species grid). Every other photo
in the list shows in a small gallery below the hero, on that bird's own page
only. Reorder the list any time to change which photo is featured.

    "black-kite": ["black-kite-flying.jpg", "black-kite-perched.jpg"],

A single photo also works written as a plain string, no brackets needed:

    "black-kite": "black-kite.jpg",

The key is the species slug — the same one in the page's URL
(/species/black-kite.html -> "black-kite").
"""

PHOTOS = {
    "northern-cardinal": ["northern-cardinal-4.jpg", "northern-cardinal.jpg", "northern-cardinal-2.jpg"],
    "ruby-throated-hummingbird": ["ruby-throated-hummingbird-flight.jpg",
                                 "ruby-throated-hummingbird-flower.jpg", "ruby-throated-hummingbird-perched.jpg"],
    "american-robin": ["american-robin-4.jpg", "american-robin-3.jpg", "american-robin-2.jpg", "american-robin-5.jpg"],
    "eastern-bluebird": ["eastern-bluebird-perched.jpg", "eastern-bluebird-flight.jpg"],
    "american-black-duck": "american-black-duck.jpg",
    "song-sparrow": ["song-sparrow-2.jpg", "song-sparrow.jpg"],
    "american-goldfinch": ["american-goldfinch-sunflower.jpg", "american-goldfinch-branch.jpg",
                           "american-goldfinch-blue.jpg",
                           "american-goldfinch-flight.jpg", "american-goldfinch-feeding.jpg",
                           "american-goldfinch-seed.jpg",
                           "american-goldfinch-stem.jpg", "american-goldfinch-autumn.jpg"],
    "mourning-dove": ["mourning-dove.jpg", "mourning-dove-2.jpg"],
    "house-sparrow": ["house-sparrow-2.jpg", "house-sparrow.jpg", "house-sparrow-3.jpg"],

    # Saul Kere, 22 May 2026 — Nikon Coolpix
    "rufous-treepie": ["rufous-treepie.jpg", "rufous-treepie-2.jpg"],
    "spotted-owlet": ["spotted-owlet-2.jpg", "spotted-owlet.jpg", "spotted-owlet-3.jpg"],
    "red-whiskered-bulbul": ["red-whiskered-bulbul.jpg", "red-whiskered-bulbul-2.jpg"],
    "indian-pond-heron": ["indian-pond-heron.jpg", "indian-pond-heron-2.jpg"],
    "purple-heron": ["purple-heron.jpg", "purple-heron-2.jpg", "purple-heron-3.jpg"],
    "pied-bushchat": "pied-bushchat.jpg",
    "black-drongo": ["black-drongo.jpg", "black-drongo-2.jpg", "black-drongo-3.jpg"],
    "common-myna": "common-myna.jpg",
    "great-cormorant": "great-cormorant.jpg",
    "purple-rumped-sunbird": ["purple-rumped-sunbird.jpg", "purple-rumped-sunbird-2.jpg"],

    # Saul Kere, 17 May 2026 + Valley School / Aadarsh Palm Retreat, 24 May 2026
    # 1 = adult passing a berry to a begging juvenile; 2 = the pair again
    "white-cheeked-barbet": ["white-cheeked-barbet.jpg", "white-cheeked-barbet-2.jpg",
                             "white-cheeked-barbet-3.jpg", "white-cheeked-barbet-4.jpg"],
    "rose-ringed-parakeet": ["rose-ringed-parakeet.jpg", "rose-ringed-parakeet-2.jpg",
                             "rose-ringed-parakeet-3.jpg"],
    "spotted-dove": "spotted-dove.jpg",
    "oriental-magpie-robin": "oriental-magpie-robin.jpg",
    "black-winged-kite": ["black-winged-kite.jpg", "black-winged-kite-2.jpg"],
    "shikra": ["shikra.jpg", "shikra-2.jpg", "shikra-3.jpg"],
    "jerdons-bushlark": ["jerdons-bushlark.jpg", "jerdons-bushlark-2.jpg"],
    "red-vented-bulbul": "red-vented-bulbul.jpg",

    # Saul Kere, 22 May 2026 (the wider set)
    "black-kite": ["black-kite.jpg", "black-kite-3.jpg", "black-kite-2.jpg"],
    "gray-headed-swamphen": ["gray-headed-swamphen-3.jpg", "gray-headed-swamphen.jpg",
                             "gray-headed-swamphen-2.jpg"],
    "red-wattled-lapwing": "red-wattled-lapwing.jpg",
    "little-egret": "little-egret.jpg",
    "white-browed-wagtail": "white-browed-wagtail.jpg",

    # Pennsylvania / New York, August 2026 — Sony a6700
    "european-starling": ["european-starling-crop.jpg", "european-starling-full.jpg",
                          "european-starling.jpg", "european-starling-2.jpg"],
    "rock-pigeon": ["rock-pigeon.jpg", "rock-pigeon-2.jpg"],
    # cedar-waxwing-2 (DSC06832) and american-crow (DSC06772) were two of the six
    # "unidentified" 9 Aug frames in ~/Downloads/owie, worked out on 10 Nov. The crow
    # is American on your say-so (the photo alone can't rule out Fish Crow).
    "cedar-waxwing": ["cedar-waxwing.jpg", "cedar-waxwing-2.jpg"],
    "american-crow": "american-crow.jpg",

    # September–October 2026 — Sony a6700 (originals in ~/Desktop/sept; DSC numbers below).
    # Goldfinch got extra photos behind its hero; the new robin (DSC08031), house sparrow
    # (DSC08010) and cardinal (DSC07979) now lead their lists; Red-tailed Hawk is a new page.
    #   goldfinch: DSC08189 flight, DSC08131 feeding, DSC08449 seed (6-7 Sep),
    #              DSC08353 stem (7 Sep), DSC08630 autumn plumage (5 Oct)
    #   robin DSC08031 · house sparrow DSC08010, DSC08017 · cardinal DSC07979 (6 Sep)
    #   hawk DSC08741 soaring, DSC08665 perched, DSC08666 taking off (5 Oct)
    "red-tailed-hawk": ["red-tailed-hawk-4.jpg", "red-tailed-hawk.jpg", "red-tailed-hawk-2.jpg", "red-tailed-hawk-3.jpg",
                        "red-tailed-hawk-5.jpg", "red-tailed-hawk-6.jpg"],

    # 13 Aug 2026, an outing with no eBird checklist (~/Downloads/owie, DSC06960)
    "chipping-sparrow": "chipping-sparrow.jpg",

    # Bengaluru, 24-27 May 2026 — Nikon Coolpix P1000, the originals of photos you'd put
    # on eBird (~/Desktop/ebird photos). Left out: "bee eater 2" (two small birds on the
    # same perch as -2, buildings behind).
    "asian-green-bee-eater": ["asian-green-bee-eater.jpg", "asian-green-bee-eater-2.jpg",
                              "asian-green-bee-eater-3.jpg", "asian-green-bee-eater-4.jpg"],
    "black-winged-stilt": "black-winged-stilt.jpg",
    "brahminy-kite": ["brahminy-kite.jpg", "brahminy-kite-2.jpg"],
    "eurasian-coot": "eurasian-coot.jpg",
    "greater-coucal": ["greater-coucal.jpg", "greater-coucal-2.jpg"],
    "medium-egret": "medium-egret.jpg",
    "asian-openbill": ["asian-openbill.jpg", "asian-openbill-2.jpg", "asian-openbill-3.jpg"],
    "painted-stork": ["painted-stork.jpg", "painted-stork-2.jpg"],
    "scaly-breasted-munia": "scaly-breasted-munia.jpg",
    "indian-spot-billed-duck": "indian-spot-billed-duck.jpg",
    "white-breasted-waterhen": "white-breasted-waterhen.jpg",
    "white-throated-kingfisher": "white-throated-kingfisher.jpg",

    # October 2026 — Sony a6700. PSU Arboretum, 21-25 Oct (~/Desktop/oct), and Sapsucker
    # Woods, Ithaca, 30-31 Oct (~/Desktop/ithaca 1). The new perched Red-tailed Hawk (25 Oct)
    # leads its list because you labelled it the hero; the new robin (american-robin-5, 25 Oct)
    # stays behind the current robin hero -- your call, 2 Nov.
    "black-capped-chickadee": ["black-capped-chickadee-2.jpg", "black-capped-chickadee.jpg"],
    "blue-jay": ["blue-jay-3.jpg", "blue-jay-2.jpg"],
    "coopers-hawk": ["coopers-hawk-crop.jpg", "coopers-hawk.jpg"],
    "canada-goose": ["canada-goose.jpg", "canada-goose-2.jpg"],
    "mallard": ["mallard.jpg", "mallard-2.jpg", "mallard-3.jpg"],
    "hooded-merganser": ["hooded-merganser-crop.jpg", "hooded-merganser.jpg", "hooded-merganser-2.jpg"],
    "turkey-vulture": ["turkey-vulture-crop.jpg", "turkey-vulture.jpg"],
    "belted-kingfisher": ["belted-kingfisher-crop.jpg", "belted-kingfisher.jpg", "belted-kingfisher-2.jpg"],
    "red-bellied-woodpecker": "red-bellied-woodpecker.jpg",
    "downy-woodpecker": "downy-woodpecker.jpg",
    "tufted-titmouse": ["tufted-titmouse-crop.jpg", "tufted-titmouse.jpg"],   # gentle crop (55%)
    "white-breasted-nuthatch": ["white-breasted-nuthatch.jpg", "white-breasted-nuthatch-crop.jpg",
                                "white-breasted-nuthatch-2.jpg"],
    "red-winged-blackbird": ["red-winged-blackbird.jpg", "red-winged-blackbird-2.jpg"],
    "rusty-blackbird": ["rusty-blackbird-crop.jpg", "rusty-blackbird.jpg"],
    "wood-duck": ["wood-duck-crop.jpg", "wood-duck-full.jpg"],
    # "-crop" files are closer crops you okayed (2 Nov) of a photo whose bird was small in the
    # frame; the full photo always follows on the bird's page. Only a main photo or a
    # homepage photo gets cropped -- the rest stay as you shot them.
}

# Your about-page portrait. Drop the file directly into images/ (not
# images/species/) and put its filename here — e.g. PORTRAIT = "portrait.jpg".
# Leave it as None to show a placeholder instead. Update this line any time
# you want to swap in a new photo, same as any other photo.
PORTRAIT = "portrait.jpg"

# The photo people see when a link to the site gets pasted somewhere — an
# text message, iMessage, Slack, a Google result. Put a species slug here and
# that bird's featured photo (the first one listed for it above) gets used.
#
# Leave it as None and the site falls back to whatever photo you added most
# recently — which means the preview quietly changes every time you add a
# bird. Naming one here pins it.
#
# Species pages always preview with their own bird's photo regardless; this
# is only the site-wide default, for the homepage and everything else.
SHARE_IMAGE = "american-goldfinch"

# A note on scripts/photo_dates.json: eleven of your earliest photos had no camera date
# anywhere to be found, so each carries the date of the closest eBird log of that bird --
# the latest log on or before 29 Aug 2026, by which time they were all already up. That's
# an estimate of the day, not a certainty:
#   american-black-duck 14 Jun · american-goldfinch-sunflower 29 Aug · american-robin-2 29 Aug
#   eastern-bluebird-flight 29 Aug · eastern-bluebird-perched 29 Aug · mourning-dove 29 Aug
#   northern-cardinal-2 23 Aug · house-sparrow 17 Aug · song-sparrow 17 Aug · spotted-owlet-3 22 May
#   american-goldfinch-branch 9 Aug (the same frame as -blue, whose camera date is 9 Aug)
# To correct one, just change its date in that file.
#
# Photos from outings with no eBird checklist (2, 9, 13, 14 Aug and 7, 12 Sep 2026 --
# you went out without your phone) keep their real camera date in that file, but the
# site shows the date of that bird's closest eBird sighting instead (build.py does it,
# in photo_date()). Those outings stay out of the sighting counts.
#
# The homepage shows your NEWEST photos, in a fixed pattern. It's built from
# blocks of nine photos -- six landscape and three vertical -- laid out so the
# tall ones are spread across the four columns instead of bunched up. Two
# arrangements alternate (the second is the first flipped, so the verticals sit
# one-on-the-left / two-on-the-right instead of two-on-the-left / one-on-the-right).
# Each landscape slot takes the newest landscape photo not shown yet, each vertical
# slot the newest vertical photo, so the page changes whenever you add photos --
# including extra photos of birds already on the site.
#
# "Newest" means when the photo was TAKEN: the build reads that from the camera
# the first time it sees a photo and writes it in scripts/photo_dates.json, so
# there's nothing to type. (A photo with no camera date counts as taken the day
# you added it; one whose date was never known counts as oldest.)
#
# HOME_BLOCKS is how many nine-photo blocks the page has: 2 = 18 photos.
HOME_BLOCKS = 2

# At most this many photos of any one bird IN EACH SHAPE -- so a bird can have this
# many landscape photos and this many vertical ones on the page. It stops a single
# good morning with one bird from filling the page.
HOME_PER_SPECIES = 2

# Single photos to keep off the homepage -- by filename, so the bird's OTHER
# photos can still appear. Use this for a photo that's weak or a near-twin of
# another; use HOME_EXCLUDE below to hide a whole bird.
HOME_HIDE_PHOTOS = [
    "black-winged-kite.jpg",      # the bird is a speck in a gray sky
    "black-winged-kite-2.jpg",    # same scene
    "red-tailed-hawk-3.jpg",      # the takeoff shot -- kept on the hawk's own page
    # Full versions of photos that have a "-crop" -- the crop goes on the homepage instead
    "belted-kingfisher.jpg",
    "tufted-titmouse.jpg",
    "hooded-merganser.jpg",
    "rusty-blackbird.jpg",
    "turkey-vulture.jpg",
    "coopers-hawk.jpg",
    "european-starling-full.jpg",
    "white-breasted-nuthatch-2.jpg",
    "blue-jay-2.jpg",             # the vertical one by the brick wall -- a bit dull
    "black-capped-chickadee.jpg", # the 25 Oct PSU one; the Ithaca larch shot is the hero
    "red-winged-blackbird.jpg",   # singing male on bare branches
    "american-goldfinch-seed.jpg", # the vertical one eating a seed on the sunflower
    "white-breasted-nuthatch.jpg", # upside down on the trunk
    "turkey-vulture-crop.jpg",     # (its full version is hidden above too)
]

# Photos to put at the TOP of the homepage regardless of date, in this order (each
# takes the first free slot of its shape). Use it to hand-pick what greets people
# for a while; empty the list to go back to pure newest-first. A pinned photo stays
# up top until you take it out of this list, so new photos of that shape land
# below it -- worth clearing now and then.
HOME_PINNED = [
    # 2 Nov: the tall photos from the lower half moved up top
    "red-tailed-hawk-6.jpg",
    "mallard-3.jpg",
    "american-robin-4.jpg",
    "red-tailed-hawk-5.jpg",      # 8 Dec: hawk in flight, lit orange
]

# On the Species page every bird's tile is the same wide shape, so a tall photo
# gets trimmed top and bottom to fit (on that page only -- the bird's own page and
# the homepage show the whole photo). By default the middle is kept. List a photo
# here to keep a different part: 0 keeps the top, 50 the middle, 100 the bottom.
# A new tall main photo that comes out with the bird cut off just needs a line here.
TILE_FOCUS = {
    "northern-cardinal-4.jpg": 10,
    "american-robin-4.jpg": 40,
    "american-black-duck.jpg": 65,
    "spotted-owlet-2.jpg": 40,
    "medium-egret.jpg": 100,          # keeps the reflection
    "white-throated-kingfisher.jpg": 90,
    "red-bellied-woodpecker.jpg": 75,
}

# (Until Oct 2026 the homepage was a hand-picked list of birds instead. If you ever
# want a "best of" section back, this was the order:
#     american-goldfinch, american-black-duck, ruby-throated-hummingbird,
#     red-tailed-hawk, american-robin, common-myna, eastern-bluebird,
#     northern-cardinal, rufous-treepie, white-cheeked-barbet, spotted-owlet,
#     rock-pigeon, european-starling)

# Birds to keep OFF the homepage entirely, however recent their photos are. Put
# the slug here and the bird keeps its own species page but never reaches the
# front page. (This is per bird, not per photo -- so a bird with one weak photo
# and one good one is hidden for both.)
HOME_EXCLUDE = [
    "black-kite",
    "spotted-dove",
    "purple-heron",
    "shikra",
    "jerdons-bushlark",
    "pied-bushchat",
    "white-browed-wagtail",
    "song-sparrow",
    "red-whiskered-bulbul",
    "wood-duck",
    "rusty-blackbird",
    "tufted-titmouse",
    "white-breasted-nuthatch",   # "for now", 8 Dec
]
