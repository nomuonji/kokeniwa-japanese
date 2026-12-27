#!/bin/sh
# Resize the four workbook covers without changing their original artwork.
# Requires ImageMagick 7 (magick) or 6 (convert) with WebP encoding support.
# Run: sh scripts/build_book_thumbnails.sh [output-directory]
# The optional output directory is useful for reviewing a regeneration.
set -eu

root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
output=${1:-"$root/site/static/covers"}
if command -v magick >/dev/null 2>&1; then
    converter=magick
elif command -v convert >/dev/null 2>&1; then
    converter=convert
else
    echo "ImageMagick with WebP support is required." >&2
    exit 1
fi

mkdir -p "$output"
temporary=$(mktemp -d "${TMPDIR:-/tmp}/kokeniwa-covers.XXXXXX")
trap 'rm -rf "$temporary"' EXIT HUP INT TERM

for stem in japanese-reading anime-japanese-context onomatopoeia-in-context collocations-in-context; do
    source="$root/site/static/covers/$stem.jpg"
    for width in 320 640; do
        file="$stem-$width.webp"
        "$converter" "$source" -auto-orient -strip -filter Lanczos \
            -resize "${width}x" -quality 85 -define webp:method=6 \
            "webp:$temporary/$file"
        mv "$temporary/$file" "$output/$file"
    done
done
