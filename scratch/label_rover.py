from PIL import Image, ImageDraw, ImageFont
import math
from pathlib import Path

SOURCE = Path('/home/muthibazz/Downloads/WhatsApp Image 2026-11-29 at 8.31.38 PM.jpeg')
OUT = Path('/home/muthibazz/Downloads/Rover_labeled.png')
S = 2
W, H = 2400, 1120
BG = '#f6f4ee'
INK = '#151515'
im = Image.new('RGB', (W*S,H*S), BG)
d = ImageDraw.Draw(im)
fontdir = Path('/usr/share/fonts/truetype/lato')
def font(size, bold=False):
    return ImageFont.truetype(str(fontdir / ('Lato-Bold.ttf' if bold else 'Lato-Regular.ttf')), round(size*S))
def txt(x,y,t,size=24,bold=False,fill=INK):
    d.text((x*S,y*S),t,font=font(size,bold),fill=fill)
def line(points, color, width):
    d.line([(round(x*S),round(y*S)) for x,y in points],fill=color,width=round(width*S),joint='curve')
photo=Image.open(SOURCE).convert('RGB')
px,py,pw=420,160,1560
scale=pw/photo.width
ph=round(photo.height*scale)
im.paste(photo.resize((pw*S,ph*S),Image.Resampling.LANCZOS),(px*S,py*S))
def target(x,y): return px+x*scale,py+y*scale
# Coordinates follow the user's rough annotation; the photograph is unretouched.
labels = [
    (30,190,360,126,'Robotic arm',['6 degrees of freedom','800 mm reach'],[(390,253),(410,253),target(333,80)]),
    (30,390,360,146,'Arm motor drivers',['EM-series and TMC2226','Drive the arm\'s stepper motors'],[(390,463),(410,463),(680,350),target(487,137)]),
    (30,600,360,146,'Wheel motor drivers',['Cytron MD20A, 20 A','Controlled by the Teensy 4.1'],[(390,673),(410,673),(650,570),target(529,226)]),
    (30,820,360,126,'Rocker-bogie system',['Articulated suspension','for uneven terrain'],[(390,883),(410,883),(820,690),target(377,310)]),
    (2010,140,360,126,'Camera and gimbal',['Two-axis camera mount','Low-latency H.264 video'],[(2010,203),(1992,203),(1510,203),target(711,8)]),
    (2010,325,360,146,'Communication antenna',['Ubiquiti AMO-5G10','5 GHz, 10 dBi omni antenna'],[(2010,398),(1992,398),(1540,398),target(721,113)]),
    (2010,520,360,146,'Onboard computer',['Dell OptiPlex','Processing and camera streaming'],[(2010,593),(1992,593),(1520,450),target(514,182)]),
    (2010,715,360,126,'Main battery',['18,000 mAh','Powers the rover systems'],[(2010,778),(1992,778),(1550,620),target(638,258)]),
    (2010,905,360,146,'Power distribution board',['Custom power routing','To controllers, drivers and sensors'],[(2010,978),(1992,978),(1530,810),target(536,330)]),
]
# Light underlay makes the black leader lines readable over the photograph.
for x,y,w,h,title,body,pts in labels:
    line(pts, BG, 8)
    line(pts, INK, 3.4)
    a,b=pts[-2:]
    angle=math.atan2(b[1]-a[1],b[0]-a[0])
    length,half=17,7
    bx,by=b[0]-length*math.cos(angle),b[1]-length*math.sin(angle)
    tri=[b,(bx-half*math.sin(angle),by+half*math.cos(angle)),(bx+half*math.sin(angle),by-half*math.cos(angle))]
    d.polygon([(round(xx*S),round(yy*S)) for xx,yy in tri],fill=INK)
for x,y,w,h,title,body,pts in labels:
    d.rounded_rectangle((x*S,y*S,(x+w)*S,(y+h)*S),radius=10*S,fill='#fffdf5',outline=INK,width=2*S)
    title_size=27
    assert d.textlength(title,font=font(title_size,True)) <= (w-36)*S, title
    txt(x+18,y+18,title,title_size,True)
    for i,t in enumerate(body):
        body_size=21
        while d.textlength(t,font=font(body_size)) > (w-36)*S: body_size-=1
        txt(x+18,y+60+i*29,t,body_size)
txt(30,36,'Rover components',47,True)
txt(32,99,'Mobility, manipulation, computing and power',24,False,'#52504a')
# Render at a useful print resolution with antialiased text and leaders.
im=im.resize((W,H),Image.Resampling.LANCZOS)
im.save(OUT,dpi=(200,200))
im.save(OUT.with_suffix('.jpg'),quality=96,subsampling=0,dpi=(200,200))
assert Image.open(OUT).size == (W,H)
print(OUT)
