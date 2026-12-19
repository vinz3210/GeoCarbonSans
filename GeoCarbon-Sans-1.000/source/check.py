from pathlib import Path
from fontTools.ttLib import TTFont
import re
root=Path(__file__).resolve().parents[1]
seen=set()
for file in sorted(root.glob('*/*/GeoCarbonSans-*.*')):
 f=TTFont(file,checkChecksums=2)
 for tag in f.keys()[1:]: f[tag]
 cmap=f.getBestCmap()
 hmtx=f['hmtx']
 for plain,accent in zip('AOUaoueeoousGGww','ÄÖÜäöüêèòõúšĜĞŵẅ'):
  assert hmtx[cmap[ord(plain)]][0]==hmtx[cmap[ord(accent)]][0],(file,plain,accent)
 for pair in ('()', '[]', '{}', '<>'):
  left,right=[cmap[ord(c)] for c in pair]
  assert hmtx[left][0]==hmtx[right][0], (file,pair)
 for ch in '()[]{}<>@&%€#':
  n=cmap[ord(ch)]
  assert f['glyf'][n].numberOfContours=={'@':2,'&':2,'#':2,'%':5}.get(ch,1), (file,n)
 assert len({hmtx[cmap[ord(n)]+'.tf'][0] for n in '0123456789'})==1
 names=f['name']
 ps=names.getDebugName(6)
 assert ps.startswith('GeoCarbonSans') and re.fullmatch('[a-zA-Z0-9-]+',ps)
 assert (ps,file.suffix) not in seen
 seen.add((ps,file.suffix))
 assert names.getDebugName(5)=='Version 1.000'
 assert names.getDebugName(3)=='1.000;NONE;'+ps
 assert abs(f['head'].fontRevision-1.0)<.00001
 assert 'Rubik' in names.getDebugName(0) and 'SIL' in names.getDebugName(13)
 assert len(f.getBestCmap())==893
 assert not [c for c in 'ÄÖÜäöüßẞ€·→↗›…°©↓↑←„“”’ŁœŠŽĽĐȘȚİşČŐŰĞşçøÅãñáµ−×±™«»ÉÈÇáŹłćńÁŐŽŸœ' if ord(c) not in f.getBestCmap()]
 assert {'kern','mark','mkmk'} <= {r.FeatureTag for r in f['GPOS'].table.FeatureList.FeatureRecord}
 assert 'liga' in [r.FeatureTag for r in f['GSUB'].table.FeatureList.FeatureRecord]
 assert bool(f['OS/2'].fsSelection&1)==('Italic' in file.name)
 assert abs(f['post'].italicAngle-(-6.843 if 'Italic' in file.name else 0))<.001
 if 'VF' in file.name:
  axis,=f['fvar'].axes
  assert (axis.axisTag,axis.minValue,axis.defaultValue,axis.maxValue)==('wght',300,400,900)
  assert names.getDebugName(axis.axisNameID)=='Weight'
  assert [i.coordinates['wght'] for i in f['fvar'].instances]==list(range(300,901,100))
  assert len({names.getDebugName(i.postscriptNameID) for i in f['fvar'].instances})==7
  for ch in 'WKk_^±°×÷~()[]{}GcywẞfzP„“”‚‘’›‹»«@€%#*–—/\\&!?:=<>$↗':
   assert f['gvar'].variations[cmap[ord(ch)]], ch
  for n in ('A','M','O','S','E','F','L','o','period','uni2197','s','N','C','K','k','X','x','germandbls','one','two','three','four','five','seven'):
   assert f['gvar'].variations[n]
 else:
  assert 'fvar' not in f
  assert f['OS/2'].usWeightClass in range(300,901,100)
 # The optical lookup is additive and shared by all kerning features.
 layout=f['GPOS'].table
 index=len(layout.LookupList.Lookup)-1
 assert all(index in r.Feature.LookupListIndex for r in layout.FeatureList.FeatureRecord if r.FeatureTag=='kern')
 pairs={(a,b.SecondGlyph):b.Value1.XAdvance for raw in layout.LookupList.Lookup[index].SubTable for sub in [getattr(raw,"ExtSubTable",raw)] for a,row in zip(sub.Coverage.glyphs,sub.PairSet) for b in row.PairValueRecord}
 assert len(pairs)>=3411
 assert pairs[('A','V')]<0 and pairs[(cmap[57],cmap[57])]>0
 print(file.name,'OK')
assert len(seen)==32
