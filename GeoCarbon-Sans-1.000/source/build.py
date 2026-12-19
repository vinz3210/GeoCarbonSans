"""Build GeoCarbon Sans from verified upright and italic Rubik 2.300 sources."""
from pathlib import Path
from hashlib import sha256
from math import tan, radians, cos, sin, pi
from io import BytesIO
import sys, math
import urllib.request
from fontTools.ttLib import TTFont
from fontTools.varLib import build
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.designspaceLib import DesignSpaceDocument
from fontTools.otlLib.builder import buildStatTable
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path

ROOT = Path(__file__).resolve().parents[1]
FAMILY = 'GeoCarbon Sans'
STYLES = dict(zip(range(300,901,100), ['Light','Regular','Medium','SemiBold','Bold','ExtraBold','Black']))
URL = 'https://raw.githubusercontent.com/google/fonts/e09ebe46ba39be6077deb3fe9a866fce278bb9f8/ofl/rubik/'
HASHES = ['1b3a7437ba2af80e465e773ed60c5036d1ba6ace492d89046dbcf18fb31e4e88',
          '08c6c4018a5ada8b517407b46897e46cf6ebb106853fbd3e89addb51d3b59c62']
ANGLE = 6.843
Y = 1.066
SLANT = tan(radians(ANGLE))
ARROWS = {'→':0,'↗':1,'↑':2,'↖':3,'←':4,'↙':5,'↓':6,'↘':7}

def style(w,it):
    return ('Italic' if w == 400 else STYLES[w]+' Italic') if it else STYLES[w]

def outline(d, it):
    pen = TTGlyphPen(None)
    target = TransformPen(pen,(1,0,SLANT*Y if it else 0,1,-42 if it else 0,0))
    parse_path(d,target)
    return pen.glyph()

def draw(f,t,it):
    def mix(a,b): return a+(b-a)*t
    def put(n,d): f['glyf'][n] = outline(d,it)
    for char,rot in ARROWS.items():
        name='uni%04X'%ord(char)
        a=rot*pi/4
        stroke=mix(27,65)
        pts=[(-300,-stroke),(-300,stroke),(290-2.42*stroke,stroke),
             (60-.71*stroke,230-.71*stroke),(60+.71*stroke,230+.71*stroke),
             (290+1.42*stroke,0),(60+.71*stroke,-230-.71*stroke),
             (60-.71*stroke,-230+.71*stroke),(290-2.42*stroke,-stroke)]
        coords=[(390+x*cos(a)-y*sin(a),326+x*sin(a)+y*cos(a)) for x,y in pts]
        put(name,'M'+' L'.join(f'{x} {y}' for x,y in coords)+' Z')
        f['hmtx'][name]=(780,0)
        for cmap in f['cmap'].tables:
            if cmap.isUnicode(): cmap.cmap[ord(char)]=name
    return {'uni%04X'%ord(c) for c in ARROWS}

def scale_layout(table,sx,shear,seen):
    if id(table) in seen: return
    seen.add(id(table))
    if hasattr(table,'XCoordinate'):
        table.XCoordinate=round(sx*table.XCoordinate+shear*table.YCoordinate)
        table.YCoordinate=round(Y*table.YCoordinate)
    for k in ('Value1','Value2','Value'):
        rec=getattr(table,k,None)
        if rec is not None and id(rec) not in seen:
            seen.add(id(rec))
            for a in ('XAdvance','XPlacement','YAdvance','YPlacement'):
                if hasattr(rec,a): setattr(rec,a,round(getattr(rec,a)*(sx if a[0]=='X' else Y)))
    for _,sub,_ in table.iterSubTables(): scale_layout(sub,sx,shear,seen)

def ring(x,y,r,ry=None,inner=False):
    ry=ry or r
    sign=1 if inner else -1
    d=f'M{x} {y-ry}'
    for i in range(8):
        a,b=(i+.5)*math.pi/4,((i+1)%8)*math.pi/4
        d+=f' Q{x+sign*r*math.sin(a)/math.cos(math.pi/8)} {y-ry*math.cos(a)/math.cos(math.pi/8)} {x+sign*r*math.sin(b)} {y-ry*math.cos(b)}'
    return d+' Z'
