# 🍌 banana

A collection of freely licensed banana images: bananas, plantains, banana plants, flowers, leaves and banana dishes.

- `images/<topic>/` holds the images, sorted into 277 folders such as `banana-bread`, `banana-tree`, `plantains` and `banana-split`, plus folders for banana in other languages (`banane`, `pisang`, `banana-japanese`, `xiangjiao-chinese`, ...). Files are named after their titles, for example `banana-bread/one-bowl-banana-bread-with-cacao-nibs-3.jpg`.
- `CREDITS.csv` lists the title, creator, license and source page for every image.

Off-topic images (things that turned up in searches but aren't bananas) and anything not safe for work were filtered out with an image classifier (CLIP), with the borderline cases checked by hand.

Every image is public domain or under an open license (almost all Creative Commons; a handful of Wikimedia files are GFDL or similar). Some licenses are NonCommercial (NC) or NoDerivatives (ND), and most require attribution. Check `CREDITS.csv` before you reuse an image.

Sources: [Openverse](https://openverse.org), [Wikimedia Commons](https://commons.wikimedia.org), and [iNaturalist](https://www.inaturalist.org). The `musa-*` folders hold iNaturalist photos of wild and cultivated banana plants, one folder per species (for example `musa-velutina` is the pink banana). Those photos were resized to 800px.

## Real banana photos (added December 2026)

69,557 more photos from Wikimedia Commons and iNaturalist were added to the same folders. They were sorted by subject with CLIP (checked against about 260 hand-labeled photos) and filed into topic folders such as `banana-plant`, `banana-flower`, `banana-bunch-hanging` (fruit still on the plant), `banana-plantation`, `banana-leaf`, `banana-market`, `green-bananas`, `banana-ripe-yellow`, `overripe-banana`, `banana-food` and `banana-animals`. Large topics continue in numbered folders (`banana-plant-2`, `banana-plant-3`, ...). `banana-misc` holds photos the model could not place. These photos are 500px on the long side.

Photos already in the repo were skipped, and photos that looked like something other than a banana were left out. `tools/real-photos/catalog.csv` has the model's subject and ripeness confidence, place and date for each of these photos, and `tools/real-photos/scripts/` has the scripts that collected and sorted them.
