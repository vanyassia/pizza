import bpy, math, random
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
P=Path(__file__).parent
b=bpy
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene;s.unit_settings.system='METRIC'
def group(name):
 global coll
 coll=b.data.collections.new(name);s.collection.children.link(coll)
def finish(o,n,m):
 o.name=n
 for c in list(o.users_collection):c.objects.unlink(o)
 coll.objects.link(o)
 if m:o.data.materials.append(m)
 return o
def mat(n,color,metal=0,rough=.4,emit=0):
 m=b.data.materials.new(n);m.diffuse_color=(*color,1);m.use_nodes=True
 sh=m.node_tree.nodes.get('Principled BSDF')
 for k,v in [('Base Color',(*color,1)),('Metallic',metal),('Roughness',rough),('Emission Color',(*color,1)),('Emission Strength',emit)]:sh.inputs[k].default_value=v
 return m
red=mat('Эмаль • кармин',(.36,.009,.009),.43,.235);milk=mat('Слоновая кость',(.84,.72,.55),.31,.32);black=mat('Антрацит',(.026,.030,.032),.35,.32);rubber=mat('EPDM',(.009,.011,.011));steel=mat('Шлифованная сталь',(.57,.59,.58),.88,.27);lamp=mat('Молочный рассеиватель',(1,.78,.49),0,.28,2.1);heat=mat('Нагреватель',(1,.19,.018),0,.4,5);paper=mat('Крафт',(.58,.34,.15));green=mat('Готовность',(.08,.75,.32),0,.4,2)
def bevel(o,r):
 if r:
  mod=o.modifiers.new('Радиус кромки','BEVEL');mod.width=r;mod.segments=4
  o.modifiers.new('Нормали','WEIGHTED_NORMAL')
def box(n,x,y,z,w,d,h,m,r=.006):
 b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z));o=b.context.object
 for v in o.data.vertices:
  v.co.x*=w;v.co.y*=d;v.co.z*=h
 bevel(o,r);return finish(o,n,m)
def cyl(n,x,y,z,r,h,m,axis='z',verts=32):
 b.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=h,location=(x,y,z));o=b.context.object
 o.rotation_euler=({'y':(pi/2,0,0),'x':(0,pi/2,0),'z':(0,0,0)})[axis]
 bevel(o,min(.002,h*.18,r*.16));return finish(o,n,m)
