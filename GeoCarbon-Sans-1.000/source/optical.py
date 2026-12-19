"""GeoCarbon Sans 1.000. Display masters and optical spacing.
All values use the family's 1000 unit grid. Paths are authored in upright space.
"""
from pathlib import Path
import math,json
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path

def draw(c,w,it):
    t={300:-.37,400:0,500:.17,600:.35,700:.54,800:.76,900:1}[w]
    def b(a,z):return round(a+(z-a)*t,2)
    tilt=.12 if it else 0
    dx=0
    def box(x,y,a,h):
        return f'M{x} {y}v{h}h{a}v{-h}Z '
    def oval(x,y,a,h,rev=False,k=.413):
        if rev:a=-a
        p=lambda i,j:f'{x+i*a} {y+j*h}'
        return f'''M{p(0,-1)}Q{p(-k,-1)} {p(-.707,-.707)}Q{p(-1,-k)} {p(-1,0)}
        Q{p(-1,k)} {p(-.707,.707)}Q{p(-k,1)} {p(0,1)}
        Q{p(k,1)} {p(.707,.707)}Q{p(1,k)} {p(1,0)}
        Q{p(1,-k)} {p(.707,-.707)}Q{p(k,-1)} {p(0,-1)}Z '''
    if c=='W':
        half=b(457,464)
        aw=half*2+b(62,34)
        arm=b(157,237)
        inside=b(181,166)
        cut=b(238,399)
        peak=b(462,341)
        base=b(189,187)
        r=b(91,124)
        top=b(78,100)
        rise=b(83,100)
        dx=9 if it else 0
        path=f'''M{-half+3} 730 Q{-half} 746 {-half+15} 746 H{-half+arm-11}
        Q{-half+arm} 746 {-half+arm+3} 734 L{-inside} {cut} L{-top} 678
        Q{-top+16} 752 0 752 Q{top-16} 752 {top} 678 L{inside} {cut}
        L{half-arm-3} 734 Q{half-arm} 746 {half-arm+11} 746 H{half-15}
        Q{half} 746 {half-3} 730 L{base+r} {rise}
        Q{base+r-22} -6 {base} -6 Q{base-r+21} -6 {base-r} {rise}
        L0 {peak} L{-base+r} {rise} Q{-base+r-21} -6 {-base} -6
        Q{-base-r+22} -6 {-base-r} {rise} Z'''
    elif c in 'Kk':
        cap=c=='K'
        width=b(555,674) if cap else b(456,589)
        aw=width+b(85,62)
        l=-width/2+b(16,12)
        a=l+(b(150,233) if cap else b(144,225))
        ht=746 if cap else b(548,570)
        joint=b(367,370) if cap else b(269,274)
        reach=b(68,86) if cap else b(50,64)
        foot=l+width-(b(180,282) if cap else b(157,255))
        start=l+width-(b(183,269) if cap else b(171,252))
        hub=l+(b(282,438) if cap else b(260,407))
        path=f'''M{l} 0 V746 H{a} V{joint+reach} L{start} {ht}
        H{l+width-10} L{hub} {joint+10} L{l+width} 0 H{foot} L{a} {joint-reach} V0 Z'''
    elif c=='_':
        a=b(466,502)
        aw=a+60
        path=box(-a/2,b(-197,-177),a,b(104,135))
    elif c=='^':
        h=b(354,319);a=b(211,255);v=b(100,91);r=b(76,125)
        dx=-20 if it else 0
        aw=2*a+62
        path=f'M{-a} {h} L{-r} {b(702,677)} Q{-r+21} 758 0 758 Q{r-21} 758 {r} {b(702,677)} L{a} {h} H{v} L0 {b(602,542)} L{-v} {h} Z'
    elif c in '±×÷+=|':
        a=b(231,251);bar=b(109,165);stem=b(119,187)
        aw=a*2+89
        def plus(y,r,stem,bar):
            i=stem/2;z=bar/2
            return f'M{-i} {y-r} V{y-z} H{-a} V{y+z} H{-i} V{y+r} H{i} V{y+z} H{a} V{y-z} H{i} V{y-r} Z '
        if c=='+':path=plus(333,a,stem,bar)
        if c=='±':
            path=plus(b(360,411),b(151,166),stem,bar)+box(-a,b(41,0),2*a,bar)
        if c=='=':
            space=b(55,43)
            path=box(-a,333+space,a*2,bar)+box(-a,333-space-bar,a*2,bar)
        if c=='÷':
            rad=b(84,113)
            gap=b(178,223)
            path=box(-a,333-bar/2,a*2,bar)+oval(0,333-gap,rad,rad)+oval(0,333+gap,rad,rad)
        if c=='×':
            p=b(198,246);q=b(115,125);r=p-q
            path=f'M{-p} {333+q} L{-q} {333+p} L0 {333+r} L{q} {333+p} L{p} {333+q} L{r} 333 L{p} {333-q} L{q} {333-p} L0 {333-r} L{-q} {333-p} L{-p} {333-q} L{-r} 333 Z'
        if c=='|':
            aw=stem+134
            path=box(-stem/2,-166,stem,1063)
    elif c=='°':
        a=b(191,201)
        aw=a*2+54
        path=oval(0,566,a,191)+oval(0,566,b(83,46),b(115,80),True,.23)
    elif c=='~':
        a=b(238,275);u=b(134,117);l=b(229,199);h=b(418,435)
        aw=a*2+89
        path=f'''M{-a} {l} Q{-a+8} {h-12} {-u} {h-12}
        Q{-65} {h-12} 12 {b(368,363)} Q{u-14} {b(314,326)} {u} {h}
        H{a} Q{a-5} {l+11} {u} {l+11} Q58 {l+11} -14 {b(281,271)}
        Q{-u+14} {b(324,308)} {-u} {l} Z'''
    elif c=='↗':
        # Two independent arms allow the italic stem to lean without widening the tip.
        aw=868
        tilt=0
        # The shaft and head stop at a common flat, diagonal cut.
        weight=min(1,max(-.4,t*1.86))
        start=-244-10*weight
        top=625+21*weight
        end=249+12*weight+(200 if it else 0)
        base=40+4*weight
        thick=34+7*weight
        angle=math.atan2(top-base,end-start)
        sn=math.sin(angle);cs=math.cos(angle)
        left=(start-thick*sn,base+thick*cs)
        right=(start+thick*sn,base-thick*cs)
        wing=264+6*weight
        cap=49+10*weight
        def p(x,y):return f'{x} {y}'
        path=f'''M{p(*right)} L{p(*left)}
        L{p(end-(140 if it else 110),top-95)}
        L{p(end-wing-(11 if it else 0),top-32-cap)}
        L{p(end-wing,top-32)} L{p(end-18,top)}
        L{p(end+10,top-28)} L{p(end+(-51 if it else 35),top-wing-28)}
        L{p(end+(-51 if it else 35)-cap,top-wing-32)}
        L{p(end-(91 if it else 57),top-(132 if it else 148))} Z'''
    elif c in '«»‹›':
        n=2 if c in '«»' else 1
        direction=-1 if c in '»›' else 1
        spread=b(204,270)
        h=b(214,261)
        width=b(258,350)
        aw=round(width+86+spread*(n-1))
        waist=b(86,115)
        middle=b(135,184)
        axis=b(335,322)-(32 if it and direction==-1 else 0)
        dx=(14 if direction==1 else -7) if it else 0
        path=''
        for i in range(n):
            pos=(i-(n-1)/2)*spread
            def p(u,v):return f'{pos+direction*(u-width/2)} {axis+direction*v}'
            path+=f'''M{p(0,0)} Q{p(0,waist*.63)} {p(49,waist)}
              L{p(width-46,h-7)} Q{p(width-21,h+11)} {p(width-3,h-14)}
              Q{p(width+11,h-33)} {p(width-10,h-48)}
              L{p(middle,0)} L{p(width-10,-h+48)}
              Q{p(width+11,-h+33)} {p(width-3,-h+14)}
              Q{p(width-21,-h-11)} {p(width-46,-h+7)}
              L{p(49,-waist)} Q{p(0,-waist*.63)} {p(0,0)} Z '''

    elif c=='4':
        aw=b(572,636)
        l=b(-263,-299)
        post=b(45,14);r=b(194,242);end=b(264,301)
        upper=b(306,338);lower=b(174,151)
        path=f'''M{post} 0 V{lower} H{l+99} Q{l} {lower} {l} {lower+96}
        Q{l} {lower+130} {l+37} {lower+201} L{b(-9,-42)} 746 H{b(156,211)}
        L{b(-92,-48)} {upper} H{post} V{b(443,411)} H{r} V{upper}
        H{end} V{lower} H{r} V0 Z'''
    elif c=='?':
        aw=b(481,520)
        l=b(-207,-220);r=b(198,218)
        x=b(-42,-18)
        dot=b(84,131)
        neck=b(43,70)
        end=b(217,276)
        high=b(617,558)
        path=f'''M{l} 706 Q{-119} 752 -8 752 Q{r-86} 752 {r-43} {b(702,711)} Q{r} {b(652,670)} {r} {b(561,570)}
        Q{r} {b(465,469)} {b(92,113)} {b(381,406)}
        Q{x+neck+3} {b(325,365)} {x+neck} {end} H{x-neck}
        Q{x-neck-9} {end+64} {x-neck-8} {end+99}
        Q{x-neck-7} {b(388,431)} {x+28} {b(453,483)}
        Q{b(42,8)} {b(505,500)} {b(42,8)} {b(554,522)}
        Q{b(42,8)} {high} {b(-62,-54)} {high} Q-132 {high} {l} {high-38} Z'''
        path+=oval(x+(14 if it else 0),dot-6,dot,dot)

    else:return
    aw=round(aw)
    pen=TTGlyphPen(None)
    parse_path(path,TransformPen(pen,(1,0,tilt,1,aw/2+dx-tilt*333,0)))
    return pen.glyph(),aw


