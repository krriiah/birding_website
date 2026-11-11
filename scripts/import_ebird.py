#!/usr/bin/env python3
"""Rebuilds scripts/ebird_data.py from a fresh eBird "Download my data" export.

Usage:
    python3 scripts/import_ebird.py path/to/MyEBirdData.csv
    python3 scripts/build.py          # regenerate the site with the new data

Get a fresh export from https://ebird.org/downloadMyData (emailed as a zip;
unzip it first — this script wants the MyEBirdData.csv inside).

This script does two things a plain scrape can't do safely: it runs entirely
on your own exported data (no ToS questions), and it keeps species grouped
into the same life-list categories every time, instead of re-guessing.

New species since the last export land in GROUPS automatically if they match
an existing common name; a genuinely new species (not seen in a prior import)
will stop the script with a clear list — add it to GROUPS below and rerun.
New *locations* don't need a mapping; they just show up with their eBird name
unless you add a friendlier one to LOC_SHORT.
"""
import csv
import re
import sys

# ---------------------------------------------------------------------------
# Species -> display group. Every species in your export must appear in
# exactly one of these lists, or the import stops and tells you which ones
# are missing. Group names are shown as-is on the site (species.html shelves,
# the home page "Browse" row, and each species page's breadcrumb).
# ---------------------------------------------------------------------------
GROUPS = {
    "Ducks & Geese": ["Canada Goose", "Wood Duck", "Indian Spot-billed Duck", "Mallard", "American Black Duck",
                      "Hooded Merganser"],
    "Pigeons & Doves": ["Rock Pigeon", "Spotted Dove", "Mourning Dove"],
    "Cuckoos & Coucals": ["Greater Coucal", "Asian Koel"],
    "Swifts & Hummingbirds": ["Little Swift", "Asian Palm Swift", "Ruby-throated Hummingbird", "Rufous Hummingbird"],
    "Rails, Gallinules & Coots": ["Eurasian Coot", "Gray-headed Swamphen", "White-breasted Waterhen"],
    "Shorebirds & Gulls": ["Black-winged Stilt", "Red-wattled Lapwing", "Laughing Gull"],
    "Storks": ["Asian Openbill", "Painted Stork"],
    "Cormorants": ["Little Cormorant", "Great Cormorant"],
    "Herons, Egrets & Ibis": ["Little Egret", "Indian Pond-Heron", "Medium Egret", "Purple Heron", "Black-headed Ibis"],
    "Raptors & Owls": ["Turkey Vulture", "Black-winged Kite", "Shikra", "Cooper's Hawk", "Red-tailed Hawk", "Black Kite",
                       "Brahminy Kite", "Spotted Owlet"],
    "Bee-eaters, Kingfishers, Hornbills & Barbets": ["Indian Gray Hornbill", "Asian Green Bee-eater",
                                                      "White-throated Kingfisher", "Belted Kingfisher", "White-cheeked Barbet"],
    "Woodpeckers": ["Red-bellied Woodpecker", "Downy Woodpecker"],
    "Parakeets": ["Rose-ringed Parakeet", "Plum-headed Parakeet"],
    "Ioras & Drongos": ["Common Iora", "Black Drongo"],
    "Crows & Jays": ["Blue Jay", "Rufous Treepie", "House Crow", "American Crow", "Large-billed Crow"],
    "Tits & Larks": ["Black-capped Chickadee", "Tufted Titmouse", "Asian Tit", "Jerdon's Bushlark"],
    "Bulbuls, Warblers & White-eyes": ["Common Tailorbird", "Ashy Prinia", "Red-whiskered Bulbul",
                                        "Red-vented Bulbul", "Indian White-eye"],
    "Nuthatches": ["White-breasted Nuthatch"],
    "Starlings, Mynas & Thrushes": ["European Starling", "Common Myna", "Gray Catbird", "Eastern Bluebird",
                                     "American Robin", "Oriental Magpie-Robin", "Pied Bushchat"],
    "Sparrows, Wagtails & Waxwings": ["House Sparrow", "White-browed Wagtail", "Cedar Waxwing"],
    "New World Sparrows & Finches": ["American Goldfinch", "Song Sparrow", "Chipping Sparrow"],
    "Cardinals & Blackbirds": ["Northern Cardinal", "Red-winged Blackbird", "Rusty Blackbird", "Common Grackle"],
    "Sunbirds, Flowerpeckers & Munias": ["Pale-billed Flowerpecker", "Purple-rumped Sunbird", "Loten's Sunbird",
                                          "Scaly-breasted Munia", "White-rumped Munia"],
}

