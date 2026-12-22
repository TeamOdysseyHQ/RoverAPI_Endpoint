from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import math, shutil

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
 (18,500,255,48,'Kreo front camera',[],[(273,524),(280,475),(290,360),(390,355),(410,270),(375,240)]),
 (794,426,291,48,'Differential bar',['Balances rocker movement'],[(794,450),(755,420),(700,350),(650,300),(548,230)]),
 (18,24,231,66,'Robotic arm',['6 degrees of freedom','800 mm reach'],[(249,57),(280,57),(333,80)]),
 (18,111,231,66,'Arm motor drivers',['EM-series and TMC2226','Drive the arm stepper motors'],[(249,144),(280,144),(487,137)]),
 (18,198,231,66,'Wheel motor drivers',['Cytron MD20A, 20 A','Teensy 4.1 movement control'],[(249,231),(285,231),(529,226)]),
 (18,285,231,66,'Rocker-bogie system',['Articulated suspension','for uneven terrain'],[(249,318),(285,318),(377,310)]),
 (794,18,291,66,'Camera and gimbal',['Two-axis camera mount','Low-latency H.264 video'],[(794,51),(770,51),(711,8)]),
 (794,110,291,66,'Communication antenna',['Ubiquiti AMO-5G10','5 GHz, 10 dBi omnidirectional antenna'],[(794,143),(770,143),(721,113)]),
 (794,202,291,66,'Onboard computer',['Dell OptiPlex','Processing and camera streaming'],[(794,235),(770,235),(665,184),(514,182)]),
 (794,294,291,66,'Main battery',['18,000 mAh','Powers the rover systems'],[(794,327),(755,327),(638,258)]),
 (794,532,291,66,'Power distribution board',['Custom power routing','To controllers, drivers and sensors'],[(794,565),(730,565),(650,450),(536,330)]),
]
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
    d.rounded_rectangle((x*S,y*S,(x+w)*S,(y+h)*S),radius=6*S,fill=cream,outline=ink,width=round(1.6*S))
    title_size=18
    while d.textlength(title,font=font(title_size,True))>(w-22)*S: title_size-=.5
    d.text(((x+11)*S,(y+8)*S),title,fill=ink,font=font(title_size,True))
    for i,t in enumerate(body):
        size=13.5
        while d.textlength(t,font=font(size))>(w-22)*S: size-=.5
        d.text(((x+11)*S,(y+32+i*17)*S),t,fill=ink,font=font(size))
# Keep the original framing and aspect ratio, with no added canvas.
im=im.resize((photo.width*2,photo.height*2),Image.Resampling.LANCZOS)
out=folder/'Rover_labeled_inside.png'
im.save(out,dpi=(200,200))
assert Image.open(out).size==(2206,1240)
print(out)