def details(g,c,w,it):
    """Refine the return of the eszett, the t arm and punctuation, before spacing."""
    import copy
    if c not in 'ẞßt;$Q':return g
    g=copy.deepcopy(g)
    light=max(0,min(1,(700-w)/300))
    def move(ids,dx=0,dy=0):
        if c=="$":dx,dy=dx*(1-light),dy*(1-light)
        for i in ids:
            x,y=g.coordinates[i]
            g.coordinates[i]=round(x+dx+(.12 if it else 0)*dy),round(y+dy)
    if c=='ẞ':
        # Tuck the upper opening under the cap, preserving a flat return to the stem.
        move([7,8,9],-65*light)
        move([10],-28*light,16*light)
        move([24,25,26],15*light)
        move([27],-15*light)
    if c=='ß':
        move([18,19],25*light)
        move([20,21,22],-16*light)
        move([15,16,17],-16*light)
        move([12,13],14*light)
        move([17,18],0,-10*light)
        move([2,4],0,5*light)
    if c=='t':
        move([7,8],-27*light)
        move([11,12],-12*light)
    if c==';':
        move([22,23],5*light,20*light)
        move([24],11)
        move([21],-1,15)
    if c=='$':
        move([7],-22,-18)
        move([8],0,-46)
        move([23],29,14)
        move([24],0,26)
        move([16,17],-18)
        move([18],2,10)
        move([22],-4,9)
        move([2],0,-7)
    if c=='Q':
        move([1,3],-4*light)
        move([5],6*light)
        move([9,10],-43*light)
        move([8],-8*light)
    return g


