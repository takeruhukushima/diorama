"""// MAGI"""

from craft import crest, roll
from studio import Vector, cos, material, pi, pick, rand, sin, tau
from study import open_book


def winding(parent, center, radius, height, turns, rot=(0,0,0)):
    spool = parent.child('copper_winding',center,rot)
    spool.cyl((0,0,0),radius*.87,height+.04,'iron',22,rim=.005)
    for sign in [-1,1]:
        spool.cyl((0,0,sign*height*.5),radius*1.193,.036,'iron',26,rim=.004)
        spool.ring((0,0,sign*(height*.5+.016)),radius*1.11,.004,'brass',sides=24)
    spool.cyl((0,0,0),radius*.224,height+.117,'brass',18,rim=.008)
    for turn in range(turns):
        level = (turns * -.5 + .5 + turn) * (height - .029) / turns
        spool.ring((0,0,level),radius*.922,(height-.029)/turns*.49,
                   'wire' if turn%5==0 else 'copper',sides=22,detail=6)
    return spool


def research(frame):
    machine = frame.child('dna_coil_device',(4.093,1.345,.011),(0,0,-.06))
    machine.box((0,0,.044),(1.414,.749,.083),'umber',.016)
    machine.box((0,0,.094),(1.352,.692,.052),'table',.01)
    machine.box((0,0,.122),(1.31,.651,.019),'walnut',.007)
    for side in [-1,1]:
        for end in [-1,1]:
            machine.ball((side*.613,end*.284,.137),(.023,.023,.012),'brass',9,5)
    helix = machine.child('double_helix',(.209,.032,.134),(0,0,-.154))
    def point(step, sign):
        phase = tau*2.052*step+.682
        return Vector((sign*.156*cos(phase),sign*.156*sin(phase),.016+step*1.298))
    for sign in [-1,1]:
        helix.tube([point(index/92,sign) for index in range(93)],.0175,'brass',7)
        for index in range(59):
            place = point(index/58,sign)
            shade = (('sapphire' if index%3 else 'denim') if sign==1 else ('brushed' if index%3 else 'enamel'))
            helix.ball(place,.026 if index%2 else .03,shade,10,6)
        for index in [0,1]:
            tip = point(index,sign)
            helix.ball(tip,.036,'gold',12,7)
            helix.cyl(tip,.017,.083,'brass',10,rim=.004)
    for index in range(21):
        start, end = point(index/20,-1), point(index/20,1)
        middle = .5*(start+end)
        helix.rod(start,middle,.0134,'enamel' if index%2 else 'brass',9)
        helix.rod(middle,end,.0134,'sapphire' if index%2 else 'denim',9)
        helix.ball(middle,.0155,'brushed',7,4)
    for side, depth, height in [(-.476,-.12,.354),(-.147,.18,.414)]:
        foot = machine.child('induction_coil',(side,depth,.13))
        foot.cyl((0,0,.033),.124,.066,'bronze',22,rim=.007)
        foot.cyl((0,0,.086),.093,.072,'black',22,rim=.005)
        winding(foot,(0,0,.094+height*.5),.097,height,16)
        foot.tube([(0,0,height+.141),(0,.01,height+.227),(-.094,.02,height+.254),
                   (-.149,.026,height+.201),(-.138,.029,.128),(-.148,.014,.038)],.008,'wire',7,4)
    for side, depth, height in [(.551,.169,.684),(.534,-.211,.52),(-.543,-.27,.224),(-.221,-.253,.181)]:
        foot = machine.child('brass_terminal',(side,depth,.13))
        foot.cyl((0,0,.027),.047,.054,'brass',18,rim=.007)
        foot.cyl((0,0,.054),.035,.02,'antique_gold',18,rim=.004)
        foot.rod((0,0,.06),(0,0,height),.012,'gold')
        for row in range(6):
            foot.ring((0,0,height-.16+row*.023),.045,.011,'wire',sides=14,detail=5)
        foot.ball((0,0,height),.023,'brass',10,6)
    for wire in [
        [(-.538,-.269,.35),(-.48,-.319,.324),(-.407,-.298,.211),(-.367,-.174,.153),(-.19,-.054,.157),(-.154,.151,.268)],
        [(-.217,-.25,.306),(-.13,-.257,.329),(-.084,-.228,.175),(.167,-.292,.16),(.372,-.242,.163),(.512,-.202,.21)],
        [(.543,.169,.815),(.55,.071,.903),(.541,-.081,.921),(.53,-.203,.836),(.534,-.214,.65)],
        [(-.149,.177,.73),(-.133,.125,.843),(.012,.115,.899),(.145,.127,.868)],
    ]:
        machine.tube(wire,.0075,'wire',7,5)
    for side in [-.294,-.129]:
        machine.cyl((side,-.205,.193),.059,.122,'iron',18,rim=.006)
        machine.ring((side,-.205,.248),.05,.007,'brass',sides=16)


