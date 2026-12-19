"""Finish the text and symbol set. Maintain a common construction on the full axis."""
from math import hypot, sin, cos, pi
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

def accents(f,w,it):
    # Match the optical centre of the paired dots to each upright or slanted bowl.
    # Keep one height per case across all letters of the same style.
    shifts={'Ä':[0,0,0,2,-2],'Ö':[-4,0,0,2,2],'Ü':[-2,2,-2,4,-2],
            'ä':[2,0,2,0,-6],'ö':[-2,2,-4,2,0],'ü':[0,2,2,4,0]}
    def blend(v):
        if w<=400:return v[0] if w==400 else 0
        if w<=700:
            return round(v[0]+(w-400)/300*(v[2 if it else 1]-v[0]))
        i=2 if it else 1
        return round(v[i]+(w-700)/200*(v[i+2]-v[i]))
    for c,dx in shifts.items():
        comp=f['glyf'][f.getBestCmap()[ord(c)]].components[1]
        comp.x+=blend(dx)
        comp.y+=blend([-2,4,2 if c.isupper() else 4,-2,-2])

# Fine adjustments to the completed master after rounding the terminals.
# The variable build interpolates their effect into both adjacent weights.
ALIGNMENT = {'Q': {'1': [[0, [8, 9, 10, 11, 12, 13, 14, 15, 16, 17], -2],
             [1, [0, 1, 11, 12, 13, 14, 15, 16, 17, 18, 19, 29], 2],
             [0, [2, 3, 4], 1]],
       '2': [[1,
              [0,
               1,
               2,
               3,
               4,
               5,
               6,
               7,
               8,
               9,
               10,
               11,
               12,
               13,
               14,
               15,
               16,
               17,
               18,
               19,
               20,
               21,
               22,
               23,
               24,
               25,
               26,
               27,
               28,
               29],
              -1],
             [0, [8, 9, 10, 11, 12, 13, 14, 15, 16, 17], -1],
             [1, [2, 3, 4, 8, 9, 10, 20, 21, 22, 26, 27, 28], 1]]},
 'u': {'1': [[0, [14, 15, 16, 17, 18, 19], 1]]},
 'r': {'1': [[0, [5, 12, 13, 14, 15], 2]]},
 'p': {'1': [[0, [0, 1, 2, 3, 4, 5, 6], -1]]},
 'N': {'1': [[0, [0, 1, 2, 3, 4, 5], 1]]},
 'I': {'1': [[0, [0, 1, 2, 3, 4, 5], -2]]},
 '↗': {'1': [[0, [0, 1], -1]]},
 '\\': {'1': [[0, [3, 4, 5, 9, 10, 11], 1]],
        '2': [[0, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], 1],
              [1, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], -1]]},
 '+': {'1': [[0,
              [0,
               1,
               2,
               3,
               4,
               5,
               6,
               7,
               8,
               9,
               10,
               11,
               12,
               13,
               14,
               15,
               16,
               17,
               18,
               19,
               20,
               21,
               22,
               23,
               24,
               25,
               26,
               27],
              -1]]},
 '=': {'1': [[1,
              [0,
               1,
               2,
               3,
               4,
               5,
               6,
               7,
               8,
               9,
               10,
               11,
               12,
               13,
               14,
               15,
               16,
               17,
               18,
               19,
               20,
               21,
               22,
               23],
              -1]],
       '2': [[1, [12, 13, 14, 21, 22, 23], -1],
             [1, [0, 1, 2, 9, 10, 11, 15, 16, 17, 18, 19, 20], 1]]},
 '|': {'1': [[0, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], 1]],
       '2': [[0, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], 1]]},
 '/': {'2': [[1, [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11], -1]]}}

