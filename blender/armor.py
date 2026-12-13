"""// MAGI"""

from craft import crest
from studio import Vector, cos, pi, sin, tau


def lames(group, course, count, span, finish, columns=7):
    for row in range(count):
        center, width, depth = course(row)
        def sample(across, up):
            angle = (across-.5)*span
            return Vector(center) + Vector(((width+.016*(1-up))*sin(angle),
                                            -(depth+.018*(1-up))*cos(angle),
                                            up*finish+.014*(1-cos(angle))))
        group.grid(14, 1, sample, 'armour' if row % 2 else 'plate')
        for height, tint, edge in [(0, 'black', .008), (.93,'antique_gold' if row == 0 else 'steel', .004)]:
            group.tube([sample(index/14,height) for index in range(15)],edge,tint,5)
        for index in range(columns):
            across = (index+.55)/columns
            angle = (across-.5)*span
            outward = Vector((sin(angle), -cos(angle), 0))
            shade = 'red' if row == count-1 else ('brushed' if row == 0 else 'blue')
            group.tube([sample(across-.009,.77)+.003*outward, sample(across,.51)+.009*outward,
                        sample(across+.009,.204)+.004*outward], .008, shade, 5)
            if row in (0, count-1) or index in [0,columns-1]:
                group.ball(sample(across,.824)+.005*outward, .0072, 'gilt', 6, 4)


def kabuto(armor):
    helmet = armor.child('kabuto',(0,0,1.888))
    helmet.lathe((0,0,.028),[(.284,-.015),(.277,.051),(.242,.141),(.19,.203),(.122,.241),(.049,.263),(0,.264)],
                 'armour', 42, stretch=(1,1.027))
    for index in range(20):
        angle = tau*index/20
        helmet.tube([(radius*sin(angle),-1.027*radius*cos(angle),level+.028)
                     for radius,level in [(.283,0),(.278,.054),(.244,.141),(.192,.204),(.123,.242),(.044,.265)]],
                    .0068,'steel' if index%2 else 'iron',6,3)
    for level, radius, mat in [(.274,.082,'bronze'),(.29,.064,'gold'),(.298,.041,'black'),(.307,.03,'gilt')]:
        helmet.cyl((0,0,level),radius,.022,mat,22,rim=.005)
    helmet.ring((0,0,.027),.282,.022,'black',sides=40)
    helmet.ring((0,0,.033),.304,.006,'antique_gold',sides=40)
    guard = helmet.child('neck_guard',(0,0,0),(0,0,pi))
    lames(guard,lambda row: ((0,0,-.04-.051*row), .303+.029*row, .314+.023*row),5,4.677,.062,26)
    def brim(across, forward):
        angle = (across-.5)*2.804
        width = .264 + .033*forward
        span = .263 + .149*forward
        return (width*sin(angle),-span*cos(angle),.023-.043*forward+.055*(sin(angle)**2)*forward)
    helmet.grid(22, 4, brim, 'black')
    helmet.tube([brim(index/24,1) for index in range(25)],.009,'brass',6)
    for sign in [-1,1]:
        flap = helmet.child('helmet_turnback',(sign*.286,-.186,-.037),(0,-sign*.337,sign*.61))
        flap.box((0,0,0),(.143,.055,.194),'armour',.02)
        flap.box((0,-.028,0),(.111,.012,.154),'antique_gold',.005)
        flap.box((0,-.035,0),(.104,.01,.145),'black',.004)
        crest(flap,(0,-.044,.002),.039,'gold',(pi/2,0,0),8)
        profile = [(.025,0,.016),(.055,0,.097),(.073,0,.209),(.121,0,.313),(.194,0,.399),(.299,0,.441),
                   (.269,0,.388),(.208,0,.342),(.17,0,.258),(.142,0,.18),(.111,0,.079),(.065,0,.013)]
        helmet.panel([(sign*side,-.354 + .12*level,level) for side,unused,level in profile], 'gold', .027,.006)
        helmet.tube([(sign*.067,-.365,.042),(sign*.113,-.354,.188),(sign*.171,-.33,.328),(sign*.273,-.316,.421)],
                    [.009,.007,.005,.001],'gilt',6,4)
    helmet.ball((0,-.361,.047),(.102,.03,.079),'bronze')
    crest(helmet,(0,-.388,.052),.063,'gilt',(pi/2,0,0),10)
    mask = helmet.child('lacquer_mask')
    mask.ball((0,-.032,-.133),(.216,.221,.263),'deep',26,16)
    mask.ball((0,-.212,-.194),(.154,.069,.121),'black',22,14)
    mask.ball((0,-.269,-.127),(.048,.048,.052),'iron')
    mask.tube([(-.091,-.267,-.203),(0,-.286,-.191),(.09,-.269,-.203)],.009,'bronze',6,4)
    for sign in [-1,1]:
        mask.ball((sign*.122,-.209,-.14),(.067,.043,.064),'armour',14,8)
        mask.tube([(sign*.029,-.264,-.092),(sign*.084,-.247,-.084),(sign*.149,-.217,-.059)],.011,'bronze',7,3)
        mask.tube([(sign*.168,-.162,-.056),(sign*.203,-.178,-.158),(sign*.125,-.267,-.282),
                   (0,-.286,-.352),(sign*.113,-.318,-.413),(sign*.145,-.33,-.552)], .012,'cord',7,4)
    mask.ball((0,-.309,-.349),.029,'straw',9,6)