def compass(tray):
    dial = tray.child('compass',(-.533,-.327,.015),(0,0,.137))
    dial.box((0,0,.069),(.674,.665,.141),'walnut',.019)
    dial.box((0,0,.136),(.697,.68,.041),'cedar',.011)
    dial.box((0,-.341,.082),(.29,.019,.07),'bronze',.008)
    dial.ring((0,-.37,.074),.051,.009,'black',(pi/2,0,0),stretch=(1.77,.63))
    dial.cyl((0,0,.184),.301,.069,'antique_gold',44,rim=.012)
    dial.cyl((0,0,.218),.27,.021,'paper',42,rim=.003)
    dial.ring((0,0,.229),.276,.018,'brushed',sides=44)
    dial.ring((0,0,.229),.213,.004,'bronze',sides=44)
    for index in range(32):
        phase = tau*index/32
        dial.rod((.229*cos(phase),.229*sin(phase),.233),(.254*cos(phase),.254*sin(phase),.233),.0039,'bronze',5)
        if index%4==0:
            dial.put([(0,0,.231),(.068*cos(phase+.23),.068*sin(phase+.23),.232),(.206*cos(phase),.206*sin(phase),.232),
                      (.068*cos(phase-.23),.068*sin(phase-.23),.232)],[(0,1,2),(0,2,3)],'sumi' if index%8==0 else 'sand')
    dial.rod((-.176,-.118,.245),(.176,.118,.245),.009,'red',7,top=.003)
    dial.ball((0,0,.246),.022,'gold',10,6)


def incense(tray):
    censer = tray.child('incense_burner',(.607,.314,.002))
    for index in range(3):
        angle = tau*index/3
        censer.ball((.145*sin(angle),-.145*cos(angle),.046),(.043,.043,.053),'bronze')
    censer.lathe((0,0,0),[(.112,.061),(.161,.083),(.222,.143),(.242,.206),(.235,.293),(.204,.34),(.17,.365),
                         (.174,.391),(.191,.405),(.19,.427),(.158,.433),(.146,.394),(.144,.333),(0,.164)],'brass',36)
    for level,radius,mat in [(.106,.19,'bronze'),(.306,.23,'bronze'),(.354,.188,'antique_gold'),(.42,.185,'brushed')]:
        censer.ring((0,0,level),radius,.009,mat)
    censer.cyl((0,0,.386),.154,.02,'dust',22)
    crest(censer,(0,-.24,.217),.066,'antique_gold',(pi/2,0,0),9)
    for sign in [-1,1]:
        censer.ball((sign*.237,0,.273),(.039,.038,.053),'bronze')
        censer.ring((sign*.26,0,.221),.055,.01,'antique_gold',(0,pi/2,0),19)
    for index in range(23):
        censer.ball((rand(-.091,.091),rand(-.085,.085),rand(.39,.423)), (rand(.009,.029),.024,.018),pick(['umber','soil','dust','charcoal']),7,4)
    vapor = material('incense_haze','d6d2c7')
    nodes = vapor.node_tree.nodes
    connect = vapor.node_tree.links.new
    scatter = nodes.new('ShaderNodeVolumeScatter')
    scatter.inputs['Color'].default_value = (.88,.902,.941,1)
    scatter.inputs['Density'].default_value = 3.18
    vapor.node_tree.links.remove(nodes['Material Output'].inputs['Surface'].links[0])
    connect(scatter.outputs[0],nodes['Material Output'].inputs['Volume'])
    smoke = censer.child('incense_smoke')
    for index in range(3):
        smoke.tube([(0,0,.409),(-.029,.001,.55),(.039,.007,.691),(.042+.015*index,0,.774),
                    (-.048,.019*index,.917),(-.125-.014*index,0,1.005),(-.109+.048*index,.043,1.126),(.04,.04,1.231)],
                   [.001,.017,.026,.032,.047,.036,.024,.001],'incense_haze',9,5)


