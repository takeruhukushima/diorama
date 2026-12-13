"""// MAGI"""

from studio import Matrix, Vector, cos, pi, pick, rand, rotation, sin, tau


def crest(group, center, radius, mat='gold', rot=(0,0,0), count=12):
    basis = rotation(rot)
    pivot = Vector(center)
    group.ring(pivot, radius, radius*.05, mat, rot, 32, 5)
    group.ring(pivot, radius*.885, radius*.016, mat, rot, 32, 4)
    for index in range(count):
        phase = tau*index/count
        radial = basis @ Matrix.Rotation(phase,3,'Z')
        group.ball(pivot + radial @ Vector((0,radius*.5,.002)),
                   (radius*.108,radius*.313,radius*.039), mat, 8, 5, radial)
    group.ball(pivot,(radius*.174,radius*.174,radius*.073),mat,10,6,basis)


def roll(group, center, length, radius, angle=0, shade='linen'):
    paper = group.child('bound_scroll', center, (0,0,angle))
    half = length/2
    paper.rod((0,-half,0),(0,half,0),radius,shade,22,rim=.003)
    for sign in [-1,1]:
        end = sign * (half + .001)
        paper.cyl((0,end,0),radius*.89,.005,'cream',22,(pi/2,0,0))
        paper.cyl((0,end*1.01,0),radius*.38,.008,'umber',18,(pi/2,0,0))
        for factor in [.37,.57,.75,.975]:
            paper.ring((0,end*1.009,0),radius * factor,.0024,'leather' if factor!=.975 else 'straw',(pi/2,0,0),20,4)
        paper.ring((0,sign*(half-.016),0),radius,.002,'straw',(pi/2,0,0),20,4)
    for offset in [-.013,0,.012]:
        paper.ring((0,offset,0),radius,.006,'leather',(pi/2,0,0),19,5)
    paper.tube([(-radius*.88,.038,radius*.6),(-.021,.013,radius*1.093),(.015,-.009,radius*1.053),
                (.037,.032,radius+.014),(.023,.052,radius*.97),(0,0,radius+.01),(.07,-.043,radius*.43)],.005,'leather',6,3)
    return paper


def books(group, name, location, width, depth, count, angle=0, pale=False):
    stack = group.child(name,location,(0,0,angle))
    height = 0
    for index in range(count):
        thick = rand(.057,.087)
        length = width * rand(.889,1.032)
        span = depth * rand(.928,1.01)
        cover = pick(['linen','flax','sand']) if pale else pick(['deep','oxblood','cover','silk_navy','spine'])
        volume = stack.child('stitched_book',(rand(-.013,.018),rand(-.019,.015),height),(0,0,rand(-.079,.072)))
        volume.box((0,0,thick/2),(length-.008,span-.011,thick),'paper' if index%2 else 'linen',.005)
        for level in [.004,thick-.004]:
            volume.box((0,0,level),(length+.007,span+.005,.012),cover,.004)
        volume.box((length/2-.016,0,thick*.5),(.031,span,thick),cover,.004)
        for along in [.051,.28,.72,.945]:
            distance = (along-.5)*span
            volume.tube([(length*.5+.003,distance,.003),(length*.5+.006,distance,thick),
                         (length*.5-.046,distance,thick+.004)],.0039,'leather' if pale else 'cord',5)
        volume.box((length*.5-.043,0,thick+.002),(.007,span*.928,.004),'leather' if pale else 'linen')
        for row in range(2):
            volume.box((0,-span*.5+.004,.019+row*.015),(length-.02,.004,.0025),'sand')
        height += thick + .004
    return stack


def kimono(shelf):
    robe = shelf.child('kimono',(2.285,7.52,2.676),(0,0,-.176))
    robe.cyl((0,.048,.584),.033,1.15,'umber')
    robe.rod((-.458,.012,1.019),(.458,.012,1.019),.028,'umber')
    def body(across, up):
        angle = across * tau
        width = .237 + .26 * max(0, 1-up*2) ** 1.49 + .031*sin(up*2*pi+.9) + .056*up
        width *= 1-.64*max(0,(up-.854)/.146)**1.48
        fold = (.018*cos(angle*14 + up*1.5)+.011*sin(angle*21-up*2.6))*(1.3-.7*up)
        return ((width+fold)*sin(angle),-(.136+fold + .063*(1-up)**2)*cos(angle),.028+up*1.117+.013*cos(angle*7)*(1-up))
    robe.grid(88,24,body,'silk_blue',4,2.4)
    robe.ball((0,-.008,1.126),(.123,.084,.059),'sumi')
    for sign in [-1,1]:
        def sleeve(across, up):
            angle = across*tau
            bulge = .118 + .02*sin(angle*5+up*2.6)
            return (sign*(.274+.248*(1-up)+bulge*sin(angle)+.045*(1-up)*sin(angle)),
                    -.008-bulge*cos(angle)+.061*(1-up), .326 + .711*up + .092*sin(angle)*(1-up)+.039*cos(angle))
        robe.grid(36,14,sleeve,'silk_blue',1.61,1.62)
        robe.tube([sleeve(index/32,.014) for index in range(33)],.012,'silk_navy',6)
        robe.tube([(sign*.021,-.166,.461),(sign*.113,-.191,.239),(sign*.22,-.197,.04)],
                  [.036,.032,.038],'silk_navy',10,5)
        robe.tube([(sign*.209,-.191,.034),(sign*.121,-.191,.244),(sign*.042,-.166,.451)],.008,'linen',6,5)
        robe.tube([(sign*.121,-.072,1.158),(sign*.213,-.125,.97),(sign*.195,-.148,.69),
                   (sign*.187,-.148,.431),(sign*.295,-.151,.076)], [.029,.041,.036,.039,.046],'silk_navy',10,5)
        robe.tube([(sign*.114,-.071,1.164),(sign*.071,-.133,1.055),(-sign*.052,-.164,.89)],.033,'blue',10,4)
        robe.tube([(sign*.11,-.097,1.164),(sign*.062,-.15,1.055),(-sign*.05,-.179,.891)],.006,'linen',6,4)
    robe.cyl((0,-.049,.454),.232,.101,'silk_navy',34,rim=.006)
    robe.ring((0,-.048,.456),.23,.011,'cord',stretch=(1.09,1))
    for sign in [-1,1]:
        robe.tube([(0,-.293,.457),(sign*.092,-.289,.515),(sign*.149,-.269,.482),
                   (sign*.071,-.294,.451),(sign*.014,-.298,.45),(sign*.092,-.301,.328)],
                  [.018,.015,.016,.018,.015,.012],'linen',8,4)
    robe.ball((0,-.302,.451),(.043,.03,.039),'string')
    crest(robe,(0,-.184,.717),.115,'gilt',(pi/2,0,0),9)


