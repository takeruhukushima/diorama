"""// MAGI"""

from craft import books, roll
from studio import cos, pi, rand, sin, tau


def open_book(parent, name, center, size, illustrations, rot=(0,0,0)):
    book = parent.child(name,center,rot)
    width, depth = size
    for sign, drawing in zip([-1,1],illustrations):
        book.box((sign*width*.25,0,.013),(width*.499,depth,.026),'cover',.006)
        for index in range(6):
            height = .032 + index*.009
            extent = width*(.469 + rand(-.006,.005))
            def sheet(across, along):
                fraction = across if sign == 1 else 1-across
                bend = .034*sin(pi*fraction)**.725 + .017*(sin(pi*fraction*1.7))
                return (sign * (fraction*extent+.004),depth*(along-.5)*.957,
                        height + (index+1)/6*(bend+.008*fraction+.009*along))
            book.grid(20, 2, sheet, drawing if index==5 else 'paper',smooth=True)
            for edge in [0,1]:
                book.tube([sheet(step/18,edge) for step in range(19)],.0045,'linen' if index%2 else 'sand',5)
            outer = int(sign == 1)
            book.rod(sheet(outer,0),sheet(outer,1),.005,'cream',6)
    book.rod((0,-depth*.49,.053),(0,depth*.49,.053),.022,'leather')
    return book


def documents(parent, center, size, amount, angle, name='documents', tied=True):
    packet = parent.child(name,center,(0,0,angle))
    width, depth = size
    for index in range(amount):
        shade = ['linen','paper','cream','paper'][index%4]
        packet.box((rand(-.012,.012),rand(-.017,.016),.006+index*.0105),(width,depth,.0105),shade,.003,(0,0,rand(-.07,.07)))
    height = .011+amount*.0105
    if tied:
        for sign in [-1,1]:
            packet.tube([(sign*(width*.5+.019),-.08,.007),(sign*(width*.5+.019),-.08,height),
                         (0,-.08,height),(0,sign*(depth*.5+.016),height),
                         (0,sign*(depth*.5+.016),.004)],.007,'leather',6)
            packet.tube([(0,-.08,height),(sign*.076,-.02,height+.02),(sign*.117,-.066,height+.021),
                         (sign*.028,-.078,height+.015),(0,-.08,height+.011),(sign*.12,-.169,height+.009)],.006,'leather',6,4)
        packet.ball((0,-.08,height+.017),(.035,.031,.014),'oxblood',12,7)
    return packet


def bookrest(frame):
    lectern = frame.child('reading_stand', (3.012, 6.102, .012),(0,0,.199))
    lectern.box((0,0,.054),(.765,.334,.108),'umber',.023)
    lectern.box((0,0,.114),(.638,.264,.031),'walnut',.011)
    for sign in [-1,1]:
        lectern.box((sign*.246,.042,.326),(.066,.072,.476),'walnut',.009)
    top = lectern.child('bookrest',(0,0,.526),(.369,0,0))
    top.box((0,0,0),(1.084,.813,.055),'walnut',.014)
    top.box((0,-.394,.049),(1.082,.037,.085),'table',.006)
    open_book(top,'botanical_folio',(0,.014,.031),(.978,.719),('botany','astronomy'))
    top.rod((.406,-.321,.134),(.412,.14,.133),.022,'straw',16,rim=.005)
    top.rod((.412,.14,.133),(.412,.235,.133),.023,'sumi',12,top=.002)
    books(frame,'floor_books',(2.068,5.45,.011),.858,.595,3,-1.039,True)
    documents(frame,(3.789,6.112,.012),(.633,.688),9,-.249,'loose_sheets',False)


