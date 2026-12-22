"""One Small Slurp for Dogkind"""
import math, random, struct, zlib
from pathlib import Path

r=random.Random(37)
I='#2B2438'; N='#23263A'; C='#FFF0D2'; W='#FFFCED'; O='#ED913E'
R='#DA493D'; G='#FFD45D'; B='#C98F3D'; S='#96ACB4'; T='#348B99'
SIZE = 2048
STRIDE = SIZE * 3

class Canvas:
    def __init__(self, color):
        self.data = bytearray.fromhex(color[1:]) * SIZE**2

    def copy(self):
        return self.data.copy()

    def span(self, y, left, right, rgb):
        left, right = max(left, 0), min(right, SIZE)
        if left < right and 0 <= y < SIZE:
            start = y * STRIDE
            self.data[start+3*left:start+3*right] = rgb * (right-left)

    def polygon(self, points, fill):
        rgb = bytes.fromhex(fill[1:])
        rows = {}
        for (x,y), (a,b) in zip(points, points[1:]+points[:1]):
            if y == b:
                continue
            slope = (a-x)/(b-y)
            for j in range(max(0,min(y,b)), min(SIZE,max(y,b))):
                rows.setdefault(j, []).append(math.ceil(x+(j+.5-y)*slope-.5))
        for j, xs in rows.items():
            xs.sort()
            for left, right in zip(xs[::2], xs[1::2]):
                self.span(j, left, right, rgb)

    def line(self, points, color, width, joint='curve'):
        rgb = bytes.fromhex(color[1:])
        radius = width/2
        # Each segment already covers the next one's starting cap.
        first = 0
        for (x,y), (a,b) in zip(points, points[1:]):
            count = max(1, math.ceil(3*math.hypot(a-x,b-y)/width))
            for i in range(first,count+1):
                cx, cy = x+(a-x)*i/count, y+(b-y)*i/count
                for j in range(math.ceil(cy-radius), math.floor(cy+radius)+1):
                    dx = math.sqrt(max(0, radius**2-(j-cy)**2))
                    self.span(j, math.ceil(cx-dx), math.floor(cx+dx)+1, rgb)
            first = 1

    def rounded_rectangle(self, box, radius, fill, outline, width):
        x,y,a,b = box
        def perimeter(inset):
            points = []
            k = min(radius,(a-x)/2,(b-y)/2)
            for corner,(u,v) in enumerate([(a-k,b-k),(x+k,b-k),(x+k,y+k),(a-k,y+k)]):
                for i in range(17):
                    t = (corner+i/16)*math.pi/2
                    points.append((round(u+(k-inset)*math.cos(t)),
                                   round(v+(k-inset)*math.sin(t))))
            return points + points[:1]
        self.polygon(perimeter(0), fill)
        self.line(perimeter(width/2), outline, width)

    def restore_outside_ellipse(self, base, box):
        x,y,a,b = box
        cx,cy = (x+a)/2,(y+b)/2
        for j in range(SIZE):
            start = j*STRIDE
            end = start+STRIDE
            if j < y or j > b:
                self.data[start:end] = base[start:end]
                continue
            dx = (a-x)/2*math.sqrt(1-((j-cy)/(cy-y))**2)
            left = start+3*max(0,math.ceil(cx-dx))
            right = start+3*min(SIZE,math.floor(cx+dx)+1)
            self.data[start:left] = base[start:left]
            self.data[right:end] = base[right:end]

im=d=Canvas(N)

def draw(p,c,w=0,f=None):
    q=[(round(x*2),round(y*2)) for x,y in p]
    if f: d.polygon(q,f)
    if w: d.line(q+q[:1] if f else q,c,2*w,joint='curve')