def gear(group, location, radius, teeth, angle, mat):
    wheel = group.child('gear',location,(0,angle,0))
    wheel.ring((0,0,0),radius*.85,radius*.095,mat,(pi/2,0,0),teeth*2,6)
    wheel.cyl((0,0,0),radius*.252,.074,mat,18,(pi/2,0,0),rim=.005)
    for index in range(teeth):
        phase = index*tau/teeth
        wheel.box((radius*.949*cos(phase),0,radius*.949*sin(phase)),(radius*.167,.039,radius*2.67/teeth),mat,.002,(0,-phase,0))
    for index in range(3):
        wheel.box((0,0,0),(radius*1.634,.032,radius*.145),mat,.005,(0,index*pi/3,0))
    wheel.rod((0,-.109,0),(0,.283,0),radius*.1,'bronze',12,rim=.004)
    wheel.ball((0,-.113,0),radius*.089,'gold',9,5)


def mechanism(shelf):
    works = shelf.child('karakuri',(2.143,7.577,.561),(0,0,-.095))
    works.box((0,0,.051),(.94,.444,.102),'honey',.017)
    for end in [-1,1]:
        for sign in [-1,1]:
            works.box((sign*.412,end*.173,.378),(.056,.053,.634),'honey',.006)
            works.box((sign*.412,end*.173,.07),(.074,.068,.056),'brass',.006)
            works.cyl((sign*.41,end*.205,.626),.02,.019,'gold',10,(pi/2,0,0))
        works.box((0,end*.17,.645),(.884,.064,.059),'honey',.006)
    gear(works,(-.178,-.15,.364),.212,26,.02,'pinewood')
    gear(works,(.151,-.15,.404),.135,16,.057,'brushed')
    gear(works,(.039,.042,.534),.186,23,-.078,'honey')
    gear(works,(.239,.061,.278),.126,17,.06,'gold')
    for side, level in [(-.178,.364),(.151,.404)]:
        works.box((side,-.224,level*.58),(.043,.041,level-.03),'honey',.006)
        works.cyl((side,-.244,level),.022,.014,'bronze',12,(pi/2,0,0))
    works.rod((.15,0,.48),(.516,0,.48),.022,'brass')
    works.box((.525,0,.379),(.038,.033,.234),'brushed',.005)
    works.rod((.518,0,.273),(.692,0,.273),.025,'honey',16,rim=.006)
    tray = shelf.child('ink_sticks',(3.309,7.606,.569))
    tray.box((0,0,.042),(.503,.54,.083),'lacquer',.012)
    for index in range(4):
        tray.rod((-.151+index*.097,-.212,.106),(-.147+index*.097,.207,.106),.029,pick(['iron','black','straw']))


def furnish_shelf(shelf):
    kimono(shelf)
    books(shelf,'shelf_books',(3.306,7.598,2.673),.554,.569,5,-.06)
    case = shelf.child('lacquer_box',(1.982,7.561,1.595),(0,0,-.06))
    case.box((0,0,.191),(.699,.481,.368),'lacquer',.022)
    case.box((0,0,.29),(.716,.496,.022),'antique_gold',.006)
    case.box((0,0,.352),(.719,.499,.093),'oxblood',.014)
    case.box((0,0,.398),(.627,.417,.011),'lacquer',.006)
    case.box((0,-.253,.234),(.125,.015,.131),'bronze',.006)
    case.ring((0,-.279,.207),.043,.008,'gold',(pi/2,0,0))
    for sign in [-1,1]:
        crest(case,(sign*.247,-.243,.091),.054,'brass',(pi/2,0,0),7)
    rolls = shelf.child('shelf_scrolls',(3.052,7.576,1.596),(0,0,.053))
    rolls.box((0,0,.023),(.867,.691,.046),'oxblood',.009)
    for col in range(4):
        roll(rolls,(-.283+.189*col,rand(-.04,.03),.143),.58,.093,rand(-.03,.03))
    for col in range(2):
        roll(rolls,(-.19+col*.193,rand(-.04,.03),.299),.55,.094,-.022,'paper')
    mechanism(shelf)


"""// /MAGI"""