def axes(g,it):
    """Design controls for the original outlines. Never depend on any other font."""
    tilt=.12 if it else 0
    xx=[x-tilt*y for x,y in g.coordinates]
    yy=[y for x,y in g.coordinates]
    cx=(min(xx)+max(xx))/2;cy=(min(yy)+max(yy))/2
    hx=max(1,max(xx)-cx);hy=max(1,max(yy)-cy)
    result=[]
    start=0
    for end in g.endPtsOfContours:
        for i in range(start,end+1):
            x=(xx[i]-cx)/hx;y=(yy[i]-cy)/hy
            j=i-1 if i>start else end
            k=i+1 if i<end else start
            # The two neighboring tangents define the optical stroke direction.
            def norm(j,k):
                a=xx[k]-xx[j];b=yy[k]-yy[j]
                length=max(.001,math.hypot(a,b))
                return (-b/length,a/length)
            u,v=norm(j,i);a,b=norm(i,k)
            div=max(.86,1+u*a+v*b)
            nx=(u+a)/div;ny=(v+b)/div
            roundness=0 if g.flags[i]&1 else 1
            controls=[
             (1,0),(0,1),(x,0),(0,y),
             (nx,0),(0,ny),
             (y,0),(x*y,0),(0,x*y),
             (1-x*x,0),(0,1-y*y),
             (x*(1-x*x)*2.5,0),(0,y*(1-y*y)*2.5),
             (nx*roundness,ny*roundness),
             (nx*y,0),(0,ny*x),
             (1-y*y,0),(0,1-x*x),
             (nx*(1-y*y),0),(0,ny*(1-x*x))]
            result.append([(dx+tilt*dy,dy) for dx,dy in controls])
        start=end+1
    # Preserve the horizontal and vertical tangents of the hand-drawn masters.
    for direction,values in enumerate((xx,yy)):
        start=0
        for end in g.endPtsOfContours:
            groups=[]
            for i in range(start,end+1):
                if i==start or abs(values[i]-values[i-1])>1.65:groups.append([])
                groups[-1].append(i)
            if len(groups)>1 and abs(values[start]-values[end])<=1.65:
                groups[0]+=groups.pop()
            for group in groups:
                if len(group)==1:continue
                for j in range(len(controls)):
                    avg=sum(result[i][j][direction]-(tilt*result[i][j][1] if direction==0 else 0) for i in group)/len(group)
                    for i in group:
                        u,v=result[i][j]
                        result[i][j]=(avg+tilt*v,v) if not direction else (u+tilt*(avg-v),avg)
            start=end+1
    return result

