"""Industrial trim, food stations and printed artwork for the vending machine."""
def tubing(name, points, radius, material):
    curve = b.data.curves.new(name, 'CURVE')
    curve.dimensions = '3D'
    curve.resolution_u = 8
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    spline = curve.splines.new('BEZIER')
    spline.bezier_points.add(len(points)-1)
    for vertex, pos in zip(spline.bezier_points, points):
        vertex.co = pos
        vertex.handle_left_type = vertex.handle_right_type = 'AUTO'
    obj = b.data.objects.new(name, curve)
    coll.objects.link(obj)
    curve.materials.append(material)
    return obj

def rolled_panel(name, x, y, z, w, h, depth, rad, material):
    outline = []
    for sx, sz, angle in [(1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)]:
        for i in range(13):
            a = math.radians(angle + 90*i/12)
            outline.append((sx*(w/2-rad)+rad*cos(a), sz*(h/2-rad)+rad*sin(a)))
    vs=[(x+u, y+offset, z+v) for offset in [0,depth] for u,v in outline]
    count=len(outline)
    fs=[tuple(range(count)),tuple(reversed(range(count,2*count)))]
    fs.extend((i,i+count,(i+1)%count+count,(i+1)%count) for i in range(count))
    panel=mesh(name,vs,fs,material)
    bevel(panel,.003)
    return panel

def trim_screws(xs,zs,y):
    for x in xs:
        for z in zs:
            cyl('Винт с шайбой',x,y,z,.007,.004,steel,'y')
            box('Шлиц',x,y-.0023,z,.007,.0008,.0016,rubber,0)

group('07  •  Эмаль, уплотнения и маркировка')
enamel = red.node_tree.nodes.get('Principled BSDF')
enamel.inputs['Coat Weight'].default_value=.29
enamel.inputs['Coat Roughness'].default_value=.19
maroon=mat('Красная подложка вывески',(.20,.004,.002),.34,.26)
shadowsteel=mat('Воронёная сталь',(.078,.079,.075),.8,.26)
copper=mat('Медь нагревателя',(.52,.18,.035),.8,.23)
warn=mat('Предупреждающая эмаль',(1,.58,.007),.09,.27)
rolled_panel('Радиусная маска вывески',0,-.433,1.838,1.389,.323,.082,.070,red)
face=b.data.objects.get('ПИЦЦЕМАТ')
face.location=(-.152,-.444,1.845)
face.data.shear=.105
face.scale=(.923,1.30,1)
face.data.bevel_depth=.0018
face.data.bevel_resolution=3
back=face.copy();back.data=face.data.copy();back.data.materials.clear();back.data.materials.append(maroon)
back.name='Литеры • красный борт';back.location.y+=.007;back.data.extrude=.008
coll.objects.link(back)
tubing('Росчерк под логотипом',[(-.31,-.444,1.738),(-.155,-.444,1.752),(.04,-.444,1.751),(.119,-.444,1.742)],.0035,lamp)
front('Пицца со стекающим сыром','pizza-sign.png',.496,-.449,1.831,.388,.284)
front('Деколь нижней двери','takeaway-print.png',-.409,-.434,.412,.493,.393)
for x in [-.657,.663]:
    box('Окрашенная стойка фасада',x,-.393,1.211,.064,.073,1.033,red,.019)
frame('Рамка из эмалированного металла',-.206,-.428,1.208,.972,1.061,.028,.080,red)
frame('Накладка с зеркальной фаской',-.206,-.439,1.208,.956,1.042,.006,.066,steel)
trim_screws([-.65,-.176,.497,.651],[.184,.663],-.434)
for side in [-1,1]:
    for z in [.49,1.58]:
        cyl('Петля сервисного люка',side*.691,.391,z,.009,.075,steel)
        cyl('Головка замка',side*.696,-.376,z,.015,.006,steel,'x')
        box('Скважина замка',side*.6996,-.376,z,.0006,.002,.011,rubber,0)
for i in range(3):
    box('Перемычка жалюзи',.53+i*.05,-.436,.355,.006,.003,.198,milk,.001)