def special_forms(f, w, it):
    """Draw punctuation on a common axis, keeping case and numeric variants aligned."""
    gly, metrics, cmap = f['glyf'], f['hmtx'], f.getBestCmap()
    t = {300:-.48,400:0,500:.165,600:.35,700:.54,800:.76,900:1}[w]
    def blend(a,b):
        return round(a+(b-a)*t)
    slant = .12 if it else 0
    def put(ch, width, path, offset=0, vertical=0, turn=False):
        name = cmap[ord(ch)] if len(ch)==1 else ch
        pen = TTGlyphPen(None)
        sign = -1 if turn else 1
        dx = (width if turn else 0) + offset
        dy = (660 if turn else 0) + vertical
        tr = (sign,0,sign*slant,sign,dx+slant*(dy-330),dy)
        parse_path(path,TransformPen(pen,tr))
        gly[name] = pen.glyph()
        metrics[name] = (round(width),0)

    def paired(pair, width, path):
        # Half-turn the opening form about the text axis for the closing one.
        for i,ch in enumerate(pair):
            put(ch,width,path,offset=5 if it else 0,turn=bool(i))
            base = cmap[ord(ch)]
            for suffix in ['.case','.tf']:
                variant=base+suffix
                if variant in gly:
                    advance=metrics[variant][0]
                    put(variant,advance,path,offset=(width-advance)/2 if i else (advance-width)/2,
                        vertical=43,turn=bool(i))

    # Parentheses stay curved all the way through the middle.
    l = blend(52,30)
    r = l+blend(300,352)
    mid = l+blend(122,186)
    cut = blend(94,149)
    path=f'''M{l} 330 Q{l} 536 {l+92} 675
            Q{l+167} 789 {r-16} 823 Q{r} 827 {r} 810
            V{824-cut+8} Q{r} {824-cut} {r-10} {820-cut}
            Q{mid} {blend(646,619)} {mid} 330
            Q{mid} {blend(14,41)} {r-10} {cut-160}
            Q{r} {cut-164} {r} {cut-172}
            V-150 Q{r} -167 {r-16} -163
            Q{l+167} -129 {l+92} -15 Q{l} 124 {l} 330 Z'''
    paired('()',r+blend(31,28),path)

    # Square brackets have rounded outer shoulders and square inner returns.
    l = blend(61,44)
    r = l+blend(249,326)
    mid = l+blend(117,184)
    rad = blend(145,166)
    cut = blend(93,143)
    path=f'''M{l} {rad-164} V{824-rad} Q{l} 824 {l+rad} 824
            H{r-14} Q{r} 824 {r} 810 V{838-cut} Q{r} {824-cut} {r-14} {824-cut}
            H{mid} V{cut-164} H{r-14} Q{r} {cut-164} {r} {cut-178}
            V-150 Q{r} -164 {r-14} -164 H{l+rad} Q{l} -164 {l} {rad-164} Z'''
    paired('[]',r+blend(30,26),path)

    # A short flat tongue and two inward curves at the waist of the brace.
    l = blend(27,20)
    a = l+blend(84,118)
    b = a+blend(117,182)
    r = l+blend(334,435)
    cut = blend(94,143)
    half = blend(47,73)
    nose = b-blend(68,96)
    rounded = blend(148,185)
    path=f'''M{l} {338-half} V{322+half} Q{l} {330+half} {l+8} {330+half} H{a}
            V{824-rounded} Q{a} 824 {a+rounded} 824 H{r-12} Q{r} 824 {r} 812
            V{836-cut} Q{r} {824-cut} {r-12} {824-cut} H{b} V{blend(466,492)}
            Q{b} 351 {nose} 330 Q{b} 309 {b} {blend(194,168)}
            V{cut-164} H{r-12} Q{r} {cut-164} {r} {cut-176} V-152
            Q{r} -164 {r-12} -164 H{a+rounded} Q{a} -164 {a} {rounded-164}
            V{330-half} H{l+8} Q{l} {330-half} {l} {338-half} Z'''
    paired('{}',r+blend(37,27),path)

    # Soft outer corners on comparison operators, with a precise inner apex.
    dx=blend(460,500)
    tip=blend(59,93)
    dy=blend(210,254)
    inside=blend(154,200)
    neck=blend(97,86)
    r=dx+52
    path=f'''M52 330 Q52 {330+tip} 116 {350+tip} L{r-13} {330+dy-5}
      Q{r} {330+dy} {r} {330+dy-15} V{330+neck+12} Q{r} {330+neck} {r-12} {330+neck-3}
      L{52+inside} 330 L{r-12} {330-neck+3} Q{r} {330-neck} {r} {330-neck-12}
      V{330-dy+15} Q{r} {330-dy} {r-13} {330-dy+5} L116 {310-tip} Q52 {330-tip} 52 330 Z'''
    for i,ch in enumerate('<>'):
        put(ch,r+52,path,offset=(5 if it else 0)+(-3 if i==0 else 3),
            vertical=blend(5,-2),turn=bool(i))

    # Only the uprights of the number sign lean. The bar ends stay perpendicular.
    span=blend(608,668)
    stem=blend(121,179)
    lean=blend(207,181)/1000
    base=blend(138,140)
    x0=blend(316,351)
    y0=blend(194,179)
    y1=y0+blend(114,152)
    y2=746-y1
    y3=746-y0
    a=lambda y: x0-base-stem*.5+(y-373)*lean
    b=lambda y: a(y)+stem
    c=lambda y: x0+base-stem*.5+(y-373)*lean
    e=lambda y: c(y)+stem
    # Space the two sloping strokes independently of the ends of the horizontals.
    left=x0-span/2
    right=x0+span/2
    stagger=blend(15,26)
    l0,l1=left-stagger,left+stagger
    r0,r1=right-stagger,right+stagger
    grid=f'''M{a(0)+11} 0 Q{a(0)} 0 {a(12)} 12 L{a(y0)} {y0} H{l0+12}
        Q{l0} {y0} {l0} {y0+12} V{y1-12} Q{l0} {y1} {l0+12} {y1}
        H{a(y1)} L{a(y2)} {y2} H{l1+12} Q{l1} {y2} {l1} {y2+12}
        V{y3-12} Q{l1} {y3} {l1+12} {y3} H{a(y3)} L{a(734)} 734
        Q{a(746)} 746 {a(746)+12} 746 H{b(746)-12} Q{b(746)} 746 {b(734)} 734
        L{b(y3)} {y3} H{c(y3)} L{c(734)} 734 Q{c(746)} 746 {c(746)+12} 746
        H{e(746)-12} Q{e(746)} 746 {e(734)} 734 L{e(y3)} {y3} H{r1-12}
        Q{r1} {y3} {r1} {y3-12} V{y2+12} Q{r1} {y2} {r1-12} {y2}
        H{e(y2)} L{e(y1)} {y1} H{r0-12} Q{r0} {y1} {r0} {y1-12}
        V{y0+12} Q{r0} {y0} {r0-12} {y0} H{e(y0)} L{e(12)} 12
        Q{e(0)} 0 {e(0)-12} 0 H{c(0)+12} Q{c(0)} 0 {c(12)} 12
        L{c(y0)} {y0} H{b(y0)} L{b(12)} 12 Q{b(0)} 0 {b(0)-12} 0 Z
        M{b(y1)} {y1} H{c(y1)} L{c(y2)} {y2} H{b(y2)} Z'''
    put('#',2*x0+80,grid,offset=46 if it else 40)
    # At sign. A round outer sweep, a continuous join on the right, and an
    # asymmetric counter keep the little a legible in the heavy weights.
    width=blend(937,1003)
    x=width/2
    l=blend(46,45)
    r=width-l
    top=blend(790,816)
    bot=blend(-185,-202)
    line=blend(112,154)
    edge=blend(102,140)
    left=blend(245,260)
    right=blend(674,727)
    low=blend(63,73)
    roof=blend(546,547)
    u=left+blend(120,186)
    v=right-blend(119,174)
    join=blend(164,211)
    tail=blend(652,666)
    def arc(x2,y2,cp1,cp2):
        # Split each sweep at the midpoint between its two tangent handles.
        u,v=cp1
        z,h=cp2
        return f'Q{u} {v} {(u+z)/2} {(v+h)/2} Q{z} {h} {x2} {y2}'
    at=f'''M{tail} {bot+48} Q{tail} {bot+35} {tail-18} {bot+31}
        Q{x+87} {bot} {x} {bot} {arc(l,299,(x-197,bot),(l,72))}
        {arc(x+9,top,(l,529),(x-187,top))}
        {arc(r,311,(x+201,top),(r,537))}
        V{join} Q{r} {low} {r-108} {low} H{v+112}
        Q{v+32} {low} {v+10} {low+66} Q{v-36} {low} {x-52} {low}
        {arc(left,289,(left+92,low),(left,low+96))}
        {arc(x+10,roof,(left,414),(x-113,roof))}
        Q{x+112} {roof} {right} {roof-36} V{low+edge} H{r-line} V312
        {arc(x+9,top-edge,(r-line,480),(x+145,top-edge))}
        {arc(l+line,296,(x-141,top-edge),(l+line,474))}
        {arc(x,bot+edge,(l+line,119),(x-142,bot+edge))}
        Q{x+75} {bot+edge} {tail-17} {bot+edge+33}
        Q{tail} {bot+edge+40} {tail} {bot+edge+22} Z
        M{v} {roof-edge-20} Q{u} {roof-edge+20} {u} 287
        Q{u} {low+edge+4} {x+2} {low+edge+4}
        Q{v} {low+edge+4} {v} 281 Z'''
    put('@',width,at,offset=2 if it else 0)
    if 'at.case' in gly:
        put('at.case',width,at,offset=2 if it else 0)

    # Euro with two broad bars separated by a narrow gap.
    width=blend(626,615)
    l=blend(118,109)
    r=width-blend(39,53)
    b=l+blend(155,229)
    thick=blend(104,127)
    e=blend(426,463)
    lo=blend(242,229)
    hi=blend(397,386)
    y1=lo+thick
    y3=hi+thick
    bar=blend(126,183)
    euro=f'''M{r} 37 Q{r} 27 {r-13} 22 Q{r-83} -6 {r-155} -6
        Q{l+72} -6 {l} {lo} H51 Q39 {lo} 39 {lo+12} V{y1-12} Q39 {y1} 51 {y1}
        H{l-13} V{hi} H51 Q39 {hi} 39 {hi+12} V{y3-12} Q39 {y3} 51 {y3} H{l}
        Q{l+67} 752 {r-154} 752 Q{r-71} 752 {r-12} 725 Q{r} 721 {r} 710
        V{721-bar} Q{r} {704-bar} {r-18} {712-bar}
        Q{r-71} {752-bar} {r-153} {752-bar} Q{b+44} {752-bar} {b} {y3}
        H{e-12} Q{e} {y3} {e} {y3-12} V{hi+12} Q{e} {hi} {e-12} {hi}
        H{b-17} V{y1} H{e-12} Q{e} {y1} {e} {y1-12}
        V{lo+12} Q{e} {lo} {e-12} {lo} H{b}
        Q{b+41} {bar-6} {r-151} {bar-6} Q{r-82} {bar-6} {r-18} {bar+26}
        Q{r} {bar+34} {r} {bar+14} Z'''
    put('€',width,euro,offset=10 if it else 4)
    if 'Euro.BRACKET.varAlt01' in gly:
        put('Euro.BRACKET.varAlt01',width,euro,offset=10 if it else 4)

    # A short crossbar above the rounded rectangular lower counter.
    width=blend(694,736)
    l=blend(39,27)
    a=l+blend(143,222)
    b=width-blend(145,119)
    c=b-blend(144,221)
    r=width-l
    y0=blend(326,309)
    y1=blend(446,456)
    foot=blend(127,174)
    roof=blend(624,571)
    tip=width-blend(212,210)
    rad=blend(157,213)
    amp=f'''M{b} {y0} V{rad} Q{b} 0 {b-rad} 0 H286
        Q{l} 0 {l} 211 Q{l} 340 {l+112} {blend(388,385)}
        Q{l+23} 442 {l+23} 545 Q{l+23} 752 333 752 Q413 752 {tip-10} 721
        Q{tip} 717 {tip} 706 V{roof-21} Q{tip} {roof-38} {tip-16} {roof-32}
        Q405 {roof} 326 {roof} Q{a+14} {roof} {a+14} {blend(535,507)}
        Q{a+14} {y1} 316 {y1} H{r-12} Q{r} {y1} {r} {y1-12}
        V{y0+12} Q{r} {y0} {r-12} {y0} Z
        M{c} {foot} V{y0} H{blend(281,305)} Q{a} {y0} {a} {blend(226,240)}
        Q{a} {foot} {blend(290,306)} {foot} Z'''
    put('&',width,amp,offset=7 if it else 0)

    # Percent with slightly squared oval bowls and rounded cuts on the slash.
    rad=blend(157,189)
    inner=blend(42,25)
    width=blend(757,912)-(blend(7,12) if it else 0)
    def oval(cx,cy,rx,ry,reverse=False):
        sx=-rx if reverse else rx
        pt=lambda u,v:f'{cx+sx*u} {cy+ry*v}'
        return f'''M{pt(0,-1)} Q{pt(-.51,-1)} {pt(-.76,-.72)}
          Q{pt(-1,-.46)} {pt(-1,0)} Q{pt(-1,.47)} {pt(-.76,.72)}
          Q{pt(-.5,1)} {pt(0,1)} Q{pt(.51,1)} {pt(.76,.72)}
          Q{pt(1,.46)} {pt(1,0)} Q{pt(1,-.47)} {pt(.76,-.72)}
          Q{pt(.5,-1)} {pt(0,-1)} Z '''
    dx=blend(32,27)
    x1=dx+rad-(4 if it else 0)
    x2=width-x1
    ry=blend(104,102)
    height=blend(190,207)
    spans=oval(x1,751-height,rad,height)+oval(x1,751-height,inner,ry,True)
    spans+=oval(x2,height-5,rad,height)+oval(x2,height-5,inner,ry,True)
    a=blend(78,109)- (4 if it else 0)
    b=a+blend(134,186)
    put('%',width,spans+f'''M{a+13} 0 Q{a-5} 0 {a+6} 16 L{width-b-4} 730
       Q{width-b+6} 746 {width-b+18} 746 H{width-a-13} Q{width-a+5} 746 {width-a-6} 730
       L{b+4} 16 Q{b-6} 0 {b-18} 0 Z''',offset=7 if it else 0)

    # G: a short vertical return and a firm horizontal bar over an open bowl.
    left=blend(32,23)
    right=blend(625,634)
    inner=left+blend(151,230)
    upper=blend(582,601)
    cap=blend(623,562)
    base=blend(123,181)
    floor=blend(140,184)
    cross=blend(419,435)
    ledge=blend(286,263)
    end=blend(338,324)
    post=blend(479,396)
    shoulder=blend(386,369)
    curve=blend(192,257)
    put('G',654,f'''M{right} {cross-13} V{curve}
      Q{right} {curve-86} {right-67} {(curve-92)/2}
      Q{right-134} -6 {shoulder} -6 Q{left+175} -6 {left+87.5} 92
      Q{left} 190 {left} 369 Q{left} 544 {left+94} 648
      Q{left+188} 752 407 752 Q515 752 {upper-12} 728
      Q{upper} 724 {upper} 711 V{cap-26} Q{upper} {cap-41} {upper-14} {cap-36}
      Q514 {cap} 410 {cap} Q{inner+blend(100,77)} {cap} {inner+blend(50,38.5)} {cap-blend(66,47)} Q{inner} {cap-blend(132,94)} {inner} 368
      Q{inner} {base+blend(103,88)} {inner+blend(45,28)} {base+blend(103,88)/2} Q{inner+blend(90,56)} {base} {blend(390,369)} {base}
      Q{post-blend(33,8)} {base} {post} {floor} V{ledge} H{end+12}
      Q{end} {ledge} {end} {ledge+12} V{cross-12}
      Q{end} {cross} {end+12} {cross} H{right-13} Q{right} {cross} {right} {cross-13} Z''',offset=6 if it else 0)

    # Lowercase w: rounded feet and a curved central shoulder.
    wd=blend(813,852)
    x=wd/2
    hh=blend(545,570)
    side=blend(33,16)
    arm=side+blend(142,222)
    valley=blend(260,285)
    cut=blend(199,335)
    crown=blend(73,98)
    apex=blend(327,263)
    foot=blend(253,252)
    bowl=blend(90,120)
    rise=blend(72,101)
    put('w',wd,f'''M{side+4} {hh-15} Q{side} {hh} {side+16} {hh} H{arm-12}
        Q{arm} {hh} {arm+3} {hh-12} L{valley} {cut} L{x-crown} {hh-61}
        Q{x-crown+15} {hh+2} {x} {hh+2} Q{x+crown-15} {hh+2} {x+crown} {hh-61}
        L{wd-valley} {cut} L{wd-arm-3} {hh-12} Q{wd-arm} {hh} {wd-arm+12} {hh}
        H{wd-side-16} Q{wd-side} {hh} {wd-side-4} {hh-15}
        L{wd-foot+bowl} {rise} Q{wd-foot+bowl-21} -6 {wd-foot} -6
        Q{wd-foot-bowl+21} -6 {wd-foot-bowl} {rise} L{x} {apex} L{foot+bowl} {rise}
        Q{foot+bowl-21} -6 {foot} -6 Q{foot-bowl+21} -6 {foot-bowl} {rise} Z''',offset=6 if it else 0)


