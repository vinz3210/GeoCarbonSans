"""Second optical pass. Work in upright coordinates on the base drawings.
Keep cap and foot cuts flat. Give the spine a continuous tangent at each join.
"""
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

def shape(c,g,w,it,changes):
    tilt=.12 if it else 0
    points=[[x-tilt*y,y] for x,y in g.coordinates]
    def move(ids,dx=0,dy=0):
        for i in ids:
            points[i][0]+=dx
            points[i][1]+=dy
    def halfway(i,a,b,t=.5):
        points[i]=[x+(y-x)*t for x,y in zip(points[a],points[b])]
    def level(ids,j):
        m=sum(points[i][j] for i in ids)/len(ids)
        for i in ids:points[i][j]=m
    heavy=(w-400)/500
    if c=='ß':
        # Square inner join, round outer shoulder and a slightly flared exit.
        level([2,3,4],1)
        move([1],0,58)
        move([3],-36)
        move([24],0,4)
        move([25],0,96)
        move([12,13],-20*(1-heavy))
        move([12],0,8)
        move([13],0,9)
        move([19],0,8)
    if c=='ẞ':
        move([7,8,9],20*(1-heavy))
        move([27],26)
        move([26],0,-13)
    if c=='S':
        move([1],0,-19)
        move([4,5,6],12)
        move([17,18,19],-12)
        move([3],-15*heavy)
        move([16],16*heavy)
        move([6],0,26)
        move([19],0,-22)
        move([9],0,-18)
        move([22],0,15)
    if c=='s':
        move([15,16],-15)
        move([1],0,6)
    if c in 'EF':
        move([7,8],0,10+heavy*19)
        move([9,10],0,6+heavy*6)
        level([6,7,10,11],0)
    for (j,ids),v in changes:
        for i in ids:points[i][j]+=v
    if c=='ß':
        level([22,23,24],1)
        points[25][1]=min(points[25][1],points[24][1]-9)
    if c=='d':
        # The shoulder has its own apex. Leave a long horizontal tangent
        # on each side so the control handle never folds into the apex.
        t=max(0,(w-400)/500)
        post=points[9][0]
        top=552 + 26*t
        width=96 + 24*t
        drop=34 + 20*t
        points[6][1]=top
        points[7]=[post-width,top]
        points[8]=[post-width*.43,top]
        points[9]=[post,top-drop]
        # Roll the counter into the stem, with a second quadratic control.
        # Joining two off-curve points creates a smooth implied midpoint.
        x=points[13][0]
        ceiling=434-34*t-9*t**3
        points[13][1]=ceiling-26
        points[14][1]=ceiling-(41-12*t)
        points.insert(14,[x-(x-points[14][0])*.36,ceiling+6])
        g.flags.insert(14,0)
        g.endPtsOfContours[1]+=1
    if c=='S':
        halfway(7,6,8,.37)
        halfway(20,19,21,.37)
    if c=='s':
        for i in (7,9,22,24):halfway(i,i-1,i+1)
    if c=='‚' and it and w<=600:
        # Keep the tip outside the incoming diagonal until the heavy master.
        points[8][0]=min(points[7][0]-5,points[8][0])
        points[8][1]=min(points[7][1]-3,points[8][1])
    if c=='6' and it:
        # The short turn beneath the diagonal must advance into the bowl.
        points[22][0]=max(points[21][0]+3,points[22][0])
        points[22][1]=min(points[21][1],points[22][1])
    if c=='ẞ':halfway(10,9,11,.33)
    g.coordinates=GlyphCoordinates((round(x+y*tilt),round(y)) for x,y in points)
    return g

def adjustments(table,c,w,it):
    if c not in table:return []
    lo,hi=(0,2 if it else 1) if w<700 else ((2,4) if it else (1,3))
    r={300:0,400:0,500:.31,600:.65,700:0,800:.48,900:1}[w]
    a,b=[table[c].get(str(i),[]) for i in (lo,hi)]
    # The italic 8 has its own topology. Fade its corrections in from 400.
    if it and c=='8' and lo==0:a=[]
    def items(q):return {(j,tuple(ids)):x for j,ids,x in q}
    a=items(a);b=items(b)
    return [(key,((1-r)*a.get(key,0)+r*b.get(key,0))*(.63 if w==300 else 1)) for key in sorted(set(a)|set(b))]

def finish(table,c,g,w,it):
    if c in table or c in 'sSßẞEF':
        shape(c,g,w,it,adjustments(table,c,w,it))
    return g

