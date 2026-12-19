# 🍌 banana

A collection of 93,902 freely licensed banana images: bananas, plantains, banana plants, flowers, leaves, plantations, markets and banana dishes.

## Folders

`images/<topic>/` holds every image, in 277 topic folders. Files are named after their titles, for example `images/banana-bread/one-bowl-banana-bread-with-cacao-nibs-3.jpg`. A folder holds at most 900 files, so big topics continue in numbered folders (`banana-plant`, `banana-plant-2`, `banana-plant-3`, ...).

- **Fruit:** `green-bananas`, `banana-ripe-yellow`, `overripe-banana`, `red-banana`, `banana-bunch`, `banana-fruit`, `sliced-banana`, `banana-peel`, `banana-market`, ...
- **Growing:** `banana-plant`, `banana-tree`, `banana-flower`, `banana-bunch-hanging` (fruit still on the plant), `banana-ripening`, `banana-plantation`, `banana-leaf`, ...
- **Species:** `musa-*` folders, one per species of wild and cultivated banana (for example `musa-velutina` is the pink banana), plus `ensete`.
- **Food:** `banana-bread`, `banana-split`, `banoffee-pie`, `banana-pancakes`, `fried-plantain`, `banana-food`, ...
- **Other languages:** `banane`, `pisang`, `platano`, `banana-japanese`, `xiangjiao-chinese`, ...
- **Everything else:** `banana-art`, `banana-animals`, `banana-misc` (bananas that didn't fit a topic), ...

## How it's sorted

Images were collected from searches for banana in English and 30 other languages, and from banana photos on Wikimedia Commons and iNaturalist. An image model (CLIP) sorted them by subject, checked against a set of photos labeled by hand. The same model filtered out images that aren't bananas and anything not safe for work, with the borderline cases checked by eye. Duplicates were removed.

## Licenses and credits

Every image is public domain or under an open license, almost all Creative Commons. `CREDITS.csv` lists the title, creator, license and source page for every file.

- 21,326 images are free for any use, including commercial (public domain, CC0, CC BY, CC BY-SA).
- The rest are NonCommercial (NC) or NoDerivatives (ND). They're fine for personal use with credit, but not for selling.
- Most licenses require credit. When you share an image, name its creator and link its license, as shown in `CREDITS.csv`.

Sources: [iNaturalist](https://www.inaturalist.org), [Flickr](https://www.flickr.com) via [Openverse](https://openverse.org), and [Wikimedia Commons](https://commons.wikimedia.org).

## Tools

`tools/` has the scripts that collect, filter and sort the images. `tools/real-photos/catalog.csv` has extra details for the Commons and iNaturalist photos: the model's subject and ripeness confidence, place and date. `BananaRunbook.md` explains how to add more images.