def revise(f,w,it):
    gly=f['glyf']
    cmap=f.getBestCmap()
    metrics=f['hmtx']
    t={300:-.48,400:0,500:.165,600:.35,700:.54,800:.76,900:1}[w]
    def blend(a,b):return round(a+(b-a)*t)
    stem=blend(151,230)
    bar=blend(127,186)
    pad=blend(55,31)
    slant=.12 if it else 0
    def put(c,width,path,sx=1,sy=1,offset=0,flat=False):
        name=cmap[ord(c)] if len(c)==1 else c
        pen=TTGlyphPen(None)
        tr=(sx,0,0 if flat else sy*slant,sy,offset-slant*335,0)
        parse_path(path,TransformPen(pen,tr))
        gly[name]=pen.glyph()
        metrics[name]=(round(width),0)
    # Rounded continuous outside shoulders and straight tension lines inside.
    l=pad
    r=661-l
    a=l+stem-1
    b=r-stem+1
    v=blend(465,286)
    rad=blend(90,128)
    put('N',661,f'M{l} 0 V{747-rad} Q{l} 751 {l+rad} 751 Q{l+rad*1.6} 751 {l+rad*1.94} {747-rad*.66} L{b} {745-v} V746 H{r} V{rad} Q{r} -5 {r-rad} -5 Q{r-rad*1.6} -5 {r-rad*1.94} {rad*.66} L{a} {v} V0 Z')
    m=blend(842,793)
    centre=m/2
    radius=blend(90,130)
    top=blend(275,426)
    dip=blend(34,12)
    l=pad
    r=m-l
    edge=l+stem*.87
    put('M',m,f'''M{l} 0 V{744-radius} Q{l} 751 {l+radius} 751 Q{l+radius*1.68} 751 {l+2*radius} {750-radius*.76}
    L{centre} {top} L{r-2*radius} {750-radius*.76} Q{r-radius*1.68} 751 {r-radius} 751 Q{r} 751 {r} {744-radius}
    V0 H{m-edge} V{blend(493,295)} L{centre+radius*.72} {dip+radius*.62} Q{centre+radius*.5} {dip} {centre} {dip}
    Q{centre-radius*.5} {dip} {centre-radius*.72} {dip+radius*.62} L{edge} {blend(493,295)} V0 Z''')
    # The A and V share a bowed outer stroke.
    width=blend(705,665)
    x=width/2
    l=blend(46,27)
    r=width-l
    neck=blend(76,99)
    upper=blend(583,486)
    lower=blend(277,281)
    side=blend(125,75)
    put('A',width,f'''M{l} 0 Q{l+8} 416 {x-neck} 700 Q{x-neck*.55} 753 {x} 753 Q{x+neck*.55} 753 {x+neck} 700
    Q{r-8} 416 {r} 0 H{r-stem} L{r-stem-10} {lower-bar} H{l+stem+10} L{l+stem} 0 Z
    M{x-side} {lower} H{x+side} Q{x+side*.82} {upper-92} {x} {upper} Q{x-side*.82} {upper-92} {x-side} {lower} Z''')
    width=blend(687,658)
    x=width/2
    r=width-l
    apex=blend(175,256)
    vshape=f'M{l} 746 H{l+stem} Q{l+stem+3} {apex+218} {x} {apex} Q{r-stem-3} {apex+218} {r-stem} 746 H{r} Q{r-8} 358 {x+neck} 54 Q{x+neck*.58} -6 {x} -6 Q{x-neck*.58} -6 {x-neck} 54 Q{l+8} 358 {l} 746 Z'
    put('V',width,vshape)
    put('v',width*.92,vshape,blend(873,919)/1000,.754,offset=blend(17,0))
    # An open curve with a flat cut across the two ends of the arc.
    width=blend(613,565)
    l=blend(47,24)
    r=width-36
    bot=bar-5
    inner=l+stem
    cshape=f'''M{r} 33 Q{r-72} -6 {r-193} -6 Q{l} -6 {l} 365 Q{l} 752 {r-186} 752 Q{r-71} 752 {r} 720
    V{705-bar} Q{r-89} {752-bar} {r-159} {752-bar} Q{inner} {752-bar} {inner} 365 Q{inner} {bot} {r-159} {bot}
    Q{r-85} {bot} {r} {bot+45} Z'''
    put('C',width,cshape)
    for ch in ('E','F','L'):
        width={'E':550,'F':530,'L':501}[ch]
        l=pad
        r=width-22
        origin=l+stem
        mid=364 if ch=='E' else 311
        rad=blend(97,152)
        if ch=='L': d=f'M{l} {rad} V746 H{origin}'
        else: d=f'M{l} {rad} V{746-rad} Q{l} 746 {l+rad} 746 H{r} V{746-bar} H{origin} V{mid+bar*.45} H{r-36} V{mid-bar*.45} H{origin}'
        d+=f' V0 H{l} Z' if ch=='F' else f' V{bar} H{r} V0 H{l+rad} Q{l} 0 {l} {rad} Z'
        put(ch,width,d)
    # Oval bowls with tapered counters.
    for ch,width,h in [('O',blend(695,656),373),('o',blend(613,615),blend(271,283)),('0',blend(618,596),373)]:
        x=width/2
        minor=x-blend(44,23)
        ri=minor-stem*(1.015 if ch=='0' else .965 if ch=='o' else .975)
        half=h-bar*(.79 if ch=='o' else .945)
        if ch=='0': counter=ring(x,h,ri,half+3,True)
        else: counter=f'M{x} {h-half} Q{x+ri} {h-half*.77} {x+ri} {h} Q{x+ri} {h+half*.77} {x} {h+half} Q{x-ri} {h+half*.77} {x-ri} {h} Q{x-ri} {h-half*.77} {x} {h-half} Z'
        put(ch,width,ring(x,h,minor,h+6)+counter)
    width=blend(681,667)
    l=pad
    r=width-l
    put('U',width,f'M{l} 746 H{l+stem} V301 Q{l+stem} {bar+10} {width/2} {bar-15} Q{r-stem} {bar+10} {r-stem} 301 V746 H{r} V290 Q{r} -6 {width/2} -6 Q{l} -6 {l} 290 Z')
    put('J',402,f'M26 0 V{bar} H81 Q{362-stem} {bar} {362-stem} {bar+62} V746 H362 V225 Q362 0 142 0 Z')
    l=pad
    flank=l+stem
    mid=blend(227,224)
    for ch in ('P','R','D'):
        width={'P':blend(610,642),'R':633,'D':653}[ch]
        r=width-33
        end=0 if ch=='D' else blend(201,173) if ch=='P' else mid
        h=(746+end)/2
        height=(746-end)/2-bar*.8
        side=r-stem*(.986 if ch=='P' else .92)
        leg=f'L{width-4} 0 H{width-stem-30} L{flank} {end+blend(47,15)} V0' if ch=='R' else (f'H{flank} V0' if ch=='P' else '')
        attach=width-blend(212,177) if ch=='R' else 296
        put(ch,width,f'M{l} 0 V620 Q{l} 746 {l+126} 746 H298 Q{r} 746 {r} {h} Q{r} {end+23} {attach} {end} {leg} Z M{flank} {h-height} Q{side} {h-height} {side} {h} Q{side} {h+height} {flank} {h+height} Z')
    # Tighter, curved, diagonally weighted S.
    mid=blend(262,269)
    l=blend(55,29)
    r=2*mid-l
    rise=blend(138,191)
    reach=stem*.89
    shape=f'''M{l} 32 V{rise+49} Q{l+99} {rise-10} {mid} {rise-10} Q{r-reach} {rise-10} {r-reach} {rise+46}
    Q{r-reach} {rise+89} {mid-33} {blend(318,294)} Q{l} 406 {l} 525 Q{l} 752 {mid+30} 752 Q{r-83} 752 {r-4} 718
    V{712-rise} Q{r-122} {756-rise} {mid} {756-rise} Q{l+reach} {756-rise} {l+reach} {700-rise}
    Q{l+reach} {660-rise} {mid+39} {blend(431,448)} Q{r} 336 {r} 218 Q{r} -6 {mid-26} -6 Q{l+75} -6 {l} 32 Z'''
    put('S',mid*2,shape)

    # Balanced verticals and the upper lobe of B.
    side=blend(52,37)
    a=side+stem
    put('I',side*2+stem,f'M{side} 0 V746 H{a} V0 Z')
    put('B',619,f'''M{pad} 0 V616 Q{pad} 746 {pad+134} 746 H323 Q574 746 574 543 Q574 438 478 393
        Q598 349 598 221 Q598 0 322 0 Z
        M{pad+stem} {blend(427,440)} H310 Q{574-stem*.86} {blend(427,440)} {574-stem*.86} 521 Q{574-stem*.86} {746-bar*.87} 310 {746-bar*.87} H{pad+stem} Z
        M{pad+stem} {bar*.88} H318 Q{598-stem*.88} {bar*.88} {598-stem*.88} 224 Q{598-stem*.88} {blend(312,312)} 318 {blend(312,312)} H{pad+stem} Z''')
    # Lowercase construction with an arched roof, asymmetric terminals and shorter tails.
    h=blend(550,568)
    width=blend(586,628)
    l=blend(48,23)
    r=width-pad
    a=l+stem
    b=r-stem
    c=width/2
    low=blend(125,179)
    high=h-low
    # Lowercase s is drawn at x height, independent of the capital.
    sw=blend(450,468)
    left=blend(46,26)
    right=sw-left
    mid=sw*.5
    rim=blend(109,155)
    shoulder=blend(137,199)
    inner=right-shoulder
    up=left+shoulder
    # Quadratic control points share a tangent through the shoulder and spine.
    lo=blend(305,316)
    hi=h-lo
    put('s',sw,f'''M{left} 35 V{rim+39}
    Q{left+74} {rim-1} {mid-16} {rim-1}
    Q{inner} {rim-1} {inner} {rim+28}
    Q{inner} {rim+51} {(inner+mid-29)/2} {(rim+51+blend(201,215))/2}
    Q{mid-29} {blend(201,215)} {(mid-29+left)/2} {(blend(201,215)+lo)/2}
    Q{left} {lo} {left} {h-180}
    Q{left} {h+6} {mid+24} {h+6}
    Q{right-63} {h+6} {right} {h-27}
    V{h-rim-29}
    Q{right-72} {h-rim+5} {mid+16} {h-rim+5}
    Q{up} {h-rim+5} {up} {h-rim-21}
    Q{up} {h-rim-44} {(up+mid+29)/2} {h-(rim+44+blend(198,213))/2}
    Q{mid+29} {h-blend(198,213)} {(mid+29+right)/2} {(h-blend(198,213)+hi)/2}
    Q{right} {hi} {right} 180
    Q{right} -6 {mid-25} -6
    Q{left+69} -6 {left} 35 Z''')
    for ch in ['a','g','q']:
        bottom=0 if ch!='g' else 55
        d=f'M{b} {bottom+58} Q{b-44} {bottom-6} {c-73} {bottom-6} Q{l} {bottom-6} {l} {h*.45} Q{l} {h+5} {c+46} {h+5} Q{r-93} {h+5} {r} {h-34}'
        if ch=='g':
            d+=f' V44 Q{r} -168 {b-12} -168 H96 V-17 H{b} Z'
        else:
            d+=f' V{-166 if ch=="q" else 0} H{b} Z'
        d+=f'M{b} {high} Q{a} {high+19} {a} {h*.48} Q{a} {low+bottom*.54} {c+5} {low+bottom*.54} Q{b} {low+bottom*.54} {b} {h*.48} Z'
        put(ch,width,d)
    put('e',width-27,f'''M{a-11} {h*.39} Q{a+5} {low-28} {c+70} {low-28} Q{r-101} {low-28} {r-51} {low+9}
        V28 Q{r-123} -6 {c+35} -6 Q{l} -6 {l} {h*.48} Q{l} {h+5} {c+2} {h+5}
        Q{r} {h+5} {r} {h*.51} V{h*.39} Z
        M{a-12} {h*.58} H{b+20} Q{b+20} {h-low*.78} {c+7} {h-low*.78} Q{a+8} {h-low*.78} {a-12} {h*.58} Z''')
    put('n',width,f'M{pad} 0 V{h-37} Q{c-93} {h+5} {c+25} {h+5} Q{r} {h+5} {r} {h-213} V0 H{b} V{high-62} Q{b} {high+8} {c+3} {high+8} L{pad+stem} {high-5} V0 Z')
    put('r',blend(375,426),f'M{pad} 0 V{h-182} Q{pad} {h} {pad+178} {h} H{blend(356,403)} V{high} H{pad+stem} V0 Z')
    put('t',blend(406,429),f'M91 {high} H15 V{h} H91 V706 H{91+stem} V{h} H414 V{high} H{91+stem} V{low} H395 V0 H237 Q91 0 91 155 Z')
    for ch in ['i','j']:
        x=stem/2+pad
        path=f'M{pad} 0 V{h} H{pad+stem}'
        path+=f' V22 Q{pad+stem} -163 {x-41} -163 H-50 V-18 H{pad} Z' if ch=='j' else ' V0 Z'
        pen=TTGlyphPen(None)
        parse_path(path,TransformPen(pen,(1,0,slant,1,-slant*335,0)))
        parse_path(ring(x+slant*380,blend(704,720),stem*.53),pen)
        gly[ch]=pen.glyph()
        metrics[ch]=(int(x*2+9),0)
    for name in ['uni0308.case','dieresis']:
        g=gly[name]
        x=(g.xMax+g.xMin)/2
        y=(g.yMax+g.yMin)/2
        y-=blend(9,8) if name=='dieresis' else 0
        rad=blend(75,97)
        pen=TTGlyphPen(None)
        parse_path(ring(x-rad-20,y,rad)+ring(x+rad+20,y,rad),pen)
        gly[name]=pen.glyph()
    radius=blend(86,131)
    put('.',2*radius+56,ring(radius+28+slant*119,radius-6,radius),flat=True)
    put('!',324,f'M162 {2*radius+20} Q{blend(129,109)} {2*radius+20} {blend(72,34)} 552 Q{blend(25,-12)} 752 162 752 Q{blend(299,336)} 752 {blend(252,290)} 552 Q{blend(195,215)} {2*radius+20} 162 {2*radius+20} Z'+ring(162,radius-6,radius*.995),offset=10 if it else 0)
    # Bend the forks of Y and W, soften Z's diagonal transitions.
    l=blend(41,21)
    right=646-l
    x=323
    join=blend(264,304)
    ytop=f'M{l} 746 H{l+stem} Q{l+stem} 587 {x} {join+105} Q{right-stem} 587 {right-stem} 746 H{right} Q{right} 519 {x+stem/2} {join}'
    put('Y',646,ytop+f' V0 H{x-stem/2} V{join} Q{l} 519 {l} 746 Z')
    center=blend(461,445)
    outWidth=2*center
    shoulder=blend(96,118)
    base=blend(230,228)
    waist=blend(490,492)
    inner=blend(233,237)
    depth=blend(264,354)
    half=blend(77,102)
    ws=f'''M{l} 746 H{l+stem} L{center-inner+28} {depth} L{center-half} {waist+150}
    Q{center-half*.7} {waist+228} {center} {waist+228} Q{center+half*.7} {waist+228} {center+half} {waist+150}
    L{center+inner-28} {depth} L{outWidth-l-stem} 746 H{outWidth-l}
    L{outWidth-base+shoulder} 89 Q{outWidth-base+shoulder*.81} -6 {outWidth-base} -6
    Q{outWidth-base-shoulder*.8} -6 {outWidth-base-shoulder} 82 L{center} {blend(457,344)}
    L{base+shoulder} 82 Q{base+shoulder*.8} -6 {base} -6 Q{base-shoulder*.81} -6 {base-shoulder} 89 Z'''
    put('W',outWidth,ws)
    lip=blend(105,135)
    zs=f'''M46 746 H{581-lip} Q590 746 590 {746-lip} Q590 {696-lip} 544 {638-lip}
    L{blend(239,302)} {bar} H589 V0 H{lip+27} Q27 0 27 {lip} Q27 {lip+48} 70 {lip+101}
    L{blend(380,316)} {746-bar} H46 Z'''
    put('Z',622,zs)
    # A rounded exit on Q instead of a descender.
    x=333
    ix=blend(141,80)
    extent=blend(257,189)
    put('Q',676,f'''M340 0 Q{pad} 0 {pad} 364 Q{pad} 752 333 752 Q{666-pad} 752 {666-pad} 377
        Q{666-pad} 246 {blend(511,548)} {bar} H648 V0 Z M333 {373-extent} Q{333+ix} {373-extent*.78} {333+ix} 373
        Q{333+ix} {373+extent*.78} 333 {373+extent} Q{333-ix} {373+extent*.78} {333-ix} 373 Q{333-ix} {373-extent*.78} 333 {373-extent} Z''')
    # Match the shoulders of n, m and h with the rounded bowl system.
    width=blend(572,615)
    r=width-pad
    a=pad+stem
    b=r-stem
    l=blend(42,22)
    c=width/2
    put('u',width,f'M{pad} {h} H{a} V{low+60} Q{a} {low} {c} {low} Q{b} {low} {b} {low+85} V{h} H{r} V0 H{b} V63 Q{c+6} -6 {c-64} -6 Q{pad} -6 {pad} 192 Z')
    put('h',width,f'M{pad} 0 V746 H{a} V{h-21} Q{c+17} {h+4} {c+60} {h+4} Q{r} {h+4} {r} {h-205} V0 H{b} V{high-56} Q{b} {high+10} {c} {high+10} L{a} {high-4} V0 Z')
    mw=blend(880,950)
    center=mw/2
    ma=center-stem*.48
    mb=center+stem*.48
    mc=mw-pad
    md=mc-stem
    put('m',mw,f'''M{pad} 0 V{h-42} Q155 {h+6} {center-117} {h+6} Q{center-45} {h+6} {center+10} {h-32}
        Q{center+84} {h+6} {center+176} {h+6} Q{mc} {h+6} {mc} {h-213} V0 H{md} V{high-59}
        Q{md} {high+6} {mb+35} {high+6} L{mb} {high-6} V0 H{ma} V{high-61} Q{ma} {high+5} {a+40} {high+5} L{a} {high-6} V0 Z''')
    put('b',width,f'M{pad} 32 V746 H{a} V{h-22} Q{c+30} {h+4} {c+57} {h+4} Q{width-l} {h+4} {width-l} {h*.53} Q{width-l} -5 {c-35} -5 Q{pad+89} -5 {pad} 32 Z M{a} {low} Q{width-l-stem} {low-28} {width-l-stem} {h*.52} Q{width-l-stem} {high+10} {c+12} {high+10} Q{a} {high+10} {a} {high-60} Z')
    put('d',width,f'M{b} 0 V53 Q{b-42} -6 {c-54} -6 Q{l} -6 {l} {h*.49} Q{l} {h+7} {c+15} {h+7} Q{b-31} {h+7} {b} {h-27} V746 H{r} V0 Z M{b} {high} Q{l+stem} {high+26} {l+stem} {h*.48} Q{l+stem} {low-7} {c-7} {low-7} Q{b} {low-7} {b} {h*.48} Z')
    put('p',width,f'M{pad} -176 V{h-36} Q124 {h+5} {c+33} {h+5} Q{width-l} {h+5} {width-l} {h*.53} Q{width-l} -5 {c+60} -5 Q{c} -5 {a} 47 V-176 Z M{a} {h*.5} Q{a} {low} {c+6} {low} Q{width-l-stem} {low} {width-l-stem} {h*.52} Q{width-l-stem} {high+22} {a} {high} Z')
    # True round stop and a curved question mark with the same punctuation unit.
    qr=radius*.94
    put('?',blend(475,509),f'M45 691 Q137 752 266 752 Q469 752 469 579 Q469 488 361 416 Q{241+qr*.66} 370 {241+qr*.66} {radius*2+42} H{241-qr*.72} V{radius*2+80} Q{241-qr*.72} 420 233 479 Q{blend(324,282)} 542 {blend(324,282)} 564 Q{blend(324,282)} {747-bar} 214 {747-bar} Q139 {747-bar} 45 {690-bar} Z'+ring(229,qr-4,qr),offset=blend(-26,5))
    put(',',radius*2+57,f'M26 {radius} Q26 {radius*2} {radius+27} {radius*2} Q{radius*2+27} {radius*2} {radius*2+27} {radius} Q{radius*2+27} 25 {radius*.68} -132 L41 -102 L{radius*.77} 1 Q26 33 26 {radius} Z')
    for ch in '689':
        n=cmap[ord(ch)]
        g=gly[n]
        ratio=.92-.015*t
        if not g.isComposite():
            for j,(xx,yy) in enumerate(g.coordinates):
                g.coordinates[j]=(round(xx*ratio),yy)
        metrics[n]=(round(metrics[n][0]*ratio),0)
    # Upright joins and diagonals use a compact two-part junction.
    for ch,ht,wd in [('K',746,blend(670,660)),('k',h,blend(553,594))]:
        l=pad
        r=wd-blend(30,12)
        a=l+stem
        hub=ht*.49
        reach=blend(72,103)
        joint=wd*.60+blend(-18,37)
        put(ch,wd,f'M{l} 0 V746 H{a} V{hub+reach} L{r-stem*1.11} {ht} H{r} L{joint} {hub+6} L{r+4} 0 H{r-stem*1.13} L{a} {hub-reach} V0 Z')
    for ch,ht,wd in [('X',746,blend(674,671)),('x',h,blend(536,598))]:
        x=wd*.5
        l=blend(34,12)
        r=wd-l
        half=stem*.646
        inset=blend(343,249)/1000 if ch=="X" else blend(327,239)/1000
        d=stem*(1.025 if ch=="X" else .974)
        put(ch,wd,f'M{l} 0 L{x-half} {ht*.5} L{l+8} {ht} H{l+d} L{x} {ht*(1-inset)} L{r-d} {ht} H{r-8} L{x+half} {ht*.50} L{r} 0 H{r-d} L{x} {ht*inset} L{l+d} 0 Z')
    # The upper and lower lobes of sharp s return separately into the open space.
    l=pad
    a=l+stem*.945
    wd=blend(617,657)
    r=wd-l
    b=blend(110,157)
    put('ß',wd,f'''M{l} 0 V490 Q{l} 751 {wd*.47} 751 Q{r-23} 751 {r-23} 550
        Q{r-23} 441 {r-125} 394 Q{r} 346 {r} 210 Q{r} -4 {wd*.55} -4 H{a+49} V{b}
        H{wd*.53} Q{r-stem*.94} {b} {r-stem*.94} 225 Q{r-stem*.94} {blend(333,300)} {a+54} {blend(332,301)}
        V{blend(437,443)} Q{r-stem*.97} 450 {r-stem*.97} 526 Q{r-stem*.97} {746-b} {wd*.48} {746-b}
        Q{a} {746-b} {a} 495 V0 Z''')
    # Proportional figures. Round counters, optical overhangs and compact flags.
    one=blend(410,438)
    l=blend(34,23)
    r=one-l
    a=r-stem*.89
    put('1',one,f'M{a} 0 V{blend(576,503)} L{l+49} {blend(520,465)} L{l} {blend(651,640)} L{a+15} 733 Q{a+48} 752 {r-69} 752 Q{r} 752 {r} 679 V0 Z',offset=blend(-41,-14))
    wd=blend(532,548)
    l=blend(44,23)
    r=wd-l
    k=stem*.91
    b=bar*.94
    put('2',wd,f'''M{l} 87 Q{l} 186 {l+99} 286 L{r-k-42} {blend(443,432)}
        Q{r-k} 493 {r-k} 532 Q{r-k} {750-b} 224 {750-b}
        Q142 {750-b} {l+3} {702-b} V700 Q138 752 263 752 Q{r} 752 {r} 534
        Q{r} 406 {r-106} 311 L{blend(216,288)} {b} H{r} V0 H{l+74} Q{l} 0 {l} 87 Z''',offset=blend(-21,-6))
    put('3',wd,f'''M{l} 33 V{b+47} Q129 {b-3} 226 {b-3} Q{r-k} {b-3} {r-k} 236 Q{r-k} {blend(320,304)} 224 {blend(320,304)}
        H157 V{blend(424,449)} H219 Q{r-k-11} {blend(424,449)} {r-k-11} 518 Q{r-k-11} {752-b} 223 {752-b}
        Q149 {752-b} {l+17} {711-b} V717 Q133 752 249 752 Q{r-13} 752 {r-13} 553 Q{r-13} 439 {r-112} 394
        Q{r} 347 {r} 217 Q{r} -6 244 -6 Q126 -6 {l} 33 Z''',offset=blend(-20,-8))
    wd=blend(565,616)
    r=wd-22
    a=r-56-stem*.935
    put('4',wd,f'M{a} 0 V{blend(151,133)} H112 Q22 {blend(151,133)} 22 218 Q22 264 64 342 L{blend(271,266)} 746 H{blend(433,484)} L{blend(181,239)} {blend(151,133)+b} H{a} V{blend(439,410)} H{r-56} V{blend(151,133)+b} H{r} V{blend(151,133)} H{r-56} V0 Z')
    wd=blend(515,510)
    r=wd-l
    put('5',wd,f'''M{l} 31 V{b+49} Q135 {b-5} 237 {b-5} Q{r-k} {b-5} {r-k} 241 Q{r-k} {blend(333,300)} 210 {blend(333,300)}
        H{l+7} V628 Q{l+7} 746 {l+115} 746 H{r-15} V{746-b} H{l+k} V{blend(489,477)}
        Q{r} 465 {r} 253 Q{r} -6 243 -6 Q110 -6 {l} 31 Z''')
    wd=blend(498,532)
    r=wd-24
    put('7',wd,f'M45 0 L{r-blend(163,210)} {746-b} H25 V746 H{r-95} Q{r} 746 {r} 653 Q{r} 604 {r-38} 533 L{45+stem} 0 Z')
    # Reuse the proportional digits for tabular figures and centre them on a shared advance.
    from copy import deepcopy
    for ch in '0123456789':
        name=cmap[ord(ch)]
        dest=name+'.tf'
        if dest in gly:
            glyph=deepcopy(gly[name])
            tw=metrics[dest][0]
            glyph.coordinates.translate((round((tw-metrics[name][0])/2),0))
            gly[dest]=glyph
    # Round stops for punctuation throughout.
    pr=radius*.99
    dot=pr+18
    line=2*dot
    stop=lambda x,y:ring(x+slant*y,y,pr)
    put(':',line,stop(dot,pr)+stop(dot,blend(531,573)-pr),flat=True)
    put('·',line,stop(dot,337),flat=True)
    put('…',line*3,stop(dot,pr)+stop(dot+line,pr)+stop(dot+line*2,pr),flat=True)
    semi=TTGlyphPen(None)
    parse_path(stop(dot-slant*335,blend(531,573)-pr),semi)
    gly['comma'].draw(semi,gly)
    gly['semicolon']=semi.glyph()
    metrics['semicolon']=metrics['comma']
    # Independent lowercase forks designed at x height, including the descender.
    hh=blend(545,570)
    yl=blend(43,25)
    sw=blend(563,609)
    x=sw/2
    ys=stem*.975
    tail=blend(-181,-169)
    split=blend(207,234)
    put('y',sw,f'''M{yl} {hh} H{yl+ys} Q{yl+ys} {hh-135} {x} {split}
       Q{sw-yl-ys} {hh-135} {sw-yl-ys} {hh} H{sw-yl}
       Q{sw-yl} {blend(345,304)} {x+ys*.46} {blend(83,73)}
       L{blend(238,286)} {tail} H{blend(64,39)} L{blend(207,187)} {blend(58,62)}
       Q{yl} {blend(288,267)} {yl} {hh} Z''')
    # Broad, round inner arc and short terminals for the small c.
    l=blend(41,24)
    wd=blend(485,481)
    r=wd-blend(33,22)
    center=blend(307,308)
    inner=l+stem*.967
    cut=blend(120,169)
    put('c',wd,f'''M{r} 23 Q{r-51} -6 {center} -6 Q{l} -6 {l} {hh*.49}
        Q{l} {hh+7} {center+9} {hh+7} Q{r-49} {hh+7} {r} {hh-18}
        V{hh-cut-27} Q{r-60} {hh-cut} {center+35} {hh-cut}
        Q{inner} {hh-cut} {inner} {hh*.5} Q{inner} {cut-2} {center+34} {cut-2}
        Q{r-42} {cut-2} {r} {cut+28} Z''',offset=blend(0,8))
    # Lower-case z has the same horizontal stroke strength as e.
    lip=blend(77,108)
    wd=blend(500,513)
    l=blend(36,24)
    r=wd-l
    b=blend(117,170)
    put('z',wd,f'''M{l+5} {hh} H{r-lip} Q{r} {hh} {r} {hh-lip}
      Q{r} {hh-lip-37} {r-43} {hh-lip-77} L{blend(218,267)} {b} H{r} V0 H{l+lip}
      Q{l} 0 {l} {lip} Q{l} {lip+32} {l+40} {lip+77} L{blend(291,253)} {hh-b} H{l+5} Z''')
    # A thinner, lower crossbar clears the hook, including when set in fi and ff.
    a=blend(87,93)
    b=a+stem
    low=blend(421,347)
    high=blend(546,517)
    r=blend(380,427)
    put('f',r+16,f'''M{a} 0 V{low} H12 V{high} H{a} V582 Q{a} 746 {a+176} 746 H{r}
        V{746-bar*.965} H{b+32} Q{b} {746-bar*.965} {b} {746-bar*.965-31} V{high}
        H{r-9} V{low} H{b} V0 Z''')
    # A full lower bowl with a broad return for capital sharp s.
    l=pad
    a=l+stem*.982
    width=blend(765,795)
    r=width-blend(45,31)
    upper=746-blend(119,185)
    foot=blend(123,187)
    put('ẞ',width,f'''M{l} 0 V623 Q{l} 746 {l+126} 746 H{r-78}
        V{upper} H{r-103} Q{r-blend(181,208)} {upper} {r-blend(181,208)} {upper-49}
        Q{r-blend(181,208)} {upper-76} {r-145} {blend(467,453)}
        Q{r} {blend(384,375)} {r} 222 Q{r} -6 {blend(452,437)} -6
        Q{a+103} -6 {a+48} 23 V{foot+40} Q{a+119} {foot-9} 438 {foot-9}
        Q{r-stem} {foot-9} {r-stem} {foot+47}
        Q{r-stem} {blend(248,278)} {blend(423,424)} {blend(319,323)}
        Q{a+57} {blend(392,397)} {a+57} {blend(512,475)}
        Q{a+57} {upper-40} {a+109} {upper} H{a} V0 Z''')
    # Round quote heads with a bent tip. Rotate the whole form for high opening marks.
    q=blend(76,101)
    space=blend(178,226)
    rise=blend(97,112)
    def quote(cx,cy,flip):
        sign=-1 if flip else 1
        pt=lambda u,v:f'{cx+sign*u} {cy+sign*v}'
        return f'''M{pt(-q,0)} Q{pt(-q,q)} {pt(0,q)} Q{pt(q,q)} {pt(q,0)}
        Q{pt(q,-q*.56)} {pt(q*.54,-q*1.05)} L{pt(-q*.42,-q-rise+6)}
        Q{pt(-q*.59,-q-rise-6)} {pt(-q*.78,-q-rise+13)}
        Q{pt(-q*.92,-q-rise+24)} {pt(-q*.77,-q-rise+45)}
        L{pt(-q*.36,-q*.89)} Q{pt(-q,-q*.57)} {pt(-q,0)} Z '''
    for ch,num,cy,flip in [('„',2,q-4,False),('‚',1,q-4,False),('“',2,blend(501,475),True),('”',2,747-q,False)]:
        wid=2*q+66+(num-1)*space
        put(ch,wid,''.join(quote(q+33+i*space,cy,flip) for i in range(num)),offset=9 if it else 0)
    def drop(cx,cy,flip):
        sign=-1 if flip else 1
        pt=lambda u,v:f'{cx+sign*u} {cy+sign*v}'
        r=q*1.05
        ht=blend(295,343)
        return f'''M{pt(-r,0)} Q{pt(-r,r)} {pt(0,r)} Q{pt(r,r)} {pt(r,0)}
        Q{pt(r,-r*.66)} {pt(r*.30,r-ht+24)} Q{pt(0,r-ht-23)} {pt(-r*.30,r-ht+24)}
        Q{pt(-r,-r*.66)} {pt(-r,0)} Z '''
    for ch,n,flip in [('‘',1,True),('’',1,False),('"',2,False),("'",1,False)]:
        numspace=space*1.025
        wid=2*q+78+(n-1)*numspace
        put(ch,wid,''.join(drop(q+39+i*numspace,blend(478,456) if flip else 747-q,flip) for i in range(n)),offset=8 if it else 0)
    # Short rounded chevrons. Rotation preserves contour direction.
    step=blend(207,271)
    dy=blend(207,252)
    dx=blend(236,319)
    for ch,num,flip in [('«',2,False),('»',2,True),('‹',1,False),('›',1,True)]:
        path=''
        for i in range(num):
            sig=-1 if flip else 1
            base=42+i*step+(dx if flip else 0)
            pt=lambda u,v:f'{base+sig*u} {(299 if it and flip else 333)+sig*v}'
            path+=f'''M{pt(0,0)} Q{pt(0,dy*.28)} {pt(48,dy*.42)}
             L{pt(dx-39,dy-8)} Q{pt(dx-14,dy+7)} {pt(dx,dy-13)}
             Q{pt(dx+10,dy-32)} {pt(dx-4,dy-50)}
             L{pt(blend(126,202),0)} L{pt(dx-4,-dy+50)}
             Q{pt(dx+10,-dy+32)} {pt(dx,-dy+13)}
             Q{pt(dx-14,-dy-7)} {pt(dx-39,-dy+8)}
             L{pt(48,-dy*.42)} Q{pt(0,-dy*.28)} {pt(0,0)} Z '''
        put(ch,dx+84+(num-1)*step,path)
    # A five-lobed asterisk with curved terminals.
    outer=blend(277,311)
    seed=blend(23,31)
    side=blend(76,102)
    path=''
    for i in range(5):
        angle=i*2*pi/5
        pt=lambda u,v:f'{outer+37+u*cos(angle)+v*sin(angle)} {742-outer+v*cos(angle)-u*sin(angle)}'
        if i==0:
            start=pt(-seed*sin(pi/5),seed*cos(pi/5))
            path='M'+start
        end=start if i==4 else pt(seed*sin(pi/5),seed*cos(pi/5))
        path+=f''' Q{pt(-side,outer*.50)} {pt(-side,outer-side)}
          Q{pt(-side,outer)} {pt(0,outer)} Q{pt(side,outer)} {pt(side,outer-side)}
          Q{pt(side,outer*.50)} {end} '''
    put('*',2*outer+74,path+'Z',offset=7 if it else 0)
    # Distinct text dashes, unbiased to the drawing of a mathematical minus.
    for ch,length,th in [('-',blend(266,294),blend(120,164)),('–',blend(461,488),blend(106,138)),('—',blend(567,607),blend(106,138))]:
        put(ch,length+102,f'M51 {333-th/2} V{333+th/2} H{51+length} V{333-th/2} Z')
    thick=blend(131,188)
    end=blend(518,585)
    put('/',end+30,f'M15 0 L{end-thick} 746 H{end} L{thick+15} 0 Z')
    put(chr(92),end+30,f'M15 746 H{thick+15} L{end} 0 H{end-thick} Z')
    special_forms(f,w,it)
    # Slightly longer diagonal arrows with a lighter, more open head.
    for ch,rot in ARROWS.items():
        a=rot*pi/4+((.077 if not it else -.016) if rot==1 else 0)
        stroke=blend(30,34)
        pts=[(-408,-stroke),(-408,stroke),(386-2.42*stroke,stroke),
             (169-.71*stroke,217-.71*stroke),(169+.71*stroke,217+.71*stroke),
             (386+1.42*stroke,0),(169+.71*stroke,-217-.71*stroke),
             (169-.71*stroke,-217+.71*stroke),(386-2.42*stroke,-stroke)]
        coords=[(450+x*cos(a)-y*sin(a),333+x*sin(a)+y*cos(a)) for x,y in pts]
        put(ch,900,'M'+' L'.join(f'{xx} {yy}' for xx,yy in coords)+' Z',offset=(86 if it else -12) if ch=='↗' else 0)
    # Separate the maths signs from the chevrons in running text.
    length=blend(464,500)
    thick=blend(109,143)
    mid=blend(335,331)
    gap=blend(117,115)
    paths=''
    for y0 in (mid-gap/2-thick,mid+gap/2):
        paths+=f'M65 {y0} V{y0+thick} H{65+length} V{y0} Z '
    put('=',length+130,paths)
    # Currency S with integrated caps, clear counters and flat terminals.
    x=blend(269,276)
    l=blend(45,28)
    r=2*x-l
    neck=blend(58,73)
    top=blend(604,568)
    foot=blend(134,191)
    inside=stem*.93
    dollar=f'''M{l} 38 V{foot+39} Q{l+92} {foot-9} {x} {foot-9}
        Q{r-inside} {foot-9} {r-inside} {foot+46}
        Q{r-inside} {foot+87} {x-26} {blend(324,297)}
        Q{l} 413 {l} 530 Q{l} 696 {x-neck} 738 V852 H{x+neck} V743
        Q{r-62} 731 {r} 707 V{top-26}
        Q{r-81} {top+10} {x+2} {top+10} Q{l+inside} {top+10} {l+inside} {top-45}
        Q{l+inside} {top-91} {x+35} {blend(440,451)}
        Q{r} 337 {r} 212 Q{r} 42 {x+neck} 6 V-102 H{x-neck} V-1 Q{l+65} 4 {l} 38 Z'''
    put('$',2*x,dollar)
    if 'dollar.BRACKET.varAlt01' in gly:put('dollar.BRACKET.varAlt01',2*x,dollar)
    for ch in [' ','\u00a0']:
        if ord(ch) in cmap:metrics[cmap[ord(ch)]]=(blend(244,230),0)
    from optical import revise_display
    revise_display(f,w,it)
    latin=set('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')
    for n in f.getGlyphOrder():
        g=gly[n]
        g.recalcBounds(gly)
        advance=metrics[n][0]
        if g.isComposite() and g.components[0].flags & 0x200 and g.components[0].glyphName in latin:
            co=g.components[0]
            advance=metrics[co.glyphName][0]
            for acc in g.components[1:]:
                acc.x+=round((advance-metrics[n][0])*.5)
            g.recalcBounds(gly)
        metrics[n]=(advance,g.xMin)
    # The supported f ligatures follow the same stems and round dots as the standalone letters.
    for name,sequence in [('fi','fi'),('fl','fl'),('f_f','ff'),('f_f_l','ffl'),('f_f_i','ffi')]:
        if name not in gly: continue
        pen=TTGlyphPen(None)
        x=0
        for char in sequence:
            g=gly[char]
            g.draw(TransformPen(pen,(1,0,0,1,x,0)),gly)
            x+=metrics[char][0]
        gly[name]=pen.glyph()
        gly[name].recalcBounds(gly)
        metrics[name]=(x,gly[name].xMin)
    for name in f.getGlyphOrder():
        advance,lsb=metrics[name]
        if advance>100:
            metrics[name]=(advance+blend(-7,4),lsb)

    f['OS/2'].usWeightClass=w
    f['OS/2'].sxHeight=h
    f['OS/2'].recalcAvgCharWidth(f)
    return f

