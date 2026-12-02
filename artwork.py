from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,random
p=Path(__file__).parent
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def label(d,xy,s,t,c):d.text(xy,t,font=ImageFont.truetype(font,s),fill=c)
red='#ad2721'; cream='#fff0d6'; green='#537644'
im=Image.new('RGB',(800,1450),red); d=ImageDraw.Draw(im)
label(d,(54,75),29,'П И Ц Ц Е М А Т',cream)
label(d,(48,148),89,'Горячая',cream);label(d,(48,251),89,'пицца.',cream)
d.line((50,395,749,395),fill=cream,width=3)
def leaf(x,y,scale,ang):
 def xy(a,b):return(x+scale*(a*math.cos(ang)-b*math.sin(ang)),y+scale*(a*math.sin(ang)+b*math.cos(ang)))
 pts=[xy(i/30*145,math.sin(i/30*math.pi)*40*j) for j in (1,-1) for i in (range(31) if j==1 else range(30,-1,-1))]
 d.polygon(pts,fill=green);d.line([xy(0,0),xy(135,0)],fill='#cfcd82',width=4)
for x,y,r in [(245,670,147),(450,744,106)]:
 d.ellipse((x-r,y-r,x+r,y+r),fill='#e45334',outline=cream,width=5)
 for j in range(5):leaf(x,y,.5,j*1.257-.9)
d.polygon([(90,998),(331,810),(526,918),(302,1120),(90,1100)],fill='#ffc55c',outline=cream,width=4)
for x,y in [(170,1030),(300,981),(397,921),(280,1065)]:d.ellipse((x-14,y-10,x+14,y+10),fill='#d78e3b')
for x,y in [(590,984),(485,1090)]:
 d.ellipse((x-74,y-74,x+74,y+74),fill='#b8422f',outline='#edb07b',width=9)
 for j in range(12):
  a=j*2.4;r=13*math.sqrt(j);u=x+r*math.cos(a);v=y+r*math.sin(a);d.ellipse((u-5,v-8,u+5,v+8),fill='#efb17f')
for a in [-2.4,-1.4,-.6]:leaf(638,679,1,a)
d.line((50,1240,749,1240),fill=cream,width=3);label(d,(50,1282),39,'ИЗ ПЕЧИ  /  3–5 МИН',cream)
im.save(p/'side.png')
atlas=Image.open(p/'menu-atlas.png').convert('RGB');w,h=atlas.size
menu=Image.new('RGB',(720,1370),'#1c2021');d=ImageDraw.Draw(menu)
label(d,(35,40),24,'ПИЦЦЕМАТ',cream);label(d,(35,105),55,'Выберите пиццу',cream)
for i,(name,price) in enumerate(zip(['Маргарита','Пепперони','Четыре сыра','Грибная','С ветчиной','Острая'],[399,499,549,499,499,549])):
 c=i%2;r=i//2;x=28+340*c;y=235+350*r
 crop=atlas.crop((c*w//2,r*h//3,(c+1)*w//2,(r+1)*h//3)).resize((296,215))
 d.rounded_rectangle((x,y,x+319,y+327),18,fill='#fff5e3');menu.paste(crop,(x+12,y+7));label(d,(x+14,y+230),28,name,'#202321');label(d,(x+14,y+271),32,str(price)+' ₽',red)
 if i==1:
  badge=atlas.crop((w//2,0,w,h//3)).resize((500,500)).convert('RGBA');mask=Image.new('L',badge.size);ImageDraw.Draw(mask).ellipse((19,19,481,481),fill=255);badge.putalpha(mask);badge.save(p/'badge.png')
menu.save(p/'menu.png')
