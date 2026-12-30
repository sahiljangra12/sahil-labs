# Brand guidelines

## Logo

The Sahil Labs logo is the Sahil Lab logo with one letter added. The word SAHIL, the arc, the star and the letters L, A and B keep the shapes and places measured from the original artwork (`brand/fit_original.py`, `brand/original-curves.json`). The new S is the first letter of SAHIL at the size of the small line, which stays centred where it was. Redrawn as vectors, the original artwork and ours overlap by 97 percent; the rest is the soft edge of the picture it was traced from.

The original Sahil Lab logo and its website are not changed by this project.

The symbol is the S crossed by the arc and the star, the way the arc crosses the I and the L in the logo.

## The eight labs

One alphabet, with the cuts and round turns of the original, and one star at one angle. Each symbol carries one idea: an A with an orbit, a gravity well, a layered planet, two lines of sight, a tensor with one lit cell, a T that points forward, an open book, and an N drawn as a wave.

## Rules

- One colour: white on dark or black on light.
- Clear space of half the symbol's height on every side.
- The symbol alone below 110 pixels in width.
- No tilt, outline, glow or gradient.

## Type and colour

Mona Sans (SIL Open Font License), sentence case. Black, white and one set of greys. Colour is kept for data and status.

## Files

`python brand/family.py` draws every logo file into `public/brand/<id>/` and the shapes used by the sites into `kit/family.json`. `python kit/previews.py FOLDER` draws the link previews. `python kit/apply.py LAB PATH` copies the shared design into a lab's repository.
