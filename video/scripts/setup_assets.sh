#!/usr/bin/env bash
# Copies the open-licence fonts out of node_modules and makes the film-grain textures.
# Run from the video/ folder after `npm install`.
set -euo pipefail
mkdir -p public/fonts public/grain
cp node_modules/@fontsource/bebas-neue/files/bebas-neue-latin-400-normal.woff2 public/fonts/
cp node_modules/@fontsource/cormorant-garamond/files/cormorant-garamond-latin-500-italic.woff2 public/fonts/
cp node_modules/@fontsource/cormorant-garamond/files/cormorant-garamond-latin-600-normal.woff2 public/fonts/
cp node_modules/@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-400-normal.woff2 public/fonts/
cp node_modules/@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2 public/fonts/
cp node_modules/@fontsource/fredericka-the-great/files/fredericka-the-great-latin-400-normal.woff2 public/fonts/
for i in 0 1 2 3; do
  ffmpeg -v error -y -f lavfi -i "color=c=gray:s=512x512,noise=alls=70:allf=t+u:all_seed=$((i+3))" -frames:v 1 "public/grain/g$i.png"
done
echo "assets ready"