def microscope(parent):
    scope = parent.child('microscope',(.357,.634,.004),(0,0,.423))
    for sign in [-1,1]:
        scope.box((sign*.133,-.014,.035),(.091,.382,.067),'umber',.019,(0,0,sign*.186))
        scope.box((sign*.133,-.014,.072),(.079,.362,.023),'bronze',.009,(0,0,sign*.186))
    scope.box((0,.158,.058),(.322,.123,.092),'umber',.019)
    scope.cyl((0,.148,.127),.102,.102,'bronze',24,rim=.013)
    scope.tube([(0,.15,.112),(0,.174,.223),(0,.244,.427),(0,.206,.594),(0,.118,.701),(0,.004,.723)],
               [.052,.05,.034,.036,.048,.038],'bronze',13,6)
    scope.tube([(-.044,.15,.119),(-.044,.188,.269),(-.042,.245,.453),(-.042,.182,.593),(-.042,.099,.675)],
               .008,'brass',6,6)
    scope.box((0,-.032,.335),(.309,.327,.039),'antique_gold',.008)
    scope.box((0,-.033,.356),(.273,.291,.011),'iron',.004)
    scope.box((0,-.047,.364),(.161,.069,.009),'mirror',.002)
    for sign in [-1,1]:
        scope.rod((sign*.114,.057,.367),(sign*.073,-.048,.371),.008,'gilt',8)
        scope.ball((sign*.114,.057,.376), .013,'brass',8,5)
    scope.rod((0,.134,.125),(0,-.065,.155),.019,'iron')
    mirror = scope.child('reflector',(0,-.046,.169),(.541,0,0))
    mirror.cyl((0,0,0),.103,.03,'bronze',26,rim=.009)
    mirror.cyl((0,0,.017),.089,.009,'mirror',24,rim=.002)
    mirror.ring((0,0,.019),.094,.006,'gold')
    barrel = scope.child('optical_tube',(0,-.041,.498),(-.083,0,0))
    barrel.lathe((0,0,0),[(0,0),(.063,0),(.079,.029),(.076,.073),(.07,.093),(.07,.361),(.084,.383),
                          (.084,.407),(.046,.412),(.046,.535),(.059,.547),(.059,.57),(0,.571)],'brass',36)
    for height, radius, mat in [(.04,.077,'gold'),(.066,.078,'antique_gold'),(.332,.072,'bronze'),(.38,.085,'brushed'),
                                (.405,.083,'gold'),(.514,.047,'bronze'),(.565,.062,'antique_gold')]:
        barrel.ring((0,0,height),radius,.006,mat)
    barrel.cyl((0,0,.573),.048,.013,'black',24,rim=.003)
    barrel.cyl((0,0,.582),.032,.003,'deep',20)
    for angle in [-.679,0,.653]:
        lens = barrel.child('objective',(0,0,.019),(angle,0,0))
        lens.cyl((0,0,-.061),.028,.119,'brushed',16,rim=.004)
        lens.cyl((0,0,-.117),.027,.028,'black',16,rim=.004)
        lens.ring((0,0,-.106),.028,.005,'gold',sides=16)
    scope.rod((-.141,.07,.729),(.141,.07,.729),.025,'bronze')
    for sign in [-1,1]:
        scope.cyl((sign*.123,.07,.729),.066,.038,'bronze',24,(0,pi/2,0),rim=.007)
        scope.cyl((sign*.149,.07,.729),.046,.013,'brushed',20,(0,pi/2,0),rim=.004)
        scope.cyl((sign*.159,.07,.729),.017,.018,'antique_gold',16,(0,pi/2,0))


def atlas(parent):
    globe = parent.child('globe',(1.13,.697,.004),(0,0,-.074))
    globe.lathe((0,0,0),[(0,.001),(.174,.001),(.18,.021),(.17,.033),(.145,.042),(.144,.055),
                         (.081,.069),(.052,.095),(.031,.141),(.044,.164),(.047,.191),(0,.196)],'walnut',36)
    for radius, level in [(.165,.035),(.141,.053),(.045,.145),(.047,.178)]:
        globe.ring((0,0,level),radius,.006,'brass')
    globe.ring((0,0,.474),.293,.014,'antique_gold',(pi/2,0,0),54)
    globe.ring((0,0,.474),.303,.004,'gilt',(pi/2,0,0),54,5)
    for index in range(36):
        phase = tau*index/36
        globe.ball((.296*cos(phase),-.013,.474+.296*sin(phase)),.0037,'gold',5,3)
    earth = globe.child('terrestrial_sphere',(0,0,.474),(0,.382,0))
    earth.rod((0,0,-.311),(0,0,.321),.014,'brass')
    earth.ball((0,0,.32),.022,'brushed',10,5)
    earth.ball((0,0,0),.25,'atlas',64,36,(0,0,-.753))
    earth.ring((0,0,0),.252,.004,'bronze',sides=52)