font=b.data.fonts.load('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
def letters(t,x,y,z,width,m,depth=.0004):
 cu=b.data.curves.new(t,'FONT');cu.font=font;cu.body=t;cu.align_x='CENTER';cu.align_y='CENTER';cu.extrude=depth
 o=b.data.objects.new(t,cu);coll.objects.link(o);o.rotation_euler.x=pi/2;o.location=(x,y,z);cu.size=.1;b.context.view_layer.update();factor=width/o.dimensions.x;cu.size*=factor;cu.materials.append(m);return o
def mesh(n,vs,fs,m):
 me=b.data.meshes.new(n);me.from_pydata(vs,[],fs);me.update();o=b.data.objects.new(n,me);return finish(o,n,m)
def frame(n,x,y,z,w,h,border,r,m):
 rings=[]
 for depth,inset in [(0,0),(0,border),(.033,border),(.033,0)]:
  pts=[];rr=max(.003,r-inset)
  for sx,sz,start in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
   for j in range(9):
    a=math.radians(start+j*90/8);pts.append((x+sx*(w/2-inset-rr)+rr*cos(a),y+depth,z+sz*(h/2-inset-rr)+rr*sin(a)))
  rings.extend(pts)
 fs=[(k*36+j,k*36+(j+1)%36,((k+1)%4)*36+(j+1)%36,((k+1)%4)*36+j) for k in range(4) for j in range(36)]
 o=mesh(n,rings,fs,m);bevel(o,.002);return o
def decal(n,file,verts):
 m=mat(n,(1,1,1),0,.45);nt=m.node_tree;sh=nt.nodes.get('Principled BSDF');im=nt.nodes.new('ShaderNodeTexImage');im.image=b.data.images.load(str(P/file),check_existing=True)
 sh.inputs['Specular IOR Level'].default_value=.15
 nt.links.new(im.outputs['Color'],sh.inputs['Base Color']);nt.links.new(im.outputs['Alpha'],sh.inputs['Alpha'])
 o=mesh(n,verts,[(0,1,2,3)],m);uv=o.data.uv_layers.new()
 for i,xy in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=xy
def front(n,f,x,y,z,w,h):decal(n,f,[(x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2)])
group('01  •  Корпус')
for x in [-.58,.58]:
 for y in [-.32,.32]:
  cyl('Опора',x,y,.015,.05,.03,rubber);cyl('Винт опоры',x,y,.047,.025,.045,steel)
box('Цоколь',0,0,.098,1.36,.86,.09,black,.03)
for sign in [-1,1]:
 x=sign*.673;box('Боковина',x,.006,1.035,.051,.886,1.83,red,.024)
 box('Сервисная дверь',sign*.695,0,1.04,.01,.811,1.33,red,.004)
 u=sign*.70001
 decal('Шелкография','side.png',[(u,-sign*.375,.42),(u,sign*.375,.42),(u,sign*.375,1.66),(u,-sign*.375,1.66)])
 for z in [.26,1.817]:
  box('Кассета вентиляции',sign*.695,0,z,.009,.73,.147,black)
  for j in range(7):
   for yy in [-.18,.18]:box('Жалюзи',sign*.699,yy,z-.057+j*.019,.002,.327,.008,black,.001)
 for zz in [.46,1.61]:
  for yy in [-.389,.389]:cyl('Крепёж двери',sign*.698,yy,zz,.009,.004,steel,'x',6)
box('Задняя стенка',0,.429,1.04,1.33,.042,1.81,black)
box('Крыша',0,.022,1.956,1.398,.852,.088,red,.04)
box('Световой короб',0,-.319,1.844,1.39,.18,.304,red,.045)
letters('ПИЦЦЕМАТ',-.113,-.439,1.846,.99,lamp,.005)
group('02  •  Камера приготовления')
box('Задник камеры',-.205,.169,1.185,.922,.025,1.02,steel)
for x in [-.63,-.43,-.16,.19]:
 box('Рейка рамы',x,.12,1.19,.028,.06,1.01,black)
 for z in [.79,1.14,1.6]:cyl('Болт М8',x,.085,z,.009,.009,steel,'y',6)
for z in [.716,1.68]:box('Поперечина',-.20,-.11,z,.91,.59,.041,steel)
for y in [-.317,-.005]:
 box('Лонжерон конвейера',-.197,y,.873,.90,.026,.067,steel)
 for x in [-.58,-.38,-.16,.08]:box('Стойка',x,y,.797,.025,.027,.149,steel)
for i in range(32):
 x=-.625+i*.027;cyl('Приводной ролик',x,-.159,.914,.013,.32,steel,'y')
 cyl('Подшипник',x,-.326,.914,.009,.008,black,'y')
for x in [-.53,-.35]:
 cyl('Направляющая каретки',x,.005,1.30,.013,.66,steel)
box('Траверса',-.44,-.086,1.428,.29,.26,.061,steel)
head=cyl('Дозатор',-.44,-.174,1.324,.055,.152,steel)
tip=cyl('Сопло',-.44,-.174,1.227,.023,.052,black)
for x in [-.55,-.41,-.27]:
 cyl('Бункер ингредиентов',x,-.06,1.556,.056,.17,milk);cyl('Крышка бункера',x,-.06,1.645,.061,.014,steel)
for x,y,d in [(-.173,-.030,.28),(.224,-.087,.43)]:box('Щека термокамеры',x,y,1.16,.027,d,.46,steel)
box('Свод печи',.026,-.086,1.371,.43,.44,.155,steel,.018)
for y in [-.25,-.13,-.01,.10]:cyl('ИК-излучатель',.026,y,1.284,.009,.36,heat,'x')
glass=mat('Закалённое стекло',(.80,.96,.93),0,.07)
nt=glass.node_tree;sh=nt.nodes.get('Principled BSDF');mix=nt.nodes.new('ShaderNodeMixShader');tr=nt.nodes.new('ShaderNodeBsdfTransparent');mix.inputs[0].default_value=.035;nt.links.new(tr.outputs[0],mix.inputs[1]);nt.links.new(sh.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
box('Смотровое стекло',-.207,-.410,1.208,.902,.006,.985,glass).visible_shadow=False
frame('Уплотнитель окна',-.206,-.436,1.208,.954,1.035,.037,.064,black)
box('Линейный свет',-.21,-.343,1.66,.77,.024,.014,lamp)
group('03  •  Панель заказа')
box('Консоль',.475,-.35,1.205,.43,.164,1.045,black,.034)
box('Терминал NFC',.445,-.437,.825,.19,.023,.139,rubber,.011)
box('LED оплаты',.445,-.448,.784,.094,.003,.006,green)
group('04  •  Выдача')
box('Нижняя панель слева',-.414,-.36,.42,.558,.142,.57,milk,.029)
box('Нижняя панель справа',.581,-.36,.42,.22,.142,.57,milk,.024)
for z,h in [(.20,.13),(.651,.11)]:box('Облицовка выдачи',.167,-.36,z,.64,.142,h,milk,.019)
frame('Порт выдачи',.166,-.441,.425,.65,.366,.038,.045,black)
box('Лоток',.166,-.12,.282,.59,.596,.027,steel)
for x in [-.129,.461]:box('Стенка лотка',x,-.13,.442,.014,.58,.32,black)
box('Ячейка выдачи',.166,.152,.44,.59,.027,.32,black)
for j in range(12):box('Вытяжка',.582,-.433,.27+j*.016,.15,.004,.007,black,.002)
carton=box('Коробка',.166,-.195,.325,.359,.355,.056,paper,.003)
lid=box('Крышка коробки',.166,-.195,.358,.365,.36,.011,milk,.002)
stamp=letters('ПИЦЦЕМАТ',.166,-.375,.324,.179,red)
group('05  •  Продукт и цикл')
def food(n,c1,c2,scale):
 m=mat(n,c1,0,.39);nt=m.node_tree;noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.25;r.color_ramp.elements[0].color=(*c1,1);r.color_ramp.elements[1].position=.71;r.color_ramp.elements[1].color=(*c2,1);nt.links.new(noise.outputs['Fac'],r.inputs[0]);sh=nt.nodes.get('Principled BSDF');nt.links.new(r.outputs[0],sh.inputs['Base Color']);bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Distance'].default_value=.0015;nt.links.new(noise.outputs['Fac'],bp.inputs['Height']);nt.links.new(bp.outputs[0],sh.inputs['Normal']);return m
crust=food('Тесто',(.19,.064,.013),(.96,.61,.27),8);cheese=food('Моцарелла',(.8,.25,.035),(1,.82,.39),12);salami=food('Салями',(.35,.028,.009),(.82,.22,.041),8)
pizza=cyl('Основа пиццы',-.44,-.164,.943,.146,.026,crust,verts=80)
def attach(o,parent):
 b.context.view_layer.update();o.parent=parent;o.matrix_parent_inverse=parent.matrix_world.inverted()
attach(cyl('Моцарелла',-.44,-.164,.958,.133,.008,cheese,verts=80),pizza)
pieces=[]
for i in range(14):
 a=i*2.4;r=.028*math.sqrt(i);o=cyl('Пепперони',-.44+r*cos(a),-.164+r*sin(a),.966,.018,.005,salami);attach(o,pizza);pieces.append(o)
def animate(o,path,keys):
 for f,v in keys:setattr(o,path,v);o.keyframe_insert(data_path=path,frame=f)
for o in [tip,head]:
 x,y,z=o.location;animate(o,'location',[(1,(x,y,z)),(32,(x,y,z)),(49,(x,y,z-.19)),(65,(x,y,z-.19)),(82,(x,y,z))])
for i,o in enumerate(pieces):animate(o,'scale',[(1,(0,0,0)),(46+i,(0,0,0)),(48+i,(1,1,1))])
animate(pizza,'location',[(1,(-.44,-.164,.943)),(75,(-.44,-.164,.943)),(110,(.025,-.164,.943)),(156,(.025,-.164,.943)),(177,(.025,.105,.943)),(193,(.166,.195,.322)),(202,(.166,.195,.322)),(221,(.166,-.195,.322))])

for o in [carton,lid,stamp]:
 x,y,z=o.location;animate(o,'location',[(1,(x,y+.39,z)),(192,(x,y+.39,z)),(221,(x,y,z)),(240,(x,y,z))])
for f,t in [(1,'Выбор пиццы'),(18,'Оплата NFC'),(34,'Дозирование'),(76,'Конвейер'),(110,'Выпечка'),(157,'Упаковка'),(194,'Выдача')]:s.timeline_markers.new(t,frame=f)
for i in range(4):
 x=.372+i*.046;o=box('Подтверждение оплаты',x,-.45,.784,.033,.001,.006,green);animate(o,'scale',[(1,(0,0,0)),(18+i*2,(1,1,1))])
# A scene property selects the toppings, including during timeline playback.
s.frame_set(1)
s['Рецепт']=1
s.id_properties_ui('Рецепт').update(min=0,max=5,description='0 Маргарита, 1 Пепперони, 2 Четыре сыра, 3 Грибная, 4 С ветчиной, 5 Острая')
spinach=food('Базилик',(.026,.085,.008),(.15,.43,.045),6)
mushroom=food('Шампиньон',(.35,.25,.16),(.87,.75,.51),6)
ham=food('Ветчина',(.67,.18,.13),(.96,.54,.42),8)
mozz=food('Сырные островки',(.90,.64,.20),(1,.92,.72),7)
def recipe_filter(obj,expression):
 for path in ['hide_render','hide_viewport']:
  drv=obj.driver_add(path).driver
  var=drv.variables.new();var.name='recipe';var.type='SINGLE_PROP'
  var.targets[0].id_type='SCENE';var.targets[0].id=s;var.targets[0].data_path='["Рецепт"]'
  drv.expression=expression
for o in pieces:recipe_filter(o,'recipe != 1 and recipe != 5')
for i in range(10):
 a=i*2.4;r=.033*math.sqrt(i+1);x=-.44+r*cos(a);y=-.164+r*sin(a)
 for name,material,rx,ry,selector in [('Лист базилика',spinach,.017,.007,'recipe != 0 and recipe != 5'),('Сыр',mozz,.020,.014,'recipe != 2 and recipe != 0'),('Гриб',mushroom,.021,.012,'recipe != 3'),('Ветчина',ham,.018,.012,'recipe != 4')]:
  if material==ham:o=box(name,x,y,.967,2*rx,2*ry,.005,material,.002)
  else:
   o=cyl(name,x,y,.968,.016,.005,material);o.scale.x=rx/.016;o.scale.y=ry/.016
  o.rotation_euler.z=a;attach(o,pizza);v=tuple(o.scale)
  animate(o,'scale',[(1,(0,0,0)),(46+i,(0,0,0)),(48+i,v)])
  recipe_filter(o,selector)
for o in b.data.objects:
 if o.name.startswith('Приводной ролик'):
  animate(o,'rotation_euler',[(74,(pi/2,0,0)),(110,(pi/2,-12*pi,0))])
group('05b  •  Подъёмник и упаковка')
for x in [-.035,.365]:
 cyl('Колонна лифта',x,.26,.625,.014,.706,steel)
 cyl('Втулка каретки',x,.26,.872,.025,.06,black)
lift=box('Подъёмная платформа',.166,.177,.906,.373,.343,.023,steel)
animate(lift,'location',[(1,(.166,.177,.906)),(176,(.166,.177,.906)),(193,(.166,.177,.307)),(223,(.166,.177,.307)),(240,(.166,.177,.906))])
# A hinged lid stays upright at loading and folds over the boxed pizza.
hinge=b.data.objects.new('Петля крышки',None);coll.objects.link(hinge);hinge.location=(.166,.375,.353)
lid.animation_data_clear();lid.location=(.166,.195,.358);attach(lid,hinge)
animate(hinge,'rotation_euler',[(1,(-pi/2,0,0)),(192,(-pi/2,0,0)),(202,(0,0,0))])
animate(hinge,'location',[(1,(.166,.375,.353)),(202,(.166,.375,.353)),(221,(.166,-.015,.353))])
for o in [carton,stamp]:
 x,y,z=o.location
 # Match transport of the package after the lid has closed.
 y=(-.195 if o==carton else -.375)
 animate(o,'location',[(192,(x,y+.39,z)),(202,(x,y+.39,z)),(221,(x,y,z))])
carton.location=(.166,.195,.303);carton.scale.z=.18
for f in [1,192,202,221,240]:
 s.frame_set(f);carton.location.z=.303;carton.keyframe_insert(data_path='location',frame=f)
for dx,dy,w,d in [(0,.174,.356,.008),(0,-.174,.356,.008),(-.176,0,.008,.342),(.176,0,.008,.342)]:
 wall=box('Фальц коробки',.166+dx,.195+dy,.327,w,d,.05,paper,.001)
 animate(wall,'location',[(1,(.166+dx,.195+dy,.327)),(202,(.166+dx,.195+dy,.327)),(221,(.166+dx,-.195+dy,.327))])
shutter=box('Защитная шторка',.166,-.399,.608,.571,.013,.32,black)
animate(shutter,'location',[(1,(.166,-.399,.61)),(30,(.166,-.399,.61)),(65,(.166,-.399,.425)),(186,(.166,-.399,.425)),(208,(.166,-.399,.61))])
animate(shutter,'scale',[(1,(1,1,.10)),(30,(1,1,.10)),(65,(1,1,1)),(186,(1,1,1)),(208,(1,1,.10))])
group('05c  •  Состояния терминала')
for start,end,title in [(18,33,'Оплачено'),(34,75,'Начинка'),(76,109,'Подача'),(110,156,'Выпечка'),(157,193,'Упаковка'),(194,240,'Готово')]:
 panel=box('Статус заказа',.472,-.438,1.605,.35,.004,.094,black,.003)
 title_obj=letters(title,.472,-.442,1.605,.246,lamp)
 for item in [panel,title_obj]:
  animate(item,'scale',[(1,(0,0,0)),(start-1,(0,0,0)),(start,(1,1,1)),(end,(1,1,1)),(end+1,(0,0,0))])
exec(compile((P/'detailing.py').read_text(),str(P/'detailing.py'),'exec'))
group('06  •  Студия')
box('Циклорама',0,0,-.055,200,200,.11,mat('Фон',(.29,.267,.266)),0)
def light(n,pos,power,size,col,target):
 data=b.data.lights.new(n,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=col
 o=b.data.objects.new(n,data);coll.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
light('Софтбокс',(-2.6,-3.3,4),410,3,(1,.91,.83),(0,0,1))
light('Заполнение',(2,-2,2.8),245,2,(.86,.92,1),(0,0,1))
light('Контур',(-.4,2,3.8),420,2,(1,.93,.85),(0,0,1))
light('Подсветка витрины',(-.42,-.35,1.61),2.7,.32,(1,.88,.72),(-.32,0,.9))
light('Жар печи',(.03,-.12,1.28),4.4,.16,(1,.185,.021),(.03,-.17,.92))
light('Подсветка выдачи',(.16,-.355,.562),2.8,.18,(1,.48,.18),(.16,-.19,.31))
light('Отражатель витрины',(.15,-.366,1.51),1.4,.15,(1,.92,.78),(-.49,-.13,1.16))
# A neutral cove remains in frame with the low, nearly horizontal camera.
cove=[(1.7,-.002)]+[(2.0+1.6*math.sin(j*pi/64),1.6*(1-math.cos(j*pi/64))-.002) for j in range(33)]+[(3.6,20)]
backdrop=mesh('Студийный циклорамный фон',[(x,y,z) for y,z in cove for x in (-30,30)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(cove)-1)],b.data.materials['Фон'])
for polygon in backdrop.data.polygons:polygon.use_smooth=True
light('Фоновый софтбокс',(0,.8,4.2),210,4,(.93,.89,1),(0,3.55,1.68))
light('Блик на металле',(-.32,-.366,1.20),1.9,.13,(.94,.97,1),(.1,.09,1.24))
s.world=b.data.worlds.new('Студия');s.world.color=(.17,.155,.145)
def cam(n,pos,scale):
 b.ops.object.camera_add(location=pos);o=b.context.object;o.name=n;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler();o.data.type='ORTHO';o.data.ortho_scale=scale;return o
hero=cam('Вид по референсу',(-2.15,-5.15,1.49),2.42)
hero.data.type='PERSP';hero.data.lens=70;hero.data.sensor_width=36
iso=cam('Изометрия 45°',(-4,-4,5),2.73)
s.camera=hero;s.name='Рабочий цикл';s.frame_end=240;s.frame_set(1)
s.render.engine='CYCLES';s.cycles.samples=36
s.cycles.use_denoising=False;s.cycles.sample_clamp_indirect=2.3
s.render.resolution_x=1140;s.render.resolution_y=1000;s.render.resolution_percentage=100
s.view_settings.look='AgX - Medium High Contrast'
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.color_type='MATERIAL';area.spaces.active.shading.type='MATERIAL'
b.data.texts.load(str(P/"pizzemat_controls.py"))
# The second scene keeps the advertising pose editable without changing the order cycle.
work=s
b.ops.scene.new(type='FULL_COPY')
s=b.context.scene;s.name='Каталожный кадр';s.frame_set(221)
def copy_of(original):
 return next(o for o in s.objects if o.name.startswith(original.name+'.') and o.type==original.type)
hero=s.camera
iso=copy_of(iso)
pizza=copy_of(pizza);tip=copy_of(tip);head=copy_of(head)
for obj in [pizza,tip,head]:
 obj.animation_data_clear()
pizza.location=(-.378,-.204,.943)
for obj in [tip,head]:obj.location.z-=.12
for c in s.collection.children:
 if c.name.startswith('05c'):c.hide_render=True
coll=next(c for c in s.collection.children if c.name.startswith('05  '))
# Radial mesh with an uneven, puffed rim. UVs follow the top of the crust.
def baked_pizza(x,y,z,r,recipe):
 count=104;vs=[(x,y,z+.012)];uvs=[(.5,.5)];fs=[]
 for j,(radius,height) in enumerate([(.35,.012),(.76,.013),(.85,.018),(.92,.027),(.976,.02),(1,.008),(.96,0)]):
  for k in range(count):
   a=2*pi*k/count
   edge=1+.016*sin(7*a+.4)+.011*cos(13*a)
   rr=radius*edge
   vs.append((x+r*rr*cos(a),y+r*rr*sin(a),z+height+.0022*radius*(sin(9*a)+.46*cos(15*a))))
   uvs.append((.5+.465*radius*cos(a),.5+.465*radius*sin(a)))
   if j==0:fs.append((0,1+k,1+(k+1)%count))
   else:fs.append((1+(j-1)*count+k,1+j*count+k,1+j*count+(k+1)%count,1+(j-1)*count+(k+1)%count))
 obj=mesh('Пицца из печи',vs,fs,None);m=mat('Запечённая начинка',(.7,.3,.06),0,.41)
 tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=b.data.images.load(str(P/'menu-atlas.png'),check_existing=True)
 sh=m.node_tree.nodes.get('Principled BSDF');m.node_tree.links.new(tex.outputs['Color'],sh.inputs['Base Color'])
 obj.data.materials.append(m)
 uv=obj.data.uv_layers.new()
 for face in obj.data.polygons:
  face.use_smooth=True
  for li in face.loop_indices:
   u,v=uvs[obj.data.loops[li].vertex_index]
   uv.data[li].uv=((recipe%2+u)/2,(2-recipe//2+v)/3)
 return obj
baked_pizza(-.378,-.204,.953,.139,2)
baked_pizza(.036,-.129,.959,.139,1)
baked_pizza(.166,-.191,.32,.151,0)
copy_of(lid).hide_render=True
for i in range(23):
 a=i*2.4;radius=.015*(i/23)
 strip=box('Падающий сыр',-.427+radius*cos(a),-.181+radius*sin(a),1.076-i*.0046,.003,.003,.012,mozz,.001)
 strip.rotation_euler.y=.49*sin(a)
# Store both scenes, with the working animation selected on opening.
b.context.window.scene=work
b.context.preferences.filepaths.save_version=0
b.ops.file.pack_all()
b.ops.wm.save_as_mainfile(filepath=str(P/'Пиццемат.blend'),compress=True)
if "--model-only" in __import__("sys").argv: raise SystemExit(0)
b.context.window.scene=s
import sys
preview='--preview' in sys.argv
for camera,file in [(hero,'studio'),(iso,'isometric')]:
 s.camera=camera
 s.render.resolution_x,s.render.resolution_y=(1140,1000) if camera==hero else (1000,1000)
 if preview:s.render.resolution_percentage=50;s.cycles.samples=5
 s.render.image_settings.file_format='PNG' if preview else 'JPEG'
 s.render.image_settings.quality=98
 s.render.filepath='/tmp/'+file+'-preview.png' if preview else str(P/(file+'.jpg'))
 b.ops.render.render(write_still=True)
 if preview:break
