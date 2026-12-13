"""// MAGI"""

import math

from craft import crest
from studio import Vector, cos, pi, sin, tau


def coin(parent, location, angle, tilt):
    piece = parent.child('koban',location,(tilt,0,angle))
    piece.root.scale = (.637,1,1)
    piece.cyl((0,0,0),.149,.023,'gold',32,rim=.005)
    piece.ring((0,0,.012),.135,.006,'gilt',sides=32)
    piece.ring((0,0,.012),.123,.0025,'antique_gold',sides=32)
    for index in range(-5,6):
        length = math.sqrt(.119**2-(index*.02)**2)
        piece.rod((-length,index*.02,.011),(length,index*.02,.011),.002,'brushed',5)
    crest(piece,(0,0,.015),.054,'antique_gold',count=7)


def treasure(frame):
    box = frame.child('coin_casket',(8.974,4.476,.016),(0,0,.028))
    box.box((0,0,.038),(.644,.508,.072),'lacquer',.021)
    for sign in [-1,1]:
        box.box((0,sign*.239,.101),(.636,.034,.107),'oxblood',.009)
        box.box((sign*.303,0,.101),(.034,.469,.107),'oxblood',.009)
        box.box((0,sign*.239,.153),(.637,.035,.009),'brushed',.003)
        box.box((sign*.303,0,.153),(.035,.47,.009),'brushed',.003)
        box.cyl((sign*.214,.237,.154),.024,.074,'gold',16,(0,pi/2,0))
        crest(box,(sign*.224,-.256,.081),.039,'brass',(pi/2,0,0),7)
    box.box((0,-.258,.103),(.074,.01,.068),'gold',.004)
    lid = box.child('casket_lid',(0,.235,.144),(.987,0,0))
    lid.box((0,.249,0),(.642,.495,.047),'lacquer',.017)
    lid.box((0,.249,.025),(.57,.43,.011),'oxblood',.005)
    for sign in [-1,1]:
        lid.box((sign*.293,.25,.031),(.008,.448,.006),'brushed')
        lid.box((0,.25+sign*.224,.031),(.589,.008,.006),'brushed')
        for end in [-1,1]:
            crest(lid,(sign*.235,.25+end*.163,.033),.042,'gold',count=8)
    crest(lid,(0,.25,.037),.177,'gilt',count=14)
    for index in range(3):
        coin(box,(-.145,.01,.089+.023*index),.21+index*.15,.046)
        coin(box,(.109,.041,.091+.023*index),-.63+index*.074,-.036)
    coin(box,(.123,-.24,.143),.07,.635)
    coin(box,(.143,-.356,.076),.21,.517)
    coin(box,(-.561,-.134,.015),-1.31,.012)
    coin(box,(-.456,-.225,.046),.193,.157)
    pouch = box.child('inro',(-.653,.132,.003),(0,0,-.812))
    pouch.cyl((0,0,.047),.127,.092,'lacquer',24,rim=.026)
    pouch.root.scale = (1,1.51,1)
    pouch.ring((0,0,.061),.126,.005,'gold')
    crest(pouch,(0,0,.095),.077,'brass',count=10)


def cushion(stack, location, angle, shade, piping):
    pad = stack.child('zabuton',location,(0,0,angle))
    def surface(across, along, sign=1):
        left, front = across*2-1, along*2-1
        length = math.sqrt(left*left + front*front)
        fullness = max(0,(1-left**2)*(1-front**2))**.377
        creases = .013*cos(16*left+5*front)*sin(15*front+2*left) + .008*sin(26*left+13*front)
        creases *= (.38+length*.53)
        height = .023+fullness * (.105+creases) - .061*math.exp(-14*length*length)
        curve = .016*cos(3*left)*sin(4*front) + .037*(left*front)**2
        return (.707*left*(1-.073*front**2),.596*front*(1-.098*left**2),sign*height+curve)
    for sign in [1,-1]:
        pad.grid(44,40,lambda across,along: surface(across,along if sign==1 else 1-along,sign),shade,1.15,1.15)
    for side in [0,1]:
        for flip in [0,1]:
            def edge(along, vertical):
                across, depth = (along, side) if flip else (side, along)
                return surface(across, depth, vertical*2-1)
            pad.grid(34,1,edge,shade)
            pad.tube([edge(index/36,.48) for index in range(37)],.008,piping,6)
        for end in [0,1]:
            corner = Vector(surface(side,end,.06))
            for index in range(4):
                pad.tube([corner,corner + Vector(((side-.5)*.057,(end-.5)*.053,.005)),
                          corner + Vector(((side-.5)*.126,(end-.5)*.1+.007*index,-.035-index*.005))],
                         [.007,.005,.003],piping,5,3)
    pad.ball((0,0,.074),(.046,.036,.016),piping,12,6)
    for index in range(4):
        phase = tau*index/4 + .704
        pad.tube([(0,0,.082),(.063*cos(phase),.063*sin(phase),.083),(.106*cos(phase),.106*sin(phase),.098)],.006,piping,5,3)


def floor_furnishings(frame):
    treasure(frame)
    stack = frame.child('cushions',(8.74,1.806,.01))
    cushion(stack,(0,0,.096),-.218,'scroll_silk','cord')
    cushion(stack,(-.024,.029,.275),.052,'flax','umber_cloth')


"""// /MAGI"""