def experiments(frame):
    tray = frame.child('experiment_tray',(1.841,1.722,.01),(0,0,.005))
    tray.box((0,0,.104),(2.248,1.465,.121),'lacquer',.039)
    for sign in [-1,1]:
        for end in [-1,1]:
            tray.box((sign*.98,end*.596,.036),(.144,.137,.067),'umber',.011)
        tray.box((sign*1.099,0,.179),(.054,1.422,.089),'oxblood',.018)
        tray.box((0,sign*.698,.179),(2.208,.053,.089),'oxblood',.018)
    base = tray.child('tools', (0,0,.164))
    bench = base.child('electrostatic_apparatus',(-.467,.271,.005))
    bench.box((0,0,.043),(1.053,.516,.089),'table',.015)
    bench.box((0,0,.104),(.986,.445,.057),'cedar',.009)
    for sign in [-1,1]:
        bench.box((sign*.446,0,.311),(.066,.39,.446),'walnut',.009)
        bench.rod((sign*.401,0,.329),(sign*.556,0,.329),.064,'brass',16,rim=.007)
        winding(bench,(sign*.274,0,.329),.136,.24,13,(0,pi/2,0))
        bench.tube([(sign*.278,0,.464),(sign*.26,.01,.603),(sign*.196,.009,.672),
                    (sign*.104,.012,.657),(sign*.076,0,.507)], .012,'wire',7,5)
    bench.lathe((0,0,.141),[(0,0),(.081,.005),(.065,.055),(.065,.109),(.096,.143),(.082,.198),(.052,.217),(.041,.344),(0,.355)],
                'porcelain',21)
    for height, radius in [(.21,.072),(.251,.068),(.456,.051)]:
        bench.ring((0,0,height),radius,.009,'gold')
    compass(base)
    incense(base)
    samples = base.child('specimens',(.532,-.344,.015))
    samples.box((0,0,.036),(.866,.521,.071),'cherry',.013)
    samples.box((0,0,.069),(.792,.46,.023),'ebony',.008)
    for index in range(2):
        roll(samples,(-.04,.117-.154*index,.157),.654,.068,pi/2+rand(-.12,.04),'paper')
    for index in range(16):
        samples.ball((rand(-.19,.317),rand(-.209,-.13),.092),(.022,.033,.015),pick(['moss','leaf','moss_light','straw']),7,4)
    for sign in [-1,1]:
        samples.tube([(-.3+index*.019,-.119+sign*.034*cos(index*.481),.153+sign*.039*sin(index*.481))
                      for index in range(33)],.007,'brushed',6)
    bench.tube([(.27,.1,.39),(.347,.143,.258),(.501,.151,.113),(.73,.249,.083),(.847,.137,.214)],.012,'copper',7,5)


def medicine(frame):
    chest = frame.child('apothecary_cabinet',(6.779,2.065,.006),(0,0,-.644))
    chest.box((0,0,.32),(.641,.444,.619),'walnut',.015)
    for level in [.033,.62]:
        chest.box((0,0,level),(.669,.469,.043),'table',.009)
    for side in [-1,1]:
        for end in [-1,1]:
            chest.box((side*.317,end*.22,.319),(.025,.025,.581),'bronze',.004)
    chest.tube([(-.107,0,.646),(-.089,0,.692),(.082,0,.692),(.104,0,.646)],.014,'black',8,4)
    for row, columns in [(0,1),(1,1),(2,2)]:
        for col in range(columns):
            lateral = .594*((col+.5)/columns-.5)
            depth = -.443 if not row else -.232
            level = .144 + .182*row
            chest.box((lateral,depth,level),(.58/columns,.036,.159),'cedar',.007)
            chest.cyl((lateral,depth-.021,level),.031,.016,'iron',12,(pi/2,0,0))
            chest.ring((lateral,depth-.042,level-.018),.03,.006,'black',(pi/2,0,0),14)
    chest.box((0,-.241,.155),(.551,.01,.178),'black')
    chest.box((0,-.329,.086),(.592,.224,.032),'walnut',.006)
    for sign in [-1,1]:
        chest.box((sign*.283,-.33,.144),(.023,.204,.154),'oak',.005)
    for index in range(3):
        side = -.154 + index*.157
        chest.cyl((side,-.328,.191),.059,.158,['amber','porcelain','tea_glaze'][index],18,rim=.011)
        chest.cyl((side,-.328,.284),.043,.032,'straw',14,rim=.006)
    for index, (side,depth,scale,mat) in enumerate([(6.258,2.342,1,'amber'),(5.945,2.34,.817,'porcelain')]):
        vial = frame.child('apothecary_bottle',(side,depth,.008))
        vial.root.scale = (scale,scale,scale)
        vial.lathe((0,0,0),[(0,0),(.124,.006),(.131,.052),(.128,.308),(.109,.351),(.078,.364),(.075,.429),
                            (.087,.437),(.081,.464),(0,.461)],mat,25)
        vial.cyl((0,0,.478),.073,.048,'sand',18,rim=.004)
        vial.ring((0,0,.411),.078,.008,'brass')
        vial.ring((0,0,.065),.128,.005,'brass')
        crest(vial,(-.04,-.122,.202),.06,'gold' if not index else 'denim',(pi/2,0,-.32),7)
    mortar = frame.child('mortar_and_pestle',(6.778,1.364,.007))
    mortar.lathe((0,0,0),[(0,0),(.105,.002),(.147,.088),(.154,.164),(.123,.169),(.116,.134),(.081,.057),(0,.05)],'tea_glaze',24)
    mortar.rod((-.044,-.036,.074),(.187,.023,.329),.034,'honey',14,top=.017,rim=.006)


def instruments(frame):
    research(frame)
    experiments(frame)
    medicine(frame)
    open_book(frame,'research_journal',(5.706,1.125,.009),(1.224,.856),('helix','helix'),(0,0,.092))


"""// /MAGI"""