rolled_panel('Посадочная рамка дисплея',.472,-.433,1.305,.387,.756,.012,.024,rubber)
front('Дисплей под антибликовым стеклом','menu.png',.472,-.435,1.306,.355,.718)
frame('Хромированная окантовка POS',.445,-.449,.825,.196,.146,.006,.018,steel)
rolled_panel('Рамка считывателя',.602,-.437,.827,.07,.111,.011,.008,steel)
box('Приёмник карты',.602,-.444,.839,.049,.008,.021,rubber,.002)
box('Считывающая головка',.602,-.449,.822,.035,.002,.010,black,.001)
for i in range(3):
    pts=[(.447+(.012+i*.01)*cos(a),-.4498,.841+(.012+i*.01)*sin(a)) for a in [-1,-.65,-.3,0,.3,.65,1]]
    tubing('Пиктограмма NFC',pts,.00125,milk)
# The pane reflects at grazing angles, with clear transmission on the camera axis.
nt=glass.node_tree
mix=next(node for node in nt.nodes if node.type=='MIX_SHADER')
gloss=nt.nodes.new('ShaderNodeBsdfGlossy');gloss.inputs['Roughness'].default_value=.023
fresnel=nt.nodes.new('ShaderNodeFresnel');fresnel.inputs['IOR'].default_value=1.32
nt.links.new(gloss.outputs[0],mix.inputs[2])
# Trace reflections from the exterior interface of this thin, straight-through pane.
geometry=nt.nodes.new('ShaderNodeNewGeometry')
front_reflection=nt.nodes.new('ShaderNodeMath')
front_reflection.operation='MULTIPLY_ADD'
front_reflection.inputs[1].default_value=-1
front_reflection.inputs[2].default_value=1
nt.links.new(geometry.outputs['Backfacing'],front_reflection.inputs[0])
weight=nt.nodes.new('ShaderNodeMath');weight.operation='MULTIPLY'
nt.links.new(fresnel.outputs[0],weight.inputs[0]);nt.links.new(front_reflection.outputs[0],weight.inputs[1])
nt.links.new(weight.outputs[0],mix.inputs[0])
group('08  •  Оснастка линии')
# Back panelling, folded seams and plumbing add depth behind the moving carriage.
for x,w in [(-.55,.19),(-.316,.234),(-.067,.223),(.155,.156)]:
    box('Съёмная крышка привода',x,.138,1.25,w,.019,.76,shadowsteel,.006)
    trim_screws([x-w*.4,x+w*.4],[.944,1.57],.124)
for x in [-.595,-.565,-.29,-.252,.199]:
    cyl('Трубка подачи',x,.075,1.333,.009,.622,steel)
    for z in [1.08,1.37,1.575]:
        cyl('Обжимная муфта',x,.075,z,.014,.025,shadowsteel,verts=8)
for x in [-.54,-.342]:
    cyl('Винт каретки',x,-.13,1.36,.009,.488,steel)
    for i in range(14):cyl('Навивка винта',x,-.13,1.397+i*.012,.0108,.004,shadowsteel)
box('Салазки дозатора',-.416,-.227,1.298,.122,.102,.136,steel,.008)
trim_screws([-.46,-.372],[1.244,1.346],-.281)
for z in [1.253,1.286,1.319,1.352]:box('Ребро редуктора',-.416,-.28,z,.077,.006,.005,shadowsteel,.001)
for i in range(19):
    t=i/18
    pos=(-.594+.18*t,-.139-.038*t,1.577-.262*t**3)
    link=box('Звено кабелеукладчика',*pos,.017,.039,.020,black,.003)
    link.rotation_euler.y=math.atan(4.36*t*t)
    cyl('Палец цепи',pos[0],pos[1]-.02,pos[2],.0035,.003,steel,'y',16)
