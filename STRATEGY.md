# Strategy — Draw the Cutest Puppy

## What the entry is

A golden cartoon puppy, drawn entirely in code by `main.py` into a 1024×1024
PNG (`entry.png`, 34,558 bytes — well under the 1 MiB cap). The puppy sits
front and centre on sunny grass: oversized glossy eyes, floppy dark-brown ears,
a cream forehead blaze, blushing cheeks, a tongue-out smile, a red bandana
around its neck, tiny toe-lined paws, and a wagging tail with a fluffy cream
tip. Around it, a warm scene — gradient sky, a rayed sun, clouds, floating
hearts, sparkles, flowers, and a little red ball to play with.

## Technique

Pure Python 3 standard library, nothing else: `zlib` + `struct` hand-encode
the PNG, so the program runs on any grader image with no third-party packages
and no fonts. The renderer is a small 2× supersampled rasteriser (ellipses,
scanline polygons, rotated ellipses, thick lines, quadratic beziers, soft
translucent blends) written from scratch, and the output is fully
deterministic — the same bytes on every run. `MAKEFUN_OUTPUT_DIR` is honoured
for the output path, with `/output` as the fallback.

## Why it should win the "cutest" read

- **Baby-schema face.** The eyes are the whole bet: 58 px radius on a
  472 px-wide head, with two white gloss dots each (one large, one small) so
  they read as wet and alive, plus fanned eyelashes and soft eyebrows. Big
  eyes + small muzzle + round cheeks is the classic cute trigger, and the face
  takes up most of the frame.
- **One accent, warm palette.** The red bandana is the single saturated
  accent against golden fur, cream belly, and a warm peach-to-cream sky. The
  red ball echoes it in the corner, so the colour story stays tight instead of
  scattering.
- **Expression and life.** Tongue out, blush on both cheeks, tail raised and
  wagging, a soft shadow grounding the body — the puppy is happy, not just
  posed. Hearts and sparkles say "adorable" without cluttering the face.
- **Clean composition.** Nothing competes with the face: the background is a
  simple gradient, the grass is a flat band at the bottom, and every prop sits
  at the edges. At thumbnail size the eyes, ears, and bandana still read.

## Size and time facts

- Output: 1024×1024 PNG, 34,558 bytes (cap 1 MiB).
- Runtime: seconds, single-threaded, ~12 MB buffer — far inside the limits.
- Reproducibility: deterministic bytes; the program was run in a clean
  directory with a fresh `MAKEFUN_OUTPUT_DIR` and produced the same image.