def armor_display(frame):
    armor = frame.child('samurai_armor',(8.839,6.496,.012),(0,0,-.831))
    armor.box((0,.071,.331),(.808,.596,.646),'ebony',.021)
    armor.box((0,.071,.636),(.842,.662,.093),'black',.018)
    for corner in [-1,1]:
        armor.box((corner*.398,.071,.076),(.041,.619,.037),'iron',.005)
    armor.lathe((0,0,0),[(.264,.779),(.229,1.033),(.309,1.406),(.264,1.541),(.168,1.616),(.125,1.708)],
                'deep',28,stretch=(1,.822))
    cuirass = armor.child('cuirass')
    lames(cuirass,lambda row: ((0,0,1.373-.075*row),.334-row*.011,.256-.0075*row),7,3.665,.082,15)
    cuirass.lathe((0,0,1.453),[(.332,-.092),(.349,-.01),(.32,.052),(.232,.116),(.17,.161)],'black',28,stretch=(1,.81))
    for level, outer, mat in [(1.454,.346,'bronze'),(1.47,.344,'gold'),(1.557,.257,'iron'),(1.598,.201,'antique_gold')]:
        cuirass.ring((0,0,level),outer,.009,mat,stretch=(1,.827))
    crest(cuirass,(0,-.289,1.378),.092,'antique_gold',(pi/2,0,0),10)
    for sign in [-1,1]:
        cuirass.tube([(sign*.24,-.005,1.527),(sign*.216,-.185,1.522),(sign*.191,-.238,1.398),
                      (sign*.166,-.228,1.266)],.025,'black',9,4)
        cuirass.tube([(sign*.194,-.198,1.516),(sign*.198,-.247,1.451),(sign*.167,-.264,1.369),
                      (sign*.157,-.243,1.231)],.01,'brushed',7,4)
        shoulder = armor.child('shoulder_guard',(sign*.384,-.007,1.462),(0,-sign*.311,sign*.846))
        lames(shoulder,lambda row: ((0,0,-.058*row),.248,.165+row*.003),8,1.927,.068,8)
        shoulder.tube([(-.212,-.092,.038),(-.133,-.152,.063),(0,-.178,.066),(.133,-.152,.063),(.212,-.092,.038)],
                      .018,'gold',8,3)
        shoulder.tube([(-.217,-.124,-.41),(0,-.213,-.409),(.217,-.124,-.41)],.016,'black',8,5)
        armor.tube([(sign*.287,.014,1.403),(sign*.417,-.007,1.217),(sign*.433,-.092,.991),
                    (sign*.31,-.281,.908),(sign*.209,-.327,.907)],[.108,.094,.099,.073,.054],'silk_navy',12,4)
        start = Vector((sign*.427,-.111,1.026))
        end = Vector((sign*.214,-.356,.902))
        armor.rod(start,end,.082,'armour',16,top=.062,rim=.012)
        for factor in [0,.095,.23,.81,.939]:
            armor.rod(start.lerp(end,factor),start.lerp(end,factor+.041),.087-.016*factor,'brass' if factor in (0,.939) else 'iron',14)
        armor.ball((sign*.188,-.364,.879),(.069,.059,.084),'black')
        for finger in range(4):
            armor.ball((sign*(.146+.024*finger),-.404,.864),(.015,.018,.04),'iron',8,5,(0,-.38*sign,0))
        shin = armor.child('greave',(sign*.217,-.362,.037),(0,0,sign*.117))
        shin.ball((0,-.085,.048),(.105,.206,.067),'black',16,9)
        shin.box((0,-.089,.02),(.165,.315,.034),'umber',.013)
        shin.rod((0,-.017,.082),(0,.03,.563),.081,'armour',14,top=.123,rim=.009)
        for offset in [-.054,0,.054]:
            shin.rod((offset*.71,-.094,.093),(offset,-.095,.511),.011,'steel',7)
        for level in [.134,.302,.459]:
            shin.ring((0,-.009,level),.08+level*.092,.012,'leather',sides=16)
        shin.tube([(-.072,-.21,.077),(0,-.166,.11),(.072,-.21,.077)],.009,'brass',7,3)
        armor.ball((sign*.206,-.18,.638),(.179,.301,.186),'silk_navy')
        for index, angle in enumerate([.443,1.337,2.188]):
            tasset = armor.child('kusazuri',(0,-.059,.969),(0,0,sign*angle))
            lames(tasset,lambda row: ((0,0,-row*.069),.399+row*.026,.391+row*.024),6,.843,.081,6)
            for margin in [-1,1]:
                tasset.tube([(margin*.16,-.362,.055),(margin*.187,-.426,-.169),(margin*.222,-.477,-.343)],
                            .009,'brass',6,4)
        loin = armor.child('thigh_brocade',(sign*.202,-.491,.581),(-.278,sign*.05,sign*.224))
        loin.box((0,0,0),(.317,.094,.424),'scroll_silk',.022)
        for row in range(6):
            loin.box((0,-.046,.125-row*.06),(.278,.029,.049),'armour',.008)
            for col in range(5):
                loin.ball((-.11+col*.055,-.059,.125-row*.06),.0084,'brushed',6,4)
    for level in [.949,.978,1.007]:
        armor.ring((0,-.062,level),.361,.015,'linen',stretch=(1,.883))
    for sign in [-1,1]:
        armor.tube([(0,-.405,.978),(sign*.084,-.421,1.011),(sign*.127,-.398,.975),(sign*.039,-.433,.953),
                    (0,-.438,.957),(sign*.056,-.483,.843)],.015,'linen',7,4)
    armor.ball((0,-.43,.968),.044,'cord')
    kabuto(armor)


"""// /MAGI"""
