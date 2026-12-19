# Real banana photos

This folder holds the catalog, overview sheet and scripts for a second collection of 80,895 photos. The photos themselves (about 11 GB in 34 zips) are too big for this repository, so they are not in git. Each zip unpacks into the folders listed below.

80,895 real, openly licensed photos of bananas, sorted by what they show.
Sources: 10,017 from Wikimedia Commons, 70,878 from iNaturalist.
1,503 near-duplicate photos were removed.

## Folders

- `1-fruit/bunches/green/`: 262
- `1-fruit/bunches/mixed-or-in-between/`: 709
- `1-fruit/bunches/red-variety/`: 16
- `1-fruit/bunches/spotted-or-overripe/`: 412
- `1-fruit/bunches/yellow/`: 617
- `1-fruit/markets-and-transport/`: 1,657
- `1-fruit/peeled-sliced-and-cut-open/`: 480
- `1-fruit/single-bananas/green/`: 41
- `1-fruit/single-bananas/mixed-or-in-between/`: 226
- `1-fruit/single-bananas/red-variety/`: 9
- `1-fruit/single-bananas/spotted-or-overripe/`: 126
- `1-fruit/single-bananas/yellow/`: 292
- `2-growing/flowers/`: 17,759
- `2-growing/fruit-on-the-plant/green/`: 8,786
- `2-growing/fruit-on-the-plant/ripening-or-ripe/`: 134
- `2-growing/plantations/`: 4,239
- `2-growing/stems-leaves-and-roots/`: 1,824
- `2-growing/whole-plants/`: 39,496
- `3-food-and-dishes/`: 1,870
- `4-with-animals/`: 284
- `8-hard-to-tell/`: 868
- `9-probably-not-banana/`: 788

## How it was sorted

Every photo was sorted by an image model (CLIP), tuned and checked against about 260 photos labeled by eye.
- Subject folders (flowers, plants, fruit on the plant, plantations, bunches, single bananas) were right for roughly 9 in 10 photos in spot checks.
- Ripeness is only filed into green / yellow / spotted-or-overripe / red when the model was confident; everything else is in `mixed-or-in-between`.
- `8-hard-to-tell/` holds photos the model could not place, and `9-probably-not-banana/` holds photos that look like something else (people, notes, other plants). They are kept rather than thrown away.
- `catalog.csv` has the model's confidence for each photo, so you can re-sort by it.

## Licenses and credit

Every photo has its author, license and source link in `catalog.csv` (the `attribution` column is ready to paste).
- 16,263 photos are free for any use, including commercial (CC0, public domain, CC BY, CC BY-SA). Filter `free_for_any_use = yes`.
- The rest are non-commercial (CC BY-NC and similar) or no-derivatives licenses. They are fine for personal use with credit, not for selling.
- If you share or publish a photo, credit the author as shown in `attribution` and link the license.

Images are 500px on the long side (iNaturalist 'medium' size, Wikimedia Commons 500px thumbnails).