def vary(g,params,it):
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    if not any(params):return g
    coords=[]
    for (x,y),controls in zip(g.coordinates,axes(g,it)):
        coords.append((round(x+sum(a*t for (a,b),t in zip(controls,params))),round(y+sum(b*t for (a,b),t in zip(controls,params)))))
    g.coordinates=GlyphCoordinates(coords)
    return g

def settings(table,c,w,it):
    # Interpolate intermediate weights on the same axis as the drawings.
    cut=table.get(c,{})
    def p(i):return (cut.get(str(i),[])+[0]*20)[:20]
    if w==300:return [x*.7 for x in p(0)]
    lo,hi=(0,2 if it else 1) if w<700 else ((2,4) if it else (1,3))
    r={400:0,500:.31,600:.65,700:0,800:.48,900:1}[w]
    return [x+(y-x)*r for x,y in zip(p(lo),p(hi))]

def revise_display(f,w,it,table=None,preview=False):
    if table is None:
        table=json.loads(Path(__file__).with_name('settings.json').read_text(encoding='utf8'))
    cmap=f.getBestCmap();gly=f['glyf'];mt=f['hmtx']
    from refine import finish, adjustments
    from rounds import shape
    from polish import apply, accents
    polish=json.loads(Path(__file__).with_name("polish.json").read_text(encoding="utf8"))
    detail=json.loads(Path(__file__).with_name("rounds.json").read_text(encoding="utf8"))
    refinement=json.loads(Path(__file__).with_name('refinements.json').read_text(encoding='utf8'))
    for c in table:
        if c in 'ÄÖÜäöü':continue
        n=cmap[ord(c)]
        form=draw(c,w,it)
        g,aw=form or (details(gly[n],c,w,it),mt[n][0])
        if form and not preview:aw-={300:-12,400:-7,500:-5,600:-3,700:-1,800:1,900:4}[w]
        params=settings(table,c,w,it)
        if g.isComposite():continue
        gly[n]=finish(refinement,c,vary(g,params,it),w,it)
        if c in detail: shape(c,g,w,it,adjustments(detail,c,w,it))
        if c in polish: apply(c,g,w,it,adjustments(polish,c,w,it))
        g.recalcBounds(gly)
        mt[n]=(aw,g.xMin)
        if c in '€$' and n+'.BRACKET.varAlt01' in gly:
            gly[n+'.BRACKET.varAlt01']=g
            mt[n+'.BRACKET.varAlt01']=mt[n]
    if 'Ä' in table:
        for accent in ('uni0308.case','dieresis'):
            g=gly[accent]
            g.recalcBounds(gly)
            # Keep the dots detached from the bowl and aligned on their common axis.
            cap=accent.endswith('.case')
            t={300:-.37,400:0,500:.17,600:.35,700:.54,800:.76,900:1}[w]
            y0=(g.yMin+g.yMax)/2
            x0=(g.xMin+g.xMax)/2
            rise=(853 if cap else 681)+t*16
            half=100+t*18
            for i,(x,y) in enumerate(g.coordinates):
                side=-1 if i<=g.endPtsOfContours[0] else 1
                radius=(g.yMax-g.yMin)/2
                cx=x0+side*(radius+20)
                xx=x0+side*half+(x-cx)*(76+17*t)/radius
                yy=rise+(y-y0)*(75+16*t)/radius
                g.coordinates[i]=round(xx+(9 if it else 0)),round(yy)
            g.recalcBounds(gly)
            mt[accent]=(mt[accent][0],g.xMin)
        gly[cmap[ord('ä')]].components[1].x+=24
        # Compensate for the overhang of the slanted bowls.
        if it:
            gly[cmap[ord('ü')]].components[1].x+=round(3*t)
            gly[cmap[ord('Ö')]].components[1].x+=round(7+3*t)
            gly[cmap[ord('ä')]].components[1].x-=round(3*t)
        if not it:
            gly[cmap[ord('Ä')]].components[1].x-=round(3*max(0,1-t*2))
    if 'w' in polish:
        n=cmap[ord('w')]
        g=gly[n]
        apply('w',g,w,it,adjustments(polish,'w',w,it))
        g.recalcBounds(gly)
        mt[n]=(mt[n][0],g.xMin)
    accents(f,w,it)
    from copy import deepcopy
    for ch in '0123456789':
        n=cmap[ord(ch)]
        dest=n+'.tf'
        if dest in gly:
            glyph=deepcopy(gly[n])
            tw=mt[dest][0]
            glyph.coordinates.translate((round((tw-mt[n][0])/2),0))
            gly[dest]=glyph
            glyph.recalcBounds(gly)
            mt[dest]=(tw,glyph.xMin)