# Portion bins: folded lips, clear front shields and separate visible ingredients.
rng=random.Random(137)
for j,(z,ingredient) in enumerate([(1.187,'Шампиньоны'),(1.335,'Пепперони'),(1.483,'Сыр')]):
    x=-.566;y=-.238
    box('Полка бункера',x,y,z-.041,.161,.181,.009,steel,.002)
    box('Кассета с продуктом',x,y+.078,z+.006,.159,.012,.105,steel,.002)
    for dx in [-.079,.079]:
        box('Борт кассеты',x+dx,y,z+.01,.004,.172,.108,steel,.001)
    box('Экран бункера',x,y-.087,z+.012,.154,.002,.108,glass,.001)
    for dz in [-.038,.066]:box('Отбортовка кассеты',x,y-.088,z+dz,.163,.008,.005,steel,.001)
    for i in range(34):
        xx=x+rng.uniform(-.061,.061);yy=y+rng.uniform(-.064,.04);zz=z-.023+(i//10)*.017+rng.uniform(0,.01)
        if j==2:
            obj=box('Стружка моцареллы',xx,yy,zz,.032,.006,.006,mozz,.0016)
            obj.rotation_euler=(rng.random(),rng.uniform(-1,1),rng.uniform(-3,3))
        else:
            obj=cyl(ingredient,xx,yy,zz,.015 if j==0 else .019,.006,mushroom if j==0 else salami,verts=20)
            obj.rotation_euler=(rng.uniform(.4,1.4),rng.uniform(-1,1),rng.random()*pi)
rolled_panel('Панель стадий',-.206,-.378,1.587,.824,.133,.008,.016,black)
front('Пиктограммы цикла','process.png',-.206,-.379,1.587,.806,.131)
for x in [-.57,-.31,-.033,.174]:
    box('Кронштейн лонжерона',x,-.319,.849,.04,.031,.08,shadowsteel,.003)
    trim_screws([x],[.838,.869],-.337)
for x in [-.178,.223]:
    box('Косяк загрузочного проёма',x,-.300,1.112,.031,.039,.34,shadowsteel,.004)
box('Задняя стенка муфеля',.024,.078,1.14,.36,.027,.369,shadowsteel,.004)
for x in [-.146,.193]:
    for i in range(6):box('Штамповка муфеля',x,-.075,.977+i*.046,.016,.271,.011,copper,.004)
box('Шамотная плита',.026,-.05,.945,.355,.356,.023,mat('Шамот',(.36,.22,.115),.01,.71),.005)
box('Излучатель по передней кромке',.025,-.278,1.267,.335,.014,.012,heat,.005)
cyl('Контрольный ТЭН',.026,.04,1.045,.007,.31,heat,'x')
caution=mesh('Знак горячей поверхности',[(.005,-.308,1.348),(.071,-.308,1.348),(.038,-.308,1.405)],[(0,1,2)],warn)
letters('!',.038,-.309,1.374,.012,black)
trim_screws([-.155,.207],[1.328,1.424],-.308)
box('Светодиоды отсека выдачи',.166,-.354,.573,.474,.011,.008,heat,.003)
rolled_panel('Шильдик окна выдачи',.166,-.433,.643,.554,.080,.012,.018,black)
letters('Заберите пиццу   ↓',.166,-.436,.641,.403,lamp)
# Ink blocks are attached to the front folding panel, so they travel with the box.
s.frame_set(221)
frontwall=[o for o in s.objects if o.name.startswith('Фальц коробки') and o.location.y<-.3][0]
for side in [-1,1]:
    for i in range(4):
        ink=box('Шахматный принт',.166+side*(.112+i*.012),-.3745,.325+(i%2)*.009,.012,.0006,.009,red,0)
        attach(ink,frontwall)
s.frame_set(1)
group('09  •  Профили и теплоизоляция')
for sign in [-1,1]:
    for z in [.26,1.817]:
        for i in range(7):
            for y in [-.174,.174]:
                box('Отогнутая кромка жалюзи',.6996*sign,y,z-.058+i*.019,.0007,.298,.004,shadowsteel,.0003)
for y in [-.275,-.115]:
    box('Каркас печи',.026,y,1.304,.432,.019,.016,shadowsteel,.003)
for i in range(7):
    x=-.608+i*.114
    cyl('Ось ролика',x,-.336,.897,.005,.009,steel,'y',12)
box('Нижний отражатель выдачи',.16,-.325,.285,.55,.141,.009,shadowsteel,.003)

for x in [-.48,-.305,.055]:
    cyl('Распорная втулка',x,-.27,.812,.016,.095,steel)
    box('Башмак конвейера',x,-.27,.763,.072,.088,.023,shadowsteel,.004)
box('Мотор-редуктор конвейера',.095,-.176,.817,.124,.114,.082,black,.012)
for i in range(8):
    box('Ребро электродвигателя',.045+i*.013,-.179,.817,.005,.123,.082,shadowsteel,.002)
