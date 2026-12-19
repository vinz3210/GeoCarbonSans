"""Optical details for 1.000. Coordinates use the upright design space.
The same construction runs at each master, including the implied on-curves.
"""
from math import hypot, sin, cos, pi
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

def shape(c,g,w,it,changes):
    slant=.12 if it else 0
    p=[[x-y*slant,y] for x,y in g.coordinates]
    t=max(0,(w-400)/500)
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
    if c=='b':
        p[3][1]=p[5][1]-39-23*t
        p[4][0]=p[3][0]+54
        p[5][0]=p[3][0]+136-21*t
        corners={1:12,2:12}
    if c=='B':
        move(8,10+19*t,0)
        move(7,0,9+14*t)
        move(9,0,-13-15*t)
        corners={0:13}
    if c in 'Yv':
        move(3,0,(24+28*t) if c=='Y' else (24+13*t))
        move(2,0,-16)
        move(4,0,-16)
        corners={0:14,1:14,5:14,6:14}
        if c=='Y':corners.update({9:13,10:13})
    if c=='A':
        corners={0:13,9:13,12:13,8:13}
        move(10,6,0)
        move(11,-6,0)
    if c=='j':corners={1:12,2:12,6:12,7:12}
    if c=='i':corners={i:12 for i in range(4)}
    if c in 'DP':
        a=9 if c=='D' else 11
        move(a,0,6+17*t)
        move(a+1,0,6+17*t)
        corners={0:13}
        if c=='P':corners[10]=13
    if c=='h':
        p[3][1]=p[5][1]-27+10*t
        p[4][0]=p[3][0]+62-16*t
        corners={i:13 for i in [0,1,2,8,9,14]}
    if c=='g':
        move(9,0,-49*t)
        move(11,50*t,0)
        corners={12:12,13:12}
    if c=='1':
        corners={0:13,2:17,3:17,9:13}
    if c=='M':
        move(17,0,-13*t)
        move(16,6*t,-13*t)
        move(18,-6*t,-13*t)
        move(15,-9*t,-14*t)
        move(19,9*t,-14*t)
        corners={i:13 for i in [0,12,13,21]}
    if c=='R':
        move(11,0,-36*t)
        corners={0:13,9:12,10:12,12:13}
    for (j,ids),v in changes:
        for i in ids:p[i][j]+=v
    if c=='b':
        level([4,5,6],1)
        p[4][0]=min(p[4][0],p[3][0]+61)
        p[3][1]=min(p[3][1],p[5][1]-35-15*t)
    if c=='A':
        level([9,10],0)
        level([11,12],0)
    if c=='j':
        p[0]=p[8].copy()
    if c in 'ij!':
        # Eight equal quadratic arcs. Compensate for slant about the centre.
        start=len(p)-16
        cx,cy=mid(p[start+4],p[start+12])[0],mid(p[start],p[start+8])[1]
        rx=(p[start+12][0]-p[start+4][0])/2
        ry=(p[start+8][1]-p[start][1])/2
        for i in range(16):
            ang=pi*i/8
            radius=1/cos(pi/8) if i%2 else 1
            dy=-cos(ang)*radius*ry
            p[start+i]=[cx-sin(ang)*radius*rx-slant*dy,cy+dy]
    if c=='h':
        level([4,5,6],1)
        p[3][1]=max(p[5][1]-34,p[3][1])
    if c in 'DP':
        # Join the floor to the right arc with two consecutive controls.
        a=9 if c=='D' else 11
        x,y=p[a]
        u,v=p[a+2]
        p[a+1]=[x+.56*(u-x),y]
        extra[a+1]=[u,y+.44*(v-y)]
    if c=='#':
        # Rebuild all sixteen exterior corners from their shared bar edges.
        for i in [1,5,8,13,16,20,23,28,31,35,38,43,46,50,53,58]:
            a,b=(i-2)%60,(i+2)%60
            if i in (5,8,13,16,35,38,43,46):
                if i in (5,13,35,43):p[i]=[p[b][0],p[a][1]]
                else:p[i]=[p[a][0],p[b][1]]
            p[i-1]=toward(p[i],p[a],14)
            p[i+1]=toward(p[i],p[b],14)
    if c in '„“”‚':
        # The two handles meet at a shared midpoint. The cap remains
        # tangent to both rails, including in intermediate weights.
        for s in range(0,len(p),14):
            a=s+7
            span=hypot(p[a][0]-p[a+4][0],p[a][1]-p[a+4][1])
            r=span*.55
            p[a+1]=toward(p[a],p[a-1],-r)
            p[a+3]=toward(p[a+4],p[a+5],-r)
            p[a+2]=mid(p[a+1],p[a+3])
            level([s,s+1,s+13],0)
            level([s+1,s+2,s+3],1)
            level([s+3,s+4,s+5],0)
            # Rounded head with two quadratic segments per quadrant.
            for i in [s+1,s+3]:
                a,b=p[i-1],p[i+1]
                q=p[i].copy()
                for j,anchor in enumerate([a,b]):
                    h=q.copy()
                    if anchor[1]==q[1]:
                        h[0]=q[0]-slant*(q[1]-p[i+(1 if j==0 else -1)][1])
                    else:h[0]=q[0]-slant*(q[1]-anchor[1])
                    r=[x+.4142*(y-x) for x,y in zip(anchor,h)]
                    if j:extra[i]=r
                    else:p[i]=r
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
    return g

