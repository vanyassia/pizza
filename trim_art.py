from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math
P=Path(__file__).parent
face='/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf'
def lettering(d,xy,t,size,fill,anchor='mm',font=face):d.text(xy,t,font=ImageFont.truetype(font,size),fill=fill,anchor=anchor)
ivory='#fff3dc';wine='#811d18'
im=Image.new('RGBA',(900,1380));d=ImageDraw.Draw(im)
# The white brand mark sits above the food illustration on the service door.
d.line([(365,190),(365,144)],ivory,11);d.arc((322,75,408,161),80,280,fill=ivory,width=11);d.arc((386,48,495,150),165,345,fill=ivory,width=11);d.arc((470,83,554,158),260,90,fill=ivory,width=11);d.line([(520,150),(520,190),(365,190)],ivory,11)
lettering(d,(450,283),'ПИЦЦЕМАТ',128,ivory)
d.arc((182,358,726,438),189,330,fill=ivory,width=10)
ing=Image.open(P/'ingredient-print.png').convert('RGBA');ing.thumbnail((858,916));im.alpha_composite(ing,((900-ing.width)//2,1320-ing.height));im.save(P/'side.png')
im=Image.new('RGBA',(900,720));d=ImageDraw.Draw(im)
# Outline drawing of a pizza slice with pepperoni and a rolled crust.
d.line([(70,329),(271,81),(381,370),(70,329)],fill=wine,width=13,joint='curve')
d.line([(77,305),(114,241),(175,167),(255,95),(282,84),(269,61),(235,68),(150,142),(91,217),(53,288),(52,316),(70,329)],fill=wine,width=10,joint='curve')
for x,y,r in [(250,163,14),(176,248,20),(288,301,17),(235,271,10),(293,222,10),(128,301,9)]:d.ellipse((x-r,y-r,x+r,y+r),outline=wine,width=8)
for x,y,x2,y2 in [(325,60,348,24),(359,90,410,50),(382,111,418,98),(80,388,33,430),(111,399,85,463)]:d.line((x,y,x2,y2),fill=wine,width=8)
for xy,t,size in [((602,335),'Горячая',106),((620,443),'пицца',106),((528,591),'за 3–5 минут',94)]:lettering(d,xy,t,size,wine)
d.arc((264,663,767,742),194,326,fill=wine,width=9);im.save(P/'takeaway-print.png')
im=Image.new('RGBA',(1200,208));d=ImageDraw.Draw(im)
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
for i,t in enumerate(['Тесто','Соус','Начинка','Выпечка','Готовая пицца']):
 x=120+240*i
 if i==0:
  d.ellipse((x-42,37,x+42,92),outline=ivory,width=5)
  for a,h in [(-20,63),(4,53),(17,73),(-7,77)]:d.ellipse((x+a,h,x+a+6,h+5),fill=ivory)
 if i==1:
  d.arc((x-40,25,x+40,95),0,180,fill=ivory,width=5);d.ellipse((x-40,44,x+40,65),outline=ivory,width=5);d.line((x+10,56,x+44,27),ivory,6)
 if i==2:
  d.line([(x-43,66),(x-10,32),(x+40,50),(x+40,88),(x-43,88),(x-43,66),(x+40,50)],ivory,5)
  for a in [-21,8,24]:d.ellipse((x+a,70,x+a+7,77),fill=ivory)
 if i==3:
  d.arc((x-43,25,x+43,114),180,360,fill=ivory,width=5);d.line((x-43,70,x-43,91,x+43,91,x+43,70),ivory,5);d.line([(x-13,84),(x-18,72),(x-6,58),(x-4,69),(x+6,53),(x+17,73),(x+14,84)],ivory,4)
 if i==4:d.line([(x-42,63),(x-9,35),(x+44,48),(x+25,72),(x-42,63),(x-42,78),(x+25,90),(x+44,65),(x+44,48)],ivory,5)
 lettering(d,(x,142),t,27,ivory,font=bold)
 if i<4:lettering(d,(x+118,72),'→',35,ivory,font=bold)
im.save(P/'process.png')
