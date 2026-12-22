from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math

folder=Path('/home/muthibazz/Downloads')
source=folder/'WhatsApp Image 2026-11-29 at 8.31.38 PM.jpeg'
S=3
photo=Image.open(source).convert('RGB')
im=photo.resize((photo.width*S,photo.height*S),Image.Resampling.LANCZOS)
d=ImageDraw.Draw(im)
ink='#151515'; cream='#fffdf5'
fonts=Path('/usr/share/fonts/truetype/lato')
def font(size,bold=False):
    return ImageFont.truetype(str(fonts/('Lato-Bold.ttf' if bold else 'Lato-Regular.ttf')),round(size*S))
labels=[
 (18,470,250,48,'Kreo front camera',[],[(268,494),(375,240)]),
 (794,465,291,48,'Differential bar',['Balances rocker movement'],[(794,489),(755,455),(700,350),(650,300),(548,230)]),
 (18,110,231,66,'Robotic arm',['6 degrees of freedom','800 mm reach'],[(249,143),(280,120),(333,80)]),
 (18,185,231,66,'Arm motor drivers',['EM-series and TMC2226','Drive the arm stepper motors'],[(249,218),(280,218),(487,137)]),
 (18,260,215,66,'Wheel motor drivers',['Cytron MD20A, 20 A','Teensy 4.1 movement control'],[(233,293),(280,293),(529,226)]),
 (18,365,150,86,'Rocker-bogie\nsystem',['Articulated suspension','for uneven terrain'],[(168,390),(290,350),(377,310)]),
 (794,18,291,66,'Camera and gimbal',['Two-axis camera mount','Low-latency H.264 video'],[(794,51),(770,51),(711,8)]),
 (794,110,291,66,'Communication antenna',['Ubiquiti AMO-5G10','5 GHz, 10 dBi omnidirectional antenna'],[(794,143),(770,143),(721,113)]),
 (794,202,291,66,'Onboard computer',['Dell OptiPlex','Processing and camera streaming'],[(794,235),(770,235),(665,184),(514,182)]),
 (794,294,291,66,'Main battery',['18,000 mAh','Powers the rover systems'],[(794,327),(755,327),(638,258)]),
 (794,532,291,66,'Power distribution board',['Custom power routing','To controllers, drivers and sensors'],[(794,565),(730,565),(650,450),(536,330)]),
]
clean_photo=im.copy()
for x,y,w,h,title,body,points in labels:
    pts=[(round(a*S),round(b*S)) for a,b in points]
    d.line(pts,fill=cream,width=6*S,joint='curve')
    d.line(pts,fill=ink,width=round(2.2*S),joint='curve')
    a,b=points[-2:]
    angle=math.atan2(b[1]-a[1],b[0]-a[0])
    bx,by=b[0]-11*math.cos(angle),b[1]-11*math.sin(angle)
    tri=[b,(bx-4.5*math.sin(angle),by+4.5*math.cos(angle)),(bx+4.5*math.sin(angle),by-4.5*math.cos(angle))]
    d.polygon([(round(a*S),round(b*S)) for a,b in tri],fill=ink)
for x,y,w,h,title,body,points in labels:
    assert 0<=x<x+w<=photo.width and 0<=y<y+h<=photo.height
    box=(x*S,y*S,(x+w)*S,(y+h)*S)
    frosted=clean_photo.crop(box).filter(ImageFilter.GaussianBlur(3*S))
    frosted=Image.blend(frosted,Image.new('RGB',frosted.size,'#e2eff9'),0.24)
    mask=Image.new('L',frosted.size,0)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,w*S-1,h*S-1),radius=6*S,fill=255)
    im.paste(frosted,box[:2],mask)
    d.rounded_rectangle(box,radius=6*S,outline=ink,width=round(1.6*S))
    title_size=18
    while max(d.textlength(t,font=font(title_size,True)) for t in title.splitlines())>(w-22)*S: title_size-=.5
    d.multiline_text(((x+11)*S,(y+8)*S),title,fill=ink,font=font(title_size,True),spacing=0)
    for i,t in enumerate(body):
        size=13.5
        while d.textlength(t,font=font(size))>(w-22)*S: size-=.5
        d.text(((x+11)*S,(y+32+(18 if '\n' in title else 0)+i*17)*S),t,fill=ink,font=font(size))
# Keep the original framing and aspect ratio, with no added canvas.
im=im.resize((photo.width*2,photo.height*2),Image.Resampling.LANCZOS)
out=folder/'Rover_labeled_inside.png'
im.save(out,dpi=(200,200))
assert Image.open(out).size==(2206,1240)
print(out)
