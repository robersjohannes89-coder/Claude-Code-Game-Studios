# PROTOTYPE - NOT FOR PRODUCTION
"""Signs, posters, screens of the underground station (all invented, generic German). usage: ubsigns.py <textures dir>"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
OUT=sys.argv[1]; F=os.path.join(OUT,'../fonts/BarlowCondensed-SemiBold.ttf'); r=np.random.RandomState(7)
S=1024; im=Image.new('RGB',(S,S),(20,22,26)); d=ImageDraw.Draw(im); F_=lambda n:ImageFont.truetype(F,n)
def txt(box,s,size,col,anchor='mm'):
    x0,y0,x1,y1=box; d.text(((x0+x1)/2,(y0+y1)/2),s,col,F_(size),anchor=anchor)
def plate(box,bg,s,size,col=(240,242,244),rim=None):
    d.rectangle(box,bg,outline=rim,width=4 if rim else 0); txt(box,s,size,col)
W=(240,242,244); BLUE=(16,52,110)
# row 0: station name (512x128) with the U square
plate((0,0,511,127),BLUE,'',10); d.rectangle((16,16,111,111),W); txt((16,16,111,111),'U',90,BLUE); txt((120,0,511,127),'Nordring',96,W)
plate((512,0,767,127),BLUE,'Gleis 1',80); plate((768,0,1023,127),BLUE,'Gleis 2',80)
# row 1: exits and tickets
plate((0,128,383,223),(12,96,58),'Ausgang  >',64); plate((384,128,767,223),(12,96,58),'<  Ausgang',64); plate((768,128,1023,223),BLUE,'Fahrkarten',56)
plate((0,224,383,319),(150,30,24),'Kein Zutritt - nur Personal',35); plate((384,224,767,319),(232,190,20),'Hochspannung - Lebensgefahr',34,(20,18,12)); plate((768,224,1023,319),(36,40,46),'Aufsicht',58)
plate((0,320,511,415),(24,26,30),'Kiosk - Zeitungen - Getränke',44,(250,206,90),(250,206,90))
plate((512,320,1023,415),(4,6,8),'Betriebsruhe - erster Zug 04:30',42,(255,150,40))
# posters 4 x 256x320 at y 416
for i,(bg,fg,a,b,c) in enumerate((((210,200,176),(40,44,60),'Stadtfest','am Nordring','12. bis 14. Juni'),((30,90,110),(240,236,220),'Rücksicht','nehmen','Erst aussteigen lassen'),((170,60,40),(250,238,210),'Nachtbus','fährt für Sie','Linie N7 ab Vorplatz'),((60,66,52),(232,226,190),'Theater','im Depot','Karten an der Kasse'))):
    x=i*256; d.rectangle((x+4,420,x+251,731),bg)
    for k in range(9): q=r.randint(20,80); cx,cy=x+r.randint(40,216),r.randint(560,660); d.ellipse((cx-q,cy-q//2,cx+q,cy+q//2),tuple(int(v*r.uniform(.6,1.35))%256 for v in bg))
    txt((x,430,x+256,500),a,62,fg); txt((x,495,x+256,550),b,44,fg); txt((x,670,x+256,725),c,28,fg)
# line map 512x288 at (0,736)
d.rectangle((0,736,511,1023),(226,226,220)); txt((0,740,512,775),'Liniennetz',34,(30,32,36))
for col,pts in (((200,40,30),[(20,800),(140,800),(220,870),(360,870),(490,940)]),((20,90,170),[(40,990),(150,890),(220,870),(300,800),(480,800)]),((30,140,70),[(220,780),(220,870),(220,1005)])):
    d.line(pts,col,9)
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        for t in (0,.5,1): x,y=x0+(x1-x0)*t,y0+(y1-y0)*t; d.ellipse((x-7,y-7,x+7,y+7),(250,250,250),(30,30,30),2)
for s,(x,y) in zip(('Nordring','Markt','Hafen','Waldweg','Messe','Südtor'),((220,848),(140,780),(360,892),(470,780),(60,1008),(470,965))): d.text((x,y),s,(30,32,36),F_(22),anchor='mm')
# camera monitor 256x192 at (512,736): four dim pictures
d.rectangle((512,736,767,927),(8,10,12))
for i in range(4):
    x=516+126*(i%2); y=740+94*(i//2); d.rectangle((x,y,x+121,y+89),(34,46,52))
    d.polygon([(x,y+89),(x+45,y+38),(x+78,y+38),(x+121,y+89)],(62,76,82))
    for k in range(3): d.rectangle((x+20+34*k,y+30,x+27+34*k,y+62+6*k),(16,22,26))
    d.text((x+4,y+2),f'Kamera {i+1}  02:14',(170,200,200),F_(14))
# track picture 512x... at (768,736) 256x192
d.rectangle((768,736,1023,927),(10,16,18))
for y,c in ((780,(70,200,110)),(820,(70,200,110)),(870,(220,180,50))):
    d.line((780,y,1010,y),c,4)
    for x in range(800,1000,38): d.rectangle((x,y-7,x+9,y+7),(10,16,18),c,2)
d.line((840,780,880,820),(70,200,110),4); d.line((920,820,960,870),(200,60,40),4); txt((768,736,1024,768),'Gleisbild Nordring',24,(150,200,190))
# ticket machine face 256x96 at (512,928)
d.rectangle((512,928,767,1023),(150,30,24)); d.rectangle((524,940,640,1010),(60,130,190)); txt((524,940,640,1010),'Bitte wählen',24,W); d.rectangle((660,945,750,960),(20,20,22)); d.rectangle((660,975,750,1005),(20,20,22)); 
# goods 256x96 at (768,928): small coloured packets on a shelf
d.rectangle((768,928,1023,1023),(30,26,22))
x=770
while x<1018:
    w=r.randint(10,26); h=r.randint(40,90); c=tuple(int(v) for v in r.randint(40,210,3)); d.rectangle((x,1020-h,x+w,1020),c); d.rectangle((x+2,1020-h+10,x+w-2,1020-h+24),(220,214,190)); x+=w+2
im.save(f'{OUT}/ubsign_a.jpg',quality=92); Image.fromarray(np.tile(np.array([127,127,110],np.uint8),(64,64,1))).save(f'{OUT}/ubsign_n.png')