def master(base,weight,it):
    w={300:407,400:585,500:642,600:703,700:758,800:835,900:900}[weight]
    f=instantiateVariableFont(base,{'wght':w},optimize=False)
    for tag in ('STAT','GSUB','prep','DSIG'):
        if tag in f: del f[tag]
    t=base['avar'].segments['wght'][min(base['avar'].segments['wght'],key=lambda x: abs(x-(w-300)/600))]
    custom=draw(f,t,it)
    sx=.943-.056*t
    shear=SLANT*Y-tan(radians(12))*sx if it else 0
    center=-282*shear
    glyf=f['glyf']
    for n in f.getGlyphOrder():
        g=glyf[n]
        if g.isComposite():
            for component in g.components:
                component.x=round(component.x*sx+component.y*shear)
                component.y=round(component.y*Y)
        elif g.numberOfContours:
            for j,(x,y) in enumerate(g.coordinates):
                dx=(SLANT*Y*(1-sx)*y if it else 0) if n in custom else shear*y+center
                g.coordinates[j]=(round(x*sx+dx),round(y*Y))
        advance,lsb=f['hmtx'][n]
        f['hmtx'][n]=(round(sx*advance),lsb)
    for n in f.getGlyphOrder():
        g=glyf[n]
        g.recalcBounds(glyf)
        f['hmtx'][n]=(f['hmtx'][n][0],g.xMin)
    scale_layout(f['GPOS'].table,sx,shear,set())
    os=f['OS/2']
    for key in ('sxHeight','sCapHeight','yStrikeoutSize','yStrikeoutPosition','ySuperscriptYOffset','ySubscriptYOffset'):
        setattr(os,key,round(getattr(os,key)*Y))
    f['hhea'].ascent=os.sTypoAscender=990
    f['hhea'].descent=os.sTypoDescender=-270
    os.usWinAscent,os.usWinDescent=1150,510
    os.achVendID='NONE'
    os.recalcAvgCharWidth(f)
    os.recalcUnicodeRanges(f)
    if it:
        f['post'].italicAngle=-ANGLE
        f['hhea'].caretSlopeRun=round(SLANT*1000)
    f=revise(f,weight,it)
    from kerning import add_pairs
    add_pairs(f,weight,it)
    return f