def tea_service(parent):
    service = parent.child('tea_ceremony',(-1.17,.613,.004))
    service.lathe((0,0,0),[(0,0),(.135,0),(.141,.026),(.134,.043),(.204,.078),(.243,.12),
                           (.261,.225),(.257,.289),(.267,.302),(.265,.314),(.246,.314),(.239,.289),
                           (.234,.193),(.17,.092),(.093,.066),(0,.061)],'tea_glaze',40)
    service.ring((0,0,.309),.261,.008,'brushed',sides=40)
    service.ring((0,0,.036),.14,.005,'glaze')
    service.cyl((0,0,.226),.238,.013,'tea',40,rim=.004)
    whisk = service.child('bamboo_whisk',(.513,.067,.001))
    whisk.lathe((0,0,0),[(0,.003),(.079,.003),(.076,.079),(.072,.184),(.081,.219),(.112,.296),(.095,.299),(.07,.263)],'straw',28)
    for row in range(4):
        whisk.ring((0,0,.205+.008*row),.079,.006,'leather')
    for row in range(2):
        for index in range(35):
            angle = index*tau/35 + row*.17
            radius = rand(.169,.193)-.08*row
            height = rand(.58,.656) - row*.052
            whisk.tube([(length*cos(angle),length*sin(angle),level) for length,level in
                        [(.072,.222),(.102-.038*row,.327),(radius,.518),(radius-.021,height),(radius-.046,height-.018)]],
                       [.006,.006,.005,.004,.002],'pinewood' if index%3 else 'straw',5,3)
    dish = service.child('teacup',(-.187,-.646,0))
    dish.lathe((0,0,0),[(0,0),(.156,0),(.234,.042),(.252,.075),(.239,.09),(.195,.067),(.145,.043),(0,.04)],'tea_glaze',32)
    dish.ring((0,0,.083),.244,.009,'gold')
    dish.lathe((0,0,.042),[(0,0),(.068,0),(.081,.024),(.091,.106),(.085,.119),(.077,.113),(.071,.068),(0,.039)],'porcelain',24)
    dish.ring((0,0,.123),.09,.007,'denim')
    dish.cyl((0,0,.145),.078,.005,'tea',24)
    service.rod((.076,-.436,.034),(.642,-.731,.036),.013,'straw',9)
    service.ball((.648,-.737,.034),(.084,.032,.019),'honey',12,6,(0,0,-.51))


def paper_fan(parent):
    fan = parent.child('folding_fan',(-1.069,-1.003,.046),(.121,0,-.181))
    def point(index, radius):
        angle = .358 + index * 2.46 / 22
        return (radius*cos(angle), radius*sin(angle), (.015 if index%2 else -.016) * radius/.435)
    for index in range(22):
        fan.put([point(index,.145),point(index,.461),point(index+1,.461),point(index+1,.145)],
                [(0,1,2,3)],'cream' if index%2 else 'paper')
        if index%2==0:
            fan.rod((0,0,0),point(index,.454),.0065,'straw',6)
    for index in [0,22]:
        fan.rod(point(index,-.064),point(index,.482),.012,'honey',8)
    fan.cyl((0,0,.009),.021,.024,'brass',12)


def desk(frame):
    desk = frame.child('writing_desk',(5.552,4.193,0))
    for sign in [-1,1]:
        for end in [-1,1]:
            desk.box((sign*1.435,end*.937,.353),(.157,.153,.679),'walnut',.019)
            desk.box((sign*1.435,end*.937,.054),(.179,.172,.096),'ebony',.013)
            desk.box((sign*1.435,end*.937,.658),(.183,.178,.18),'table',.018)
            desk.cyl((sign*1.435,end*1.026,.625),.019,.009,'bronze',12,(pi/2,0,0))
        desk.box((sign*1.43,0,.659),(.089,1.916,.117),'umber',.007)
        desk.box((0,sign*.945,.66),(2.841,.094,.121),'table',.009)
    desk.box((0,0,.75),(3.368,2.286,.135),'table',.024)
    for row in range(4):
        desk.box((0,(row-1.5)*.568,.813),(3.352,.567,.031),'table',.006)
    worktop = desk.child('desktop',(0,0,.83))
    microscope(worktop)
    atlas(worktop)
    tea_service(worktop)
    paper_fan(worktop)
    documents(worktop,(-.348,-.161,.004),(.609,.547),13,-.153)
    open_book(worktop,'field_notes',(.462,-.639,.002),(1.023,.723),('botany','astronomy'),(0,0,-.033))
    scrolls = worktop.child('scrolls',(1.311,-.318,.104),(0,0,.059))
    roll(scrolls,(-.1,-.052,0),.757,.096)
    roll(scrolls,(.103,.044,0),.736,.096,0,'flax')
    bookrest(frame)


"""// /MAGI"""