# Cubics chained in groups of three control/end points
def path(*a,f=None,c=I,w=6,noodle=False):
    p=list(zip(a[::2],a[1::2]))
    out=[p[0]]
    for j in range(0,len(p)-1,3):
        for k in range(1,37):
            t=k/36; u=1-t
            out.append(tuple(u**3*x+3*u*u*t*y+3*u*t*t*z+t**3*b+r.uniform(-.23,.23)
                             for x,y,z,b in zip(*p[j:j+4])))
    if noodle:
        # Measure from the lips so the foreground pass follows the same wave.
        distance=0
        strand=[]
        for i in range(len(out)-1,0,-1):
            x,y=out[i]
            dx,dy=out[i-1][0]-x,out[i-1][1]-y
            step=math.hypot(dx,dy)
            offset=6*math.sin(distance/17)*min(1,distance/45)
            strand.append((x-dy*offset/step,y+dx*offset/step))
            distance+=step
        for i in range(0,len(strand)-1,3):
            draw(strand[i:i+5],c,w+round(1.5*math.sin(i*.23)))
    else:
        draw(out,c,w,f)

def oval(x,y,a,b,f,c=I,w=6,h=0):
    p=[]
    for i in range(144):
        t=i*math.pi/72
        m=a*math.cos(t)+r.uniform(-.32,.32)
        n=b*math.sin(t)
        p.append((x+m*math.cos(h)-n*math.sin(h),y+n*math.cos(h)+m*math.sin(h)))
    draw(p,c,w,f)

def box(x,y,a,b,f,k=16):
    d.rounded_rectangle((2*x,2*y,2*a,2*b),2*k,f,I,12)

def tube(a,color,width):
    path(*a,w=width+9)
    path(*a,c=color,w=width)

def paw(x,y,s,color):
    oval(x,y+10*s,19*s,14*s,color,w=0)
    for i in range(-1,2):
        oval(x+17*s*i,y-14*s+6*s*i*i,6*s,8*s,color,w=0)

# Cabin and porthole
for x in (36,73):
    draw([(x,0),(x,790),(x+175,965),(1024,965)],'#393D55',4)
for y in range(55,800,118): oval(54,y,7,7,'#52556B',w=0)
oval(735,388,383,383,B,w=10)
oval(735,381,370,370,C,w=5)
oval(735,388,338,338,'#171E36',w=14)
for i in range(24):
    t=i*math.pi/12
    oval(735+356*math.cos(t),388+356*math.sin(t),8,8,B,w=3)
for i in range(67):
    x=r.randrange(430,1024); y=r.randrange(60,425)
    if math.hypot(x-735,y-388)<320:
        a=r.choice([1,2,3,5])
        oval(x,y,a,a,C,w=0)
        if a==5:
            for u,v in [(11,0),(0,13)]: draw([(x-u,y-v),(x+u,y+v)],C,3)

# Clip planet to inner glass
base=im.copy()
oval(1070,779,561,561,'#2E8FA3','#ABECE1',14)
land='#97C690'
path(1060,267,967,246,914,271,894,309,874,325,797,301,781,352,770,383,836,379,818,416,812,438,854,419,878,453,912,490,935,397,959,398,980,399,986,354,1060,367,f=land,w=0)
path(849,458,926,468,927,512,998,520,1020,563,938,576,918,638,880,618,907,545,853,529,831,514,821,478,849,458,f=land,w=0)
for x,y in [(702,359),(900,370),(757,536),(947,487)]:
    path(x,y,x+66,y-39,x+116,y+1,x+195,y-55,x+132,y+14,x+86,y-14,x,y,f='#DEEFE0',w=0)
im.restore_outside_ellipse(base,(810,116,2130,1436))
del base

# Tether, pack and floating suit
tube((0,903,202,1001,97,742,261,823,394,903,438,904,494,748),S,19)
box(262,504,494,749,S,42)
for y in range(595,695,22): box(280,y,341,y+13,N,6)
tube((312,715,221,815,440,875,444,728),B,23)
oval(456,811,53,35,O,h=.6)
for x,y in [(786,803),(627,906)]:
    oval(x-80,y-57,133,73,C,h=.58)
    oval(x-36,y-25,71,77,R,h=.5)
    oval(x-12,y-8,73,83,W,h=.5)
    oval(x,y,60,76,S,h=.5)
    oval(x,y,46,60,N,h=.5,w=3)
    paw(x,y,1.45,B)
oval(531,705,150,181,C,h=-.68)
for y in (688,723,758):
    path(397,y,420,y+76,529,y+126,587,y+80,c=S,w=4)
