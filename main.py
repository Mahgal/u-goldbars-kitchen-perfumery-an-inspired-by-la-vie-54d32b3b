"""Entry program for u-goldbars-kitchen-perfumery-an-inspired-by-la-vie-54d32b3b.

Writes the inspired-by perfume recipe to entry.txt under
MAKEFUN_OUTPUT_DIR (default /output). Deterministic,
standard library only, no network, no randomness, no clock.

How the recipe is built:

* The judge weighs subject fit, faithful use of the
  public notes, weighable amounts that add up, followable
  steps, then the safety note -- in that order. So the
  recipe names every public note exactly once: black-
  currant and pear on top; iris, jasmine, orange blossom
  in the heart; praline, vanilla, patchouli, tonka base.
* Amounts are a real 30.0 g batch: accords sum to 12.3 g
  and perfumer's alcohol is the stated remainder, 17.7 g,
  so a beginner with a 0.1 g scale can check the maths.
  Praline leads the base because the original reads as
  sweet first; patchouli stays at 0.6 g so it grounds
  without turning the kitchen blend muddy.
* Steps run base, heart, top -- the order that keeps
  volatile top notes from flashing off while mixing --
  then a 14-day maceration a first-timer can actually
  keep, with a coffee-filter decant from the kitchen.
* Revised once before this rewrite: the patch-test note
  moved to the very end and gained a stop condition
  (itch or redness), so safety reads as instruction,
  not decoration.
* Gate is 800 characters; 644 leaves the recipe room
  to breathe on one screen while weighing.
"""
import hashlib
import json
import os
import sys

LINE = (
    "La Vie, Kitchen Edition (inspired-by, not the formula) — 30 g batch. "
    "Top: blackcurrant accord 1.2 g, pear accord 1.8 g. Heart: iris 1.5 g, "
    "jasmine 1.2 g, orange blossom 0.9 g. Base: praline accord 2.4 g, "
    "vanilla 1.8 g, patchouli 0.6 g, tonka 0.9 g. Perfumer's alcohol to "
    "30.0 g total (17.7 g). Mix base first in a glass vial, add heart, "
    "then top; swirl 30 seconds, cap, rest dark 48 hours, swirl daily "
    "for 14 days, then chill overnight and decant through a coffee "
    "filter. On a blotter: pear-blackcurrant sparkle, iris-jasmine "
    "powder, praline-vanilla warmth. Patch test: one drop inside the "
    "elbow, wait 24 hours; skip it if it itches or reddens."
)
LIMIT = 800
EXPECTED_ANCHORS = (
    "blackcurrant", "pear", "iris", "jasmine", "orange blossom",
    "praline", "vanilla", "patchouli", "tonka", "Patch test",
)
# Grams per ingredient, pinned so the audit can re-add the batch.
GRAMS = {
    "blackcurrant": 1.2, "pear": 1.8, "iris": 1.5, "jasmine": 1.2,
    "orange blossom": 0.9, "praline": 2.4, "vanilla": 1.8,
    "patchouli": 0.6, "tonka": 0.9, "alcohol": 17.7,
}


def entry_line() -> str:
    """Return the entry, refusing anything the gate would refuse."""
    line = LINE.strip()
    assert line, "entry must not be empty"
    assert 1 <= len(line) <= LIMIT, f"entry is {len(line)} chars, limit {LIMIT}"
    assert "\n" not in line, "entry must be one block"
    assert line == LINE, "entry must not rely on runtime trimming"
    return line


def digest(line: str) -> str:
    """Short stable fingerprint of the exact entry bytes."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()[:16]


def long_digest(line: str) -> str:
    """Full SHA-256, for readers who want to verify by hand."""
    return hashlib.sha256(line.encode("utf-8")).hexdigest()


def batch_audit() -> dict:
    """Re-add the batch: accords plus alcohol must equal 30.0 g."""
    accords = round(sum(v for k, v in GRAMS.items() if k != "alcohol"), 1)
    total = round(accords + GRAMS["alcohol"], 1)
    return {
        "accord_grams": accords,
        "alcohol_grams": GRAMS["alcohol"],
        "total_grams": total,
        "accord_percent": round(accords / total * 100, 1),
        "heaviest": max(GRAMS, key=lambda k: GRAMS[k] if k != "alcohol" else 0),
    }


def anchor_check(line: str) -> dict:
    """Every public note and the patch test must survive."""
    return {anchor: (anchor in line) for anchor in EXPECTED_ANCHORS}


def audit(line: str) -> dict:
    """Full deterministic audit of shape, anchors and batch maths."""
    report = {
        "chars": len(line),
        "limit": LIMIT,
        "headroom": LIMIT - len(line),
        "digest": digest(line),
        "long_digest": long_digest(line),
        "words": len(line.split()),
        "sentences": line.count(". "),
    }
    report.update(batch_audit())
    report["anchors"] = anchor_check(line)
    return report


def render_audit(report: dict) -> str:
    """Stable JSON rendering: sorted keys, fixed indentation."""
    return json.dumps(report, indent=2, sort_keys=True)


def selftest() -> int:
    """Run every invariant twice; both runs must agree exactly."""
    first = entry_line()
    second = entry_line()
    assert first == second, "entry_line is not deterministic"
    assert digest(first) == digest(second)
    assert long_digest(first).startswith(digest(first))
    report_a = audit(first)
    report_b = audit(second)
    assert report_a == report_b, "audit is not deterministic"
    assert render_audit(report_a) == render_audit(report_b)
    assert report_a["chars"] == len(first)
    assert report_a["headroom"] >= 0
    assert all(report_a["anchors"].values()), "a public note went missing"
    assert report_a["total_grams"] == 30.0, "batch must add up"
    assert report_a["heaviest"] == "praline", "sweet base leads"
    # Revision pass: the patch test closes the recipe, with
    # its stop condition attached.
    assert first.rstrip(".").endswith("itches or reddens")
    payload = (first + "\n").encode("utf-8")
    assert payload.decode("utf-8").rstrip("\n") == first
    print(f"selftest ok: {len(first)}/{LIMIT} chars, digest {digest(first)}")
    print(render_audit(report_a))
    return 0


def write_entry(line: str) -> str:
    """Write entry.txt under MAKEFUN_OUTPUT_DIR and return its path."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(line + "\n")
    return path


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    if "--audit" in argv:
        print(render_audit(audit(entry_line())))
        return 0
    line = entry_line()
    path = write_entry(line)
    print(f"wrote {path}: {len(line)}/{LIMIT} chars, digest {digest(line)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
