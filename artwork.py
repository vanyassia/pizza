from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,random
p=Path(__file__).parent
font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def label(d,xy,s,t,c):d.text(xy,t,font=ImageFont.truetype(font,s),fill=c)
red='#ad2721'; cream='#fff0d6'; green='#537644'
atlas=Image.open(p/'menu-atlas.png').convert('RGB');w,h=atlas.size
menu=Image.new('RGB',(720,1370),'#1c2021');d=ImageDraw.Draw(menu)
label(d,(35,40),24,'ПИЦЦЕМАТ',cream);label(d,(35,105),55,'Выберите пиццу',cream)
for i,(name,price) in enumerate(zip(['Маргарита','Пепперони','Четыре сыра','Грибная','С ветчиной','Острая'],[399,499,549,499,499,549])):
 c=i%2;r=i//2;x=28+340*c;y=235+350*r
 crop=atlas.crop((c*w//2,r*h//3,(c+1)*w//2,(r+1)*h//3)).resize((296,215))
 d.rounded_rectangle((x,y,x+319,y+327),18,fill='#fff5e3');menu.paste(crop,(x+12,y+7));label(d,(x+14,y+230),28,name,'#202321');label(d,(x+14,y+271),32,str(price)+' ₽',red)
menu.save(p/'menu.png')
