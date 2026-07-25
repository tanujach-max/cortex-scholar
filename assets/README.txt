Optional background images for Cortex Scholar
================================================

Drop these two files in this folder to use custom illustrated
backgrounds instead of the built-in SVG scene:

    assets/background_light.png   (used in light mode)
    assets/background_dark.png    (used in dark mode)

Recommended: wide landscape images (roughly 16:9), no text or UI
elements baked into the image — app.py draws the navbar, headings,
cards, and buttons on top of whatever background is loaded.

If either file is missing, app.py automatically falls back to a
hand-drawn CSS/SVG scene for that mode. Nothing breaks either way —
this is purely optional.