def apply(c,g,w,it,changes):
    slant=.12 if it else 0
    p=[[x-y*slant,y] for x,y in g.coordinates]
    def move(i,dx,dy):
        p[i][0]+=dx
        p[i][1]+=dy
    def level(ids,j):
        mean=sum(p[i][j] for i in ids)/len(ids)
        for i in ids:p[i][j]=mean
    def toward(a,b,r):
        dx,dy=b[0]-a[0],b[1]-a[1]
        l=max(1,hypot(dx,dy))
        return [a[0]+dx*r/l,a[1]+dy*r/l]
    def mid(a,b):
        return [(x+y)/2 for x,y in zip(a,b)]
    corners={}
    extra={}

    # Keep the inside angles of diagonals sharp and the baseline level.
    tips={'s':[0,1,15,16],'S':[0,1,13,14],'ß':[0,12,13,18,19,26],
          'ẞ':[0,4,16,17,29],'E':[4,5,8,9,12,13],'F':[4,5,8,9,11,12],
          'K':[0,1,2,4,5,7,8,10],'k':[0,1,2,4,5,7,8,10],
          'Z':[0,7,8,15],'z':[0,7,8,15],'V':[0,1,5,6],
          'C':[0,8,9,17],'c':[0,8,9,17],'Q':[9,10],
          'a':[8,9,10],'q':[8,9,10],'e':[4,5,14],
          'n':[0,1,6,7,12],'m':[0,1,10,11,16,17,22],
          't':[1,2,4,5,7,8,11,12],'u':[0,1,7,8,9,10],'r':[0,4,5,7],
          'p':[0,1,10],'y':[0,1,5,6,9,10],'f':[0,2,3,8,9,14,15,17],
          'J':[0,1,5,6],'N':[0,7,8,15],'U':[0,1,7,8],'L':[1,2,4,5],
          'I':[0,1,2,3]}
    corners={i:12 for i in tips.get(c,[])}
    if c in 'Ww':
        move(6,0,-12)
        move(12,0,-12)
    if c=='y':move(3,0,20)
    cuts={'2':[9,10,18,19],'3':[0,1,8,9,16,17],'4':[0,7,8,11,12,14,15,17],
          '5':[0,1,8,12,13],'7':[0,2,3,9],'+':[0,2,3,5,6,8,9,11],
          '±':[0,2,3,5,6,8,9,11,12,13,14,15],'×':[0,1,3,4,6,7,9,10],
          '÷':[0,1,2,3],'=':list(range(8)),'^':[0,6,7,9],
          '$':[0,1,12,13,16,17,28,29],'?':[0,10,11,21]}
    for i in cuts.get(c,[]):corners[i]=12
    if c in '_-–—|/\\':corners={i:12 for i in range(4)}
    for (j,ids),v in changes:
        for i in ids:p[i][j]+=v
    if c in 'sS':
        for i in ([7,9,22,24] if c=='s' else [7,20]):
            p[i]=mid(p[i-1],p[i+1]) if c=='s' else toward(p[i-1],p[i+1],hypot(p[i][0]-p[i-1][0],p[i][1]-p[i-1][1]))
    if c in 'EF':level([6,7,10,11],0)
    if c in 'Kk':level([2,3,9,10],0)
    if c in 'OQoU':
        # Independently shape the extremities of the oval, preserving the
        # vertical tangent on the sides and a horizontal tangent at the apex.
        seq={'O':[16,20],'o':[16,20],'Q':[11,15],'U':[4]}
        for i in seq[c]:
            j=i-1 if i not in (16,11) else len(p)-1
            for k,side in [(j,j-1),(i+1,i+2)]:
                q=p[k].copy()
                q[0]=p[side][0]
                q[1]=p[i][1]
                a,b=(p[side],p[i]) if j==k else (p[i],p[side])
                sidefactor=.57
                tipfactor=.19 if c!='U' else .23
                amount=sidefactor if j==k else tipfactor
                endamount=tipfactor if j==k else sidefactor
                p[k]=[x+(y-x)*amount for x,y in zip(a,q)]
                extra[k]=[x+(y-x)*endamount for x,y in zip(b,q)]
    if c in 'Oo':
        for i in [2,6,10,14]:p[i]=mid(p[i-1],p[i+1])
    if c in '.:…;÷?':
        start=0
        for end in g.endPtsOfContours:
            if end-start==15:
                cx,cy=mid(p[start+4],p[start+12])[0],mid(p[start],p[start+8])[1]
                rx=(p[start+12][0]-p[start+4][0])/2
                ry=(p[start+8][1]-p[start][1])/2
                for i in range(16):
                    ang=pi*i/8
                    scale=1/cos(pi/8) if i%2 else 1
                    dy=-cos(ang)*scale*ry
                    p[start+i]=[cx-sin(ang)*scale*rx-slant*dy,cy+dy]
            start=end+1
    if c in '«»‹›':
        for s in range(0,len(p),16):
            for i in [s+5,s+11]:p[i]=mid(p[i-1],p[i+1])
    if c in ',;':
        s=len(p)-10
        for i in [s+1,s+3]:
            a,b,q=p[i-1],p[i+1],p[i]
            p[i]=[x+.44*(y-x) for x,y in zip(a,q)]
            extra[i]=[x+.44*(y-x) for x,y in zip(b,q)]
    # Round bowls use a pair of quadratics to ease into the extremum.
    if c in 'QCce':
        arcs={'Q':[1,3,5],'C':[3,5,12,14],'c':[3,5,12,14],'e':[8,10,12]}
        for k in arcs[c]:
            a,b=p[k-1],p[k+1]
            h=[a[0],b[1]] if (c=='Q' and k==3 or c in 'Cc' and k in [5,14] or c=='e' and k==10) else [b[0],a[1]]
            radius=.407 if c=='Q' else .434 if k<10 else .46
            p[k]=[x+(y-x)*radius for x,y in zip(a,h)]
            extra[k]=[x+(y-x)*radius for x,y in zip(b,h)]
    if c in ',;':
        radius=.48*hypot(p[-4][0]-p[-3][0],p[-4][1]-p[-3][1])
        corners={len(p)-4:radius,len(p)-3:radius}
    coords=[]
    flags=type(g.flags)('B') if hasattr(g.flags,'typecode') else bytearray()
    start=0
    for j,end in enumerate(g.endPtsOfContours):
        for i in range(start,end+1):
            if i in corners:
                a=p[i-1 if i>start else end]
                b=p[i+1 if i<end else start]
                coords.extend([toward(p[i],a,corners[i]),p[i],toward(p[i],b,corners[i])])
                flags.extend([1,0,1])
            else:
                coords.append(p[i])
                flags.append(g.flags[i]&1)
            if i in extra:
                coords.append(extra[i])
                flags.append(0)
        g.endPtsOfContours[j]=len(coords)-1
        start=end+1
    g.flags=flags
    g.coordinates=GlyphCoordinates((round(x+y*slant),round(y)) for x,y in coords)
    if w==700:
        for j,ids,v in ALIGNMENT.get(c,{}).get('2' if it else '1',[]):
            for i in ids:
                x,y=g.coordinates[i]
                g.coordinates[i]=x+(0 if j else v),y+(v if j else 0)
    return g