def metadata(f,it,w=None):
    var=w is None
    w=w or 400
    family=FAMILY+(' VF' if var else '')
    group=family if w in (400,700) else family+' '+STYLES[w]
    sub=style(w if w==700 else 400,it)
    full=family+' '+style(w,it)
    ps=family.replace(' ','')+'-'+style(w,it).replace(' ','')
    names=f['name']
    names.names=[n for n in names.names if n.nameID in (0,13,14) or (var and n.nameID==256 and n.platformID==3)]
    records={1:group,2:sub,3:'1.000;NONE;'+ps,4:full,5:'Version 1.000',6:ps,
             8:'GeoCarbon Sans Project',9:'GeoCarbon Sans Project, based on Rubik by Hubert and Fischer and contributors',
             10:'Modified from Rubik 2.300. Custom contours, proportions, arrows and slant. See OFL.txt.',
             16:family,17:style(w,it)}
    if var: records[25]=family.replace(' ','')+('Italic' if it else 'Roman')
    for key,value in records.items(): names.setName(value,key,3,1,0x409)
    f['head'].fontRevision=1.0
    f['head'].macStyle=(1 if w==700 else 0)+(2 if it else 0)
    f['OS/2'].fsSelection=128+(32 if w==700 else 0)+(1 if it else 0)+(64 if w!=700 and not it else 0)
    f['OS/2'].usWeightClass=w
    f['OS/2'].recalcAvgCharWidth(f)
    f.recalcTimestamp=False
    f['head'].modified=3887740800
    if 'STAT' in f: del f['STAT']
    if var:
        for i in f['fvar'].instances:
            weight=int(i.coordinates['wght'])
            i.subfamilyNameID=names.addName(style(weight,it),platforms=((3,1,1033),))
            i.postscriptNameID=names.addName(family.replace(' ','')+'-'+style(weight,it).replace(' ',''),platforms=((3,1,1033),))
        values=[dict(value=n,name=s,flags=2 if n==400 else 0) for n,s in STYLES.items()]
        values[1]['linkedValue']=700
        italic=dict(value=int(it),name='Italic' if it else 'Roman',flags=0 if it else 2)
        if not it: italic['linkedValue']=1
        buildStatTable(f,[dict(tag='wght',name='Weight',values=values),dict(tag='ital',name='Italic',values=[italic])],macNames=False)
        names.removeUnusedNames(f)