box(447,670,580,755,S)
box(447,663,580,742,W)
for j,color in enumerate([R,G,T]): oval(475+j*38,703,13,14,color,w=4)
oval(410,572,188,68,R,h=-.32)
oval(404,551,191,69,C,h=-.32)
oval(397,538,163,51,N,h=-.32)

# Dome and noodle orbit
glass='#A6DEDF'
oval(356,321,296,296,'#30394D',glass,8)
orbit=(703,596,664,566,669,516,681,469,738,244,508,91,302,132,96,173,20,278,111,292,177,318,264,269,332,249,568,151,702,274,601,411,552,478,481,478,417,470)
def noodle_loop(points):
    path(*points,w=22,noodle=True)
    path(*points,c=G,w=13,noodle=True)
noodle_loop(orbit)

# Ears
for p,q in [
((159,366,99,282,99,92,149,105,225,119,280,192,307,255),(179,310,144,247,128,135,167,152,207,170,245,218,258,249)),
((389,216,414,141,508,44,535,93,573,162,551,265,528,320),(431,217,452,164,505,99,515,132,532,181,511,240,496,260))]:
    path(*p,f=O,w=9)
    path(*q,f='#EF8973',w=5)

# Face
path(143,341,173,244,230,200,339,193,463,183,546,243,564,330,575,368,594,378,603,383,597,391,587,395,578,396,592,406,600,409,610,411,576,550,246,637,131,451,144,451,150,446,156,441,137,435,122,426,113,411,132,408,135,395,143,341,f=O,w=9)
path(144,455,215,465,234,410,312,418,395,413,354,273,298,198,329,193,343,196,363,194,429,246,386,389,474,394,531,392,546,429,604,416,549,549,270,618,144,455,f=C,w=0)
for x,y in [(243,407),(535,375)]:
    oval(x,y,37,19,'#F47959',w=0)
    for i in (-1,0,1): draw([(x+i*13-4,y+6),(x+i*13+3,y-6)],'#B84B39',3)
for x,y,h in [(253,301,-.35),(462,267,.24)]: oval(x,y,25,12,C,h=h,w=0)
path(229,370,245,331,289,328,311,357,w=15)
oval(484,318,38,46,W,w=7)
oval(472,331,25,30,I,w=0)
oval(465,320,9,10,W,w=0)
oval(482,340,4,4,W,w=0)
oval(402,414,78,48,C,w=0)
path(353,394,341,354,445,342,447,377,448,414,381,438,353,394,f=I)
oval(372,377,12,6,'#76657A',w=0)
for x,y in [(319,433),(338,445),(344,423),(473,412),(491,421),(478,438)]: oval(x,y,4,4,B,w=0)
path(394,465,397,451,407,449,415,457,430,445,443,458,437,472,433,489,400,492,394,465,f='#B74946',w=5)
oval(418,469,12,9,I,w=0)
draw([(384,456),(380,466),(384,477)],I,3)
draw([(375,459),(372,466),(375,474)],I,3)

# Fish cake
draw([(425+(35+4*math.cos(13*t))*math.cos(t),375+(32+4*math.cos(13*t))*math.sin(t)) for t in [i*.03 for i in range(211)]],I,4,W)
draw([(425+2*t*math.cos(t),375+2*t*math.sin(t)) for t in [i*.08 for i in range(139)]],'#F56C89',7)
noodle_loop(orbit[18:])
path(113,229,123,195,139,171,163,150,c=W,w=14)
path(197,118,220,101,261,84,292,81,c=W,w=8)
path(84,358,87,398,103,441,128,464,c=glass,w=8)
for x,y,a in [(554,487,13),(574,469,8),(570,490,5)]:
    oval(x,y,a,a*.64,'#84919D',w=0,h=-.5)

# Raised neck seal and pen shading
seal=(215,563,287,629,542,559,584,487)
tube(seal,C,38)
path(*seal,c=R,w=11)
def hatch(x,y,n,color):
    for j in range(n):
        draw([(x+7*j,y),(x+7*j+5,y-10)],color,2)
hatch(189,386,6,'#BC6032')
hatch(222,492,5,B)
hatch(453,817,7,B)
hatch(300,783,4,I)