# eBird "spuh"/form entries that should fold into a base species instead of
# appearing as their own life-list entry (e.g. "Rock Pigeon (Feral Pigeon)").
MERGE_TO_BASE = {
    "Rock Pigeon (Feral Pigeon)": "Rock Pigeon",
}

# Verbose eBird hotspot names get a friendlier display name. Anything not
# listed here is used exactly as eBird has it — still accurate, just longer.
LOC_SHORT = {
    "Saul Kere / Sowl Kere": "Saul Kere",
    "Devarabisana halli lake": "Devarabisana Halli Lake",
    "Central Park--The Pond and Hallett Sanctuary": "Central Park",
    "PSU Arboretum--Bird and Pollinator Garden [garden observations only]": "PSU Arboretum",
    "PSU Arboretum--Botanic Gardens (overall)": "PSU Arboretum",
    "Phase 3, Aadarsh Palm Retreat": "Aadarsh Palm Retreat",
}


def slugify(name):
    s = name.lower().replace("'", "")
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)

    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit("No rows found in %s" % sys.argv[1])

    species = {}
    for r in rows:
        cn = MERGE_TO_BASE.get(r["Common Name"], r["Common Name"])
        sci = r["Scientific Name"] if cn == r["Common Name"] else species.get(cn, {}).get("sci") or r["Scientific Name"]
        d = species.setdefault(cn, {"sci": sci, "order": float(r["Taxonomic Order"]), "sightings": []})
        d["order"] = min(d["order"], float(r["Taxonomic Order"]))
        loc = LOC_SHORT.get(r["Location"], r["Location"])
        count = int(r["Count"]) if r["Count"].isdigit() else 1
        d["sightings"].append((r["Date"], loc, count))

    grouped = {name: group for group, names in GROUPS.items() for name in names}
    unmapped = sorted(set(species) - set(grouped))
    if unmapped:
        sys.exit(
            "These species aren't in any GROUPS list yet — add each to a group in\n"
            "scripts/import_ebird.py (pick whichever existing group fits best, or\n"
            "start a new one) and rerun:\n\n  - " + "\n  - ".join(unmapped)
        )

    for d in species.values():
        d["sightings"].sort(key=lambda s: s[0], reverse=True)

    # shelves are shown in real taxonomic order (each group's earliest
    # species), not the order GROUPS happens to be typed in below — so this
    # stays correct even as you add new groups or species over time.
    group_order = {}
    for group, names in GROUPS.items():
        present = [n for n in names if n in species]
        if present:
            group_order[group] = min(species[n]["order"] for n in present)

    slugs_seen = {}
    lines = ["FAMILIES = ["]
    for group in sorted(group_order, key=lambda g: group_order[g]):
        names = [n for n in GROUPS[group] if n in species]
        if not names:
            continue
        names.sort(key=lambda n: species[n]["order"])
        lines.append('    ("%s", [' % group)
        for n in names:
            d = species[n]
            slug = slugify(n)
            if slug in slugs_seen:
                sys.exit("Slug collision: %r and %r both slugify to %r" % (n, slugs_seen[slug], slug))
            slugs_seen[slug] = n
            sightings_str = ", ".join('("%s", "%s", %d)' % s for s in d["sightings"])
            lines.append('        ("%s", "%s", "%s",' % (slug, n.replace('"', '\\"'), d["sci"]))
            lines.append("         [%s])," % sightings_str)
        lines.append("    ]),")
    lines.append("]")

    patches = {}
    for d in species.values():
        for _, loc, _ in d["sightings"]:
            patches[loc] = patches.get(loc, 0) + 1
    patch_list = sorted(patches.items(), key=lambda kv: -kv[1])
    lines.append("")
    lines.append("PATCHES = [")
    for loc, n in patch_list:
        lines.append('    ("%s", %d),' % (loc.replace('"', '\\"'), n))
    lines.append("]")

    header = '''"""Real data imported from an eBird "Download my data" CSV export.

Generated by scripts/import_ebird.py — do not hand-edit FAMILIES or PATCHES
here; re-run the importer against a fresh export instead. Everything else
in the site (bio copy, gear, field notes) lives in scripts/build.py.
"""

'''
    with open("scripts/ebird_data.py", "w", encoding="utf-8") as f:
        f.write(header + "\n".join(lines) + "\n")

    total_observations = sum(len(d["sightings"]) for d in species.values())
    print("Wrote scripts/ebird_data.py: %d species, %d observations, %d locations."
          % (len(species), total_observations, len(patches)))
    print("Now run: python3 scripts/build.py")


if __name__ == "__main__":
    main()
