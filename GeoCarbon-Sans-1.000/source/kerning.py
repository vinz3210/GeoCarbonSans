"""Add optical adjustments to the existing GPOS kerning after drawing each master."""
from pathlib import Path
from itertools import product
import json
from fontTools.otlLib.builder import buildLookup, buildPairPosGlyphs, buildValue

DATA = json.loads(Path(__file__).with_name('kerning.json').read_text('utf8'))

def add_pairs(font, weight, italic):
    index = (weight - 300) // 100 + 7 * int(italic)
    cmap = font.getBestCmap()
    layout = font['GPOS'].table
    features = layout.FeatureList.FeatureRecord
    # Keep a matching set of pairs across masters, including zero deltas.
    pairs = {}
    for pair, values in DATA.items():
        key = tuple(cmap[ord(c)] for c in pair)
        # At wght >= 500, GSUB substitutes alternate currency glyphs.
        choices = [(name, name + '.BRACKET.varAlt01') if name in ('Euro', 'yen')
                   else (name,) for name in key]
        for glyphs in product(*choices):
            pairs[glyphs] = (buildValue(dict(XAdvance=values[index])), None)
    lookup = buildLookup(buildPairPosGlyphs(pairs, font.getReverseGlyphMap()), flags=8)
    number = len(layout.LookupList.Lookup)
    layout.LookupList.Lookup.append(lookup)
    layout.LookupList.LookupCount = number + 1
    # Share the lookup across scripts so numeric runs also work in DFLT.
    for record in features:
        if record.FeatureTag == 'kern':
            feature = record.Feature
            feature.LookupListIndex.append(number)
            feature.LookupCount = len(feature.LookupListIndex)