# Arms, chopsticks and cup
oval(357,651,72,102,C,h=.47)
oval(357,651,42,42,T,C,5)
paw(357,651,1,W)
oval(779,642,60,84,C,h=-.5)
oval(800,596,45,26,R,h=-.5)
oval(786,555,48,47,C)
for tip,handle in [((705,540),(867,503)),((714,549),(883,567))]:
    draw([tip,handle],I,14)
    draw([tip,handle],B,7)
oval(782,558,32,37,C)
oval(761,538,24,18,W,h=.55,w=4)
path(590,580,534,565,563,498,494,529,519,567,523,611,590,580,f=S)
path(586,579,602,638,593,714,604,749,632,786,713,805,739,788,773,746,810,671,835,636,f=R,w=8)
path(596,646,646,684,757,703,803,697,798,710,786,730,779,740,703,744,640,720,599,693,f=C,w=3)
oval(710,608,129,44,W,h=.24)
oval(710,608,115,32,B,w=4,h=.24)
for j in range(3):
    x=623+j*41
    tube((x,587,x+8,541,x+48,550,x+54,601),G,8)
for j in range(4):
    x=615+j*43; y=594+j*10
    tube((x,y,x+26,y-79,x+52,y+37,x+70,y+2),G,9)
for x,y in [(705,540),(718,546)]:
    strand=[(x-3*math.sin(i/5),y+i) for i in range(-2,37)]
    draw(strand,I,12)
    draw(strand,G,7)
for y in [695,708]:
    path(662,y,684,y-25,696,y+36,728,y+11,c=R,w=7)
oval(522,615,104,53,C,h=-.11)
oval(562,610,26,56,R,h=-.11)
oval(607,615,51,48,W)
oval(622,589,31,19,C,h=.3,w=4)
for y in (612,629):
    path(624,y,632,y+4,639,y+5,653,y+3,w=3)
hatch(624,745,6,'#972E36')
path(755,751,751,760,748,765,744,770,c='#FF9270',w=5)

# Drifting snacks
oval(219,687,28,39,W,h=.65,w=4)
oval(216,693,18,19,G,w=3)
for x,y in [(100,558),(855,169),(892,709)]:
    oval(x,y,20,12,'#99CF71',w=4,h=-.6)
    oval(x,y,10,5,N,w=2,h=-.6)
for x,y,a in [(212,596,11),(224,624,6),(915,654,15),(946,617,6),(724,225,12),(756,236,5),(96,754,8)]:
    oval(x,y,a,a,O,w=3)
    oval(x-a*.3,y-a*.4,a*.26,a*.26,W,w=0)

def downsample(data):
    result = bytearray()
    noise = iter(r.randbytes(1024**2))
    for start in range(0,len(data),2*STRIDE):
        top = data[start:start+STRIDE]
        bottom = data[start+STRIDE:start+2*STRIDE]
        for i in range(0,STRIDE,6):
            # Blend 96.5% of the four-pixel mean with 3.5% grayscale.
            grain = next(noise)*140
            for j in range(i,i+3):
                total = top[j]+top[j+3]+bottom[j]+bottom[j+3]
                result.append((965*total+grain+2000)//4000)
    return result

def chunk(kind, data):
    return (struct.pack('>I',len(data))+kind+data+
            struct.pack('>I',zlib.crc32(kind+data)))

def encode(pixels):
    header = struct.pack('>IIBBBBB',1024,1024,8,2,0,0,0)
    for step in (4,8,16,32,64,128):
        table = bytes(min(255,(v+step//2)//step*step) for v in range(256))
        rgb = pixels.translate(table)
        rows = b''.join(b'\0'+rgb[i:i+3072] for i in range(0,len(rgb),3072))
        png = (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',header)+
               chunk(b'IDAT',zlib.compress(rows,6))+chunk(b'IEND',b''))
        if len(png) <= 1024**2:
            return png
    raise ValueError('PNG exceeds 1 MiB')

png = encode(downsample(im.data))
out=Path('/output/entry.png')
try:
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_bytes(png)
except OSError:
    out=Path('entry.png')
    out.write_bytes(png)
try:
    Path(__file__).with_name('preview.png').write_bytes(png)
except OSError:
    pass
print(out, (1024,1024), out.stat().st_size,'bytes')