def save(f,it,w=None):
    metadata(f,it,w)
    suffix=style(w,it).replace(' ','') if w else ('Italic' if it else 'Roman')+'-VF'
    stem='GeoCarbonSans-'+suffix
    for ext in ('ttf','woff2'):
        folder=ROOT/('static' if w else 'variable')/ext
        folder.mkdir(parents=True,exist_ok=True)
        f.flavor=None if ext=='ttf' else ext
        f.save(folder/(stem+'.'+ext))
    f.flavor=None

def generate(it):
    filename='Rubik'+('-Italic' if it else '')+'%5Bwght%5D.ttf'
    raw=Path(sys.argv[1+int(it)]).read_bytes() if len(sys.argv)==3 else urllib.request.urlopen(URL+filename,timeout=30).read()
    assert sha256(raw).hexdigest()==HASHES[int(it)]
    src=TTFont(BytesIO(raw))
    doc=DesignSpaceDocument()
    doc.addAxisDescriptor(name='Weight',tag='wght',minimum=300,default=400,maximum=900)
    for w in STYLES:
        print('master',style(w,it),flush=True)
        doc.addSourceDescriptor(name=str(w),font=master(src,w,it),location={'Weight':w})
        doc.addInstanceDescriptor(name=style(w,it),styleName=style(w,it),location={'Weight':w})
    vf,_,_=build(doc)
    for ch in '()[]{}GcywẞfzP„“”‚‘’›‹»«@€%#*–—/\\&!?:=<>$↗':
        assert vf['gvar'].variations.get(vf.getBestCmap()[ord(ch)]), ch
    vf['GSUB']=src['GSUB']
    # Preserve Rubik's heavier currency alternates at 500 after rebasing at 400.
    for record in vf['GSUB'].table.FeatureVariations.FeatureVariationRecord:
        cond=record.ConditionSet.ConditionTable[0]
        assert cond.FilterRangeMinValue==.40625
        cond.FilterRangeMinValue=.2
    save(vf,it)
    vf=TTFont(ROOT/"variable"/"ttf"/("GeoCarbonSans-"+("Italic" if it else "Roman")+"-VF.ttf"))
    for w in STYLES:
        save(instantiateVariableFont(vf,{'wght':w}),it,w)

if __name__=='__main__':
    for italic in (False,True): generate(italic)

