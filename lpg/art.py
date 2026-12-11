"""Original procedural 2D art, drawn entirely from local code."""
import math
import random
import pygame
from .combat import WIDTH, HEIGHT, FLOOR, FIGHTERS
from .character_art import PROFILES, PERSONAL_EXPRESSIONS, expression_for, draw_head

SPRITE_W, SPRITE_H, ANCHOR_X, ANCHOR_Y = 340, 280, 170, 246

STAGES = [
    ("DISTRITO NÉBULA", "Metrópolis después de medianoche", (15,19,43), (64,42,108), (71,214,244), (255,87,138)),
    ("SANTUARIO DE CENIZA", "Ruinas bajo una puesta de sol imposible", (47,24,46), (160,74,52), (255,174,75), (248,226,163)),
    ("ANDÉN BOREAL", "Estación polar bajo la aurora", (13,28,48), (28,85,105), (120,242,211), (134,146,254)),
]

def blend(a,b,t):
    return tuple(int(x+(y-x)*t) for x,y in zip(a,b))

def shade(c,k):
    return tuple(max(0,min(255,int(v*k))) for v in c)

def poly(s, pts, color, outline=(13,18,34), width=2):
    pygame.draw.polygon(s,color,pts)
    if width: pygame.draw.polygon(s,outline,pts,width)

def make_stage(index):
    name,desc,a,b,accent,other=STAGES[index]
    s=pygame.Surface((WIDTH,HEIGHT)).convert()
    rng=random.Random(143+index*77)
    for y in range(HEIGHT):
        t=min(1,y/415)
        pygame.draw.line(s,blend(a,b,t),(0,y),(WIDTH,y))
    # celestial body / aurora
    if index==0:
        moon=(729,91)
        pygame.draw.circle(s,(100,85,153),moon,74)
        pygame.draw.circle(s,(183,171,218),moon,59)
        for i in range(9):
            x,y=moon
            pygame.draw.line(s,blend((183,171,218),b,.48),(x-56,y-50+i*13),(x+56,y-50+i*13),2)
    elif index==1:
        pygame.draw.circle(s,(211,99,69),(478,162),115)
        pygame.draw.circle(s,(255,177,103),(478,162),94)
        for j in range(6):
            pygame.draw.line(s,(205,102,71),(373,142+j*19),(583,142+j*19),3)
    else:
        for j in range(5):
            points=[(x,60+j*13+math.sin(x*.009+j*.45)*29+math.sin(x*.022)*11) for x in range(0,WIDTH+1,15)]
            pygame.draw.lines(s,blend(a,accent,.15+j*.055),False,points,12)
    for _ in range(112):
        x,y=rng.randrange(WIDTH),rng.randrange(17,252)
        pygame.draw.rect(s,blend(a,(240,245,255),rng.uniform(.17,.48)),(x,y,rng.choice([1,1,2]),1))
    # distant mountains / architecture
    for layer, color in enumerate([blend(b,a,.25),blend(b,a,.5),blend(b,a,.72)]):
        points=[(0,400)]
        for x in range(-20,WIDTH+70,55):
            h=rng.randint(115,220)+layer*19
            points.append((x,h+45))
        points += [(WIDTH,400)]
        pygame.draw.polygon(s,color,points)
    if index==0:
        # geometric city: individual setbacks and window patterns
        for layer in range(2):
            base=365+layer*20
            x=-15
            while x<WIDTH:
                w=rng.randrange(33,84);h=rng.randint(65,206)-(0 if layer else 39)
                col=blend(a,(41,42,74),.5 if layer==0 else .18)
                pygame.draw.rect(s,col,(x,base-h,w,h))
                pygame.draw.rect(s,shade(col,1.32),(x+3,base-h+5,4,h-5))
                if rng.random()>.4:
                    pygame.draw.rect(s,col,(x+w//3,base-h-17,w//3,17))
                for rx in range(x+10,x+w-7,9):
                    for ry in range(base-h+10,base-11,15):
                        if rng.random()>.49:
                            pygame.draw.rect(s,blend(col,rng.choice([accent,other,(255,205,104)]),.52 if layer else .29),(rx,ry,3,5))
                x+=w+rng.randrange(5,13)
        # elevated bridge, signs, cables
        pygame.draw.rect(s,(22,29,55),(0,340,WIDTH,20))
        pygame.draw.line(s,accent,(0,341),(WIDTH,341),2)
        for x in (82,250,710,878):
            pygame.draw.rect(s,(19,24,43),(x,248,7,159))
            pygame.draw.line(s,blend(a,accent,.55),(x+3,254),(x+3,335),2)
        for x,y,w,h in [(60,274,106,47),(785,277,107,48)]:
            pygame.draw.rect(s,(28,28,55),(x,y,w,h))
            pygame.draw.rect(s,other,(x,y,w,h),2)
            for i in range(3):pygame.draw.rect(s,blend(other,a,.25),(x+9,y+8+i*11,w-18,3))
    elif index==1:
        for x,h,w in [(80,185,86),(229,149,62),(687,149,62),(797,185,86)]:
            c=(54,34,52)
            poly(s,[(x,408),(x+9,408-h),(x+w-9,408-h),(x+w,408)],c,width=0)
            pygame.draw.rect(s,(91,55,60),(x-5,408-h-10,w+10,18))
            for k in range(0,h,21):
                pygame.draw.line(s,(110,63,61),(x+9,408-h+k),(x+w-9,408-h+k),2)
        # circular central ruin and pillars
        pygame.draw.arc(s,(72,46,56),(320,199,320,263),math.pi*.05,math.pi*.95,18)
        pygame.draw.arc(s,(185,113,77),(329,208,302,248),math.pi*.05,math.pi*.95,3)
        for x in [286,657]:
            pygame.draw.rect(s,(66,42,51),(x,300,17,113))
            pygame.draw.rect(s,(164,97,64),(x-6,295,29,11))
    else:
        # polar station
        for x,w,h in [(0,180,117),(192,230,100),(632,172,122),(815,170,83)]:
            c=(17,39,60)
            poly(s,[(x,407),(x,407-h),(x+w*.2,390-h),(x+w,407-h),(x+w,407)],c,width=0)
            pygame.draw.rect(s,(49,83,105),(x+8,407-h+15,w-16,7))
            for i in range(x+17,x+w-10,31):
                pygame.draw.rect(s,blend(c,accent,.62),(i,407-h+28,21,14))
        for x in (96,804):
            pygame.draw.rect(s,(19,39,64),(x,150,15,250))
            pygame.draw.line(s,(111,156,179),(x+7,150),(x+7,110),3)
            pygame.draw.circle(s,other,(x+7,109),5)
        pygame.draw.line(s,(63,126,149),(0,361),(960,361),2)
    # rail / arena foreground
    pygame.draw.rect(s,shade(a,.65),(0,392,WIDTH,43))
    for x in range(0,WIDTH,64):
        pygame.draw.line(s,blend(a,accent,.17),(x,392),(x+46,392),3)
        pygame.draw.line(s,blend(a,b,.45),(x,396),(x,425),2)
    floor=shade(a,.68)
    pygame.draw.rect(s,floor,(0,FLOOR,WIDTH,HEIGHT-FLOOR))
    pygame.draw.rect(s,blend(floor,accent,.32),(0,FLOOR,WIDTH,3))
    for yy in (443,461,485,518):
        pygame.draw.line(s,blend(floor,b,.34),(0,yy),(WIDTH,yy),2)
    for x in range(-600,1600,100):
        pygame.draw.line(s,blend(floor,b,.3),(480+(x-480)*.34,FLOOR),(x,HEIGHT),1)
    for x in (84,876):
        pygame.draw.rect(s,accent,(x-26,FLOOR+8,52,3))
    pygame.draw.rect(s,blend(floor,accent,.11),(0,535,WIDTH,5))
    return s

def stage_ambient(s,index,t):
    accent=STAGES[index][4]
    for n in range(26):
        x=(n*83 + int(t*(.21+n%3*.09)))%WIDTH
        y=140+((n*41 + int(t*.07))%265)
        v=(math.sin(t*.035+n)+1)/2
        pygame.draw.rect(s,shade(accent,.2+v*.22),(x,y,2,2))
    if index==1:
        for x in [95,858]:
            h=13+6*math.sin(t*.13+x)
            pygame.draw.polygon(s,(255,143,65),[(x-8,380),(x-3,380-h),(x+4,377-h*.6),(x+9,380)])
            pygame.draw.polygon(s,(255,231,119),[(x-3,380),(x,380-h*.64),(x+3,380)])

def segment(s,a,b,w1,w2,color,light, outline=True):
    dx=b[0]-a[0];dy=b[1]-a[1];ln=max(.01,math.hypot(dx,dy))
    px,py=-dy/ln,dx/ln
    pts=[(a[0]+px*w1,a[1]+py*w1),(b[0]+px*w2,b[1]+py*w2),(b[0]-px*w2,b[1]-py*w2),(a[0]-px*w1,a[1]-py*w1)]
    poly(s,pts,color,width=2 if outline else 0)
    pygame.draw.line(s,light,pts[0],pts[1],2)

def fighter_surface(f, tick=0, scale=1.0, expression=None, render_head=True):
    """Paint an articulated original fighter; motion uses distinct combat poses."""
    spec=f.spec; c=spec.color; light=spec.light_color; dark=spec.dark_color; skin=spec.skin
    body=spec.build
    sw,chest,waist,hips,thigh,forearm,calf,neck=PROFILES[spec.key]
    spr=pygame.Surface((SPRITE_W,SPRITE_H),pygame.SRCALPHA)
    cx,cy=ANCHOR_X,ANCHOR_Y
    age=tick
    state=f.state
    idle=math.sin(age*.14)*3
    stride=math.sin(age*.32)*24 if state=="walk" else 0
    lean={"volt":5,"iron":2,"shade":-4,"prism":1}[spec.key]
    crouch=math.sin(age*.14)*2
    hand_front=(38,-89+idle); hand_back=(-15,-107-idle)
    foot_front=(27,0); foot_back=(-31,0)
    if spec.key=="iron":
        hand_front=(39,-85+idle);hand_back=(-35,-88-idle);foot_back=(-36,0);foot_front=(31,0)
    elif spec.key=="shade":
        hand_front=(43,-98+idle);hand_back=(-33,-73-idle);foot_front=(33,0);foot_back=(-36,0)
    elif spec.key=="prism":
        hand_front=(40,-105+idle);hand_back=(-27,-87-idle);foot_front=(32,0);foot_back=(-29,0)
    if state=="walk":
        crouch=abs(math.sin(age*.32))*4
        lean=10
        foot_front=(24+stride,-max(0,math.sin(age*.32))*12);foot_back=(-24-stride,-max(0,-math.sin(age*.32))*12)
        hand_front=(29-stride*.65,-89);hand_back=(-29+stride*.65,-87)
    elif state=="jump":
        foot_front=(34,-18);foot_back=(-28,-38);hand_front=(43,-113);hand_back=(-36,-125)
        crouch=8;lean=8
    elif state=="guard":
        crouch=14;hand_front=(43,-120);hand_back=(36,-94);lean=-9
    elif state=="dash":
        lean=27;foot_front=(39,-5);foot_back=(-47,-4);hand_front=(45,-78);hand_back=(-49,-94)
        crouch=12
    elif state=="hit":
        lean=-23;hand_front=(29,-77);hand_back=(-46,-112);foot_front=(26,0);foot_back=(-24,0)
    elif state=="attack" and f.move:
        m=f.move
        progress=f.attack_tick
        active=m.startup<=progress<m.startup+m.active
        wind=min(1,progress/max(1,m.startup))
        p=math.sin(wind*math.pi/2) if progress<m.startup+m.active else max(0,1-(progress-m.startup-m.active)/max(1,m.recovery))
        coil=math.sin(wind*math.pi) if progress<m.startup else 0
        if f.move_key=="light":
            lean=13*p-8*coil;hand_front=(34+55*p-20*coil,-91);hand_back=(-24,-101)
        elif f.move_key in ("heavy","kick"):
            lean=-16*p;hand_back=(-42,-111);hand_front=(38,-111)
            foot_front=(24+(69 if f.move_key=="heavy" else 90)*p,-(73 if f.move_key=="heavy" else 85)*p)
            foot_back=(-25,0);crouch=4*coil
        elif f.move_key=="sweep":
            crouch=35*p;lean=-21*p
            foot_front=(24+90*p,-14*p);foot_back=(-32,0);hand_front=(41,-74);hand_back=(-42,-42)
        elif f.move_key=="upper":
            crouch=17*coil;lean=15*p
            hand_front=(28+32*p,-83-80*p);hand_back=(-30,-94)
            foot_front=(38*p+15,0);foot_back=(-27,0)
        elif f.move_key=="air":
            lean=24*p;crouch=12
            foot_front=(24+65*p,-49*p);foot_back=(-28,-25)
            hand_front=(38,-101);hand_back=(-43,-121)
        elif f.move_key=="ultimate":
            crouch=15*coil;lean=24*p-17*coil
            if spec.key=="iron":
                hand_front=(28+72*p,-58-48*coil);hand_back=(-25+48*p,-72-55*coil);foot_front=(44,0);foot_back=(-45,0)
            elif spec.key=="shade":
                hand_front=(34+60*p,-108);hand_back=(-38,-132);foot_front=(35,0);foot_back=(-38,0)
            elif spec.key=="prism":
                hand_front=(34+58*p,-105);hand_back=(4+57*p,-124);foot_front=(35,0);foot_back=(-35,0)
            else:
                hand_front=(32+86*p,-102);hand_back=(-36,-114);foot_front=(51,0);foot_back=(-48,0)
        else:
            lean=18*p-12*coil;hand_front=(31+53*p,-93);hand_back=(12+31*p,-111)
            foot_front=(31,0);foot_back=(-32,0)
    hip=(lean*.42,-65+crouch)
    shoulder=(lean,-116+crouch+idle)
    head=(lean+2,-146+crouch+idle)
    # Stretch anatomy, not the bitmap: long legs and torso, smaller heads,
    # different silhouette ratios. Costume shapes follow the articulated joints.
    leg_scale={"volt":1.40,"iron":1.42,"shade":1.50,"prism":1.43}[spec.key]
    torso_scale={"volt":1.23,"iron":1.27,"shade":1.24,"prism":1.27}[spec.key]
    def pt(xy):
        x,y=xy
        yy=y*leg_scale if y>=-65 else -65*leg_scale+(y+65)*torso_scale
        return (int(cx+x),int(cy+yy))
    # Charge aura and attack slashes. Current frame follows the actual move timing.
    if state=="attack" and f.move:
        m=f.move; t=f.attack_tick
        power=f.move_key in ("special","ultimate")
        if power:
            center=pt((lean+20,-93))
            for n in range(3):
                rr=int((23+n*12)*(0.75+0.4*p))
                pygame.draw.circle(spr,(*light, max(30,145-n*35)),center,rr,2)
            if f.move_key=="ultimate":
                for n in range(10):
                    a=n*math.tau/10+age*.055
                    rr=48+math.sin(age*.16+n)*8
                    pygame.draw.line(spr,(*light,180),(center[0]+math.cos(a)*rr,center[1]+math.sin(a)*rr),(center[0]+math.cos(a)*(rr+17),center[1]+math.sin(a)*(rr+17)),3)
        if active and f.move_key in ("heavy","kick","sweep","upper","air","ultimate"):
            radius=min(145,m.reach)
            yy=pt((0,-m.height/1.32))[1]
            rect=pygame.Rect(cx+4,yy-42,radius+4,84)
            pygame.draw.arc(spr,(*light,170),rect,-1.15,1.15,5)
            pygame.draw.arc(spr,(*c,110),rect.inflate(14,17),-1.3,1.3,3)
    # Individual silhouettes: braided voltage courier, furnace armour, layered
    # funeral cloak, and ceremonial solar armour.
    if spec.key=="volt":
        # Split-tail mechanic jacket, reflective piping.
        poly(spr,[pt((shoulder[0]-15,shoulder[1]+8)),pt((-31,-70)),pt((-42,-40)),pt((-13,-49)),pt((hip[0]-3,-58))],dark)
        pygame.draw.line(spr,c,pt((-30,-66)),pt((-39,-43)),3)
    elif spec.key=="iron":
        # Heavy backplate vents and asymmetrical shoulder fins.
        for j in range(3):
            x=shoulder[0]-26-j*3;y=shoulder[1]+5+j*13
            poly(spr,[pt((x-5,y-12)),pt((x+10,y-5)),pt((x+11,y+6)),pt((x-8,y+2))],shade(dark,.95))
            pygame.draw.line(spr,shade(light,.76),pt((x-3,y-5)),pt((x+5,y-1)),2)
        poly(spr,[pt((hip[0]-15,-67)),pt((hip[0]+13,-67)),pt((hip[0]+5,-29)),pt((hip[0]-10,-34))],shade(c,.57))
    if spec.key=="shade":
        tail=math.sin(age*.14)*7
        poly(spr,[pt((shoulder[0]-12,shoulder[1]-3)),pt((-37-abs(lean),-105)),pt((-53,-28+tail)),pt((-20,-44)),pt((hip[0]-7,-58))],dark)
        pygame.draw.line(spr,c,pt((-39,-93)),pt((-47,-30+tail)),3)
        # Layered torn cloak with purple embroidery and split hem.
        poly(spr,[pt((shoulder[0]-17,shoulder[1]+6)),pt((-48,-92)),pt((-58,-46+tail)),pt((-43,-49+tail)),pt((-29,-41)),pt((-20,-79))],shade(c,.44))
        pygame.draw.lines(spr,shade(light,.8),False,[pt((-42,-86)),pt((-48,-67)),pt((-46,-54+tail))],2)
        for j in range(3):
            pygame.draw.line(spr,c,pt((-35-j*4,-74+j*5)),pt((-40-j*4,-71+j*5)),1)
    elif spec.key=="prism":
        tail=math.sin(age*.14)*8
        poly(spr,[pt((shoulder[0]-13,shoulder[1]-7)),pt((-42,-115)),pt((-60,-81+tail)),pt((-35,-89)),pt((shoulder[0]-3,shoulder[1]+5))],(192,93,43))
        pygame.draw.line(spr,(255,180,90),pt((-41,-108)),pt((-54,-84+tail)),2)
        # Radiant crown ring behind the head; original ceremonial insignia.
        hx,hy=pt(head);hy+=10
        pygame.draw.circle(spr,shade(light,.67),(hx,hy-3),28,2)
        for n in range(6):
            angle=n*math.tau/6 + .14
            a=(hx+math.cos(angle)*29,hy-3+math.sin(angle)*29)
            b=(hx+math.cos(angle)*34,hy-3+math.sin(angle)*34)
            pygame.draw.line(spr,light,a,b,2)
        poly(spr,[pt((hip[0]-16,-65)),pt((hip[0]+11,-66)),pt((hip[0]+14,-33)),pt((hip[0]+2,-25)),pt((hip[0]-12,-35))],(225,205,152))
    # back leg and front leg, jointed for stance and kicks
    for i,foot in enumerate((foot_back,foot_front)):
        is_front=i==1
        start=(hip[0]+(1 if is_front else -1)*hips*.68,hip[1]+2)
        knee=(start[0]*.48+foot[0]*.52+(-4 if is_front else 5), (start[1]+foot[1])*.53-3)
        ankle=(foot[0],foot[1]-9)
        upper=dark if not is_front else shade(dark,1.28)
        segment(spr,pt(start),pt(knee),thigh,thigh*.66,upper,shade(upper,1.38))
        pygame.draw.circle(spr,shade(upper,.85),pt(knee),max(3,round(calf*.87)))
        segment(spr,pt(knee),pt(ankle),calf*1.16,calf*.88,shade(c,.56 if not is_front else .72),shade(light,.63))
        # asymmetric shin plates and strong sole
        poly(spr,[pt((knee[0]-6,knee[1]+1)),pt((knee[0]+6,knee[1])),pt((ankle[0]+7,ankle[1]-3)),pt((ankle[0]-5,ankle[1]-2))],shade(c,.82),width=1)
        poly(spr,[pt((foot[0]-9,foot[1]-11)),pt((foot[0]+7,foot[1]-11)),pt((foot[0]+15,foot[1]-3)),pt((foot[0]+13,foot[1]+1)),pt((foot[0]-10,foot[1]+1))],dark)
        pygame.draw.line(spr,light,pt((foot[0]+2,foot[1]-5)),pt((foot[0]+12,foot[1]-5)),2)
        # Individual boots, straps and shin guard engraving.
        kx,ky=pt(knee)
        if spec.key=="iron":
            pygame.draw.rect(spr,shade(c,.83),(kx-9,ky-6,18,13),border_radius=3)
            pygame.draw.rect(spr,light,(kx-5,ky-3,10,3),border_radius=1)
            for xx in (kx-6,kx+6):pygame.draw.circle(spr,dark,(xx,ky+3),1)
        elif spec.key=="volt":
            pygame.draw.lines(spr,light,False,[pt((knee[0]-5,knee[1]+4)),pt((knee[0]+1,knee[1]+12)),pt((knee[0]-4,knee[1]+17))],2)
        elif spec.key=="shade":
            for j in range(2):
                pygame.draw.line(spr,shade(light,.6),pt((ankle[0]-6,ankle[1]-7-j*5)),pt((ankle[0]+6,ankle[1]-7-j*5)),1)
        else:
            poly(spr,[pt((knee[0]-7,knee[1]-3)),pt((knee[0]+7,knee[1]-3)),pt((knee[0]+4,knee[1]+13)),pt((knee[0],knee[1]+17)),pt((knee[0]-5,knee[1]+12))],(211,194,137),width=1)
    # rear arm
    def arm(hand,back=False):
        sx=shoulder[0]+(-1 if back else 1)*sw*.8;sy=shoulder[1]+4
        elbow=((sx+hand[0])*.5+(-5 if back else 6),(sy+hand[1])*.5+8)
        armc=shade(c,.65 if back else 1.0)
        segment(spr,pt((sx,sy)),pt(elbow),forearm*1.45,forearm*.92,armc,shade(light,.7))
        pygame.draw.circle(spr,shade(armc,.72),pt(elbow),max(3,round(forearm*.85)))
        segment(spr,pt(elbow),pt(hand),forearm*1.14,forearm*.84,dark,shade(c,1.2))
        hx,hy=pt(hand)
        pygame.draw.rect(spr,(15,20,35),(hx-9,hy-8,18,16),border_radius=5)
        pygame.draw.rect(spr,skin if spec.key=="volt" else c,(hx-7,hy-6,14,12),border_radius=4)
        pygame.draw.line(spr,light,(hx-4,hy-4),(hx+5,hy-4),2)
        if spec.key=="iron":
            pygame.draw.rect(spr,dark,(hx-12,hy-11,24,22),border_radius=4)
            pygame.draw.rect(spr,shade(c,1.15),(hx-10,hy-9,20,18),border_radius=3)
            for k in range(3):
                pygame.draw.line(spr,light,(hx-7+k*6,hy-7),(hx-7+k*6,hy+2),2)
        elif spec.key=="volt":
            pygame.draw.line(spr,light,(hx-7,hy+2),(hx+7,hy+2),2)
            pygame.draw.circle(spr,(225,251,255),(hx+3,hy-4),2)
        elif spec.key=="shade":
            pygame.draw.line(spr,light,(hx-5,hy-7),(hx+4,hy-5),2)
        else:
            pygame.draw.circle(spr,light,(hx,hy),7,2)
    arm(hand_back,True)
    # Tailored anatomy: distinct shoulder, waist, ribcage and hip ratios.
    sx,sy=shoulder; hx0,hy0=hip
    def torso_point(width, fraction):
        return pt((sx+(hx0-sx)*fraction+width,sy+(hy0-sy)*fraction))
    torso_pts=[torso_point(-sw,0),torso_point(sw,0),
               torso_point(chest,.33),torso_point(waist,.76),
               torso_point(hips,1.04),torso_point(-hips,1.04),
               torso_point(-waist,.76),torso_point(-chest,.33)]
    poly(spr,torso_pts,c)
    poly(spr,[torso_point(-sw,0),torso_point(-4,.17),torso_point(-6,.73),
              torso_point(-hips,1.04),torso_point(-waist,.76),torso_point(-chest,.33)],shade(c,.61),width=0)
    poly(spr,[torso_point(sw-5,.06),torso_point(chest-3,.34),torso_point(waist-2,.73),
              torso_point(waist-5,.65),torso_point(chest-8,.34)],shade(light,.78),width=0)
    # Individual chest construction, hardware and fitted fabrics.
    if spec.key=="volt":
        poly(spr,[torso_point(-sw,.02),torso_point(-5,.13),torso_point(-7,.65),torso_point(-waist,.76),torso_point(-chest,.33)],dark,width=1)
        poly(spr,[torso_point(5,.07),torso_point(sw,.02),torso_point(chest,.33),torso_point(waist,.76),torso_point(4,.63)],(35,58,95),width=1)
        # Central racing suit, asymmetric lightning patch and cropped tech jacket.
        poly(spr,[torso_point(-6,.12),torso_point(5,.12),torso_point(9,.42),torso_point(4,.73),torso_point(-7,.68),torso_point(-11,.42)],(42,110,151),width=1)
        pygame.draw.lines(spr,light,False,[torso_point(-2,.12),torso_point(3,.34),torso_point(-3,.44),torso_point(3,.63)],2)
        pygame.draw.line(spr,(235,243,253),torso_point(8,.19),torso_point(16,.23),3)
    elif spec.key=="iron":
        for sign in (-1,1):
            poly(spr,[torso_point(sign*3,.05),torso_point(sign*(sw-1),.04),torso_point(sign*chest,.30),torso_point(sign*11,.45),torso_point(sign*3,.30)],shade(c,.80 if sign<0 else 1.13))
            pygame.draw.line(spr,shade(light,.85),torso_point(sign*8,.09),torso_point(sign*(sw-4),.10),2)
        for frac in (.53,.65,.76):
            poly(spr,[torso_point(-waist,frac),torso_point(0,frac+.06),torso_point(waist,frac),torso_point(waist-2,frac+.09),torso_point(-waist+2,frac+.09)],shade(dark,.8),width=1)
    elif spec.key=="shade":
        poly(spr,[torso_point(-sw,0),torso_point(-4,.20),torso_point(3,.58),torso_point(-waist,.79),torso_point(-chest,.32)],(32,23,53))
        poly(spr,[torso_point(sw,0),torso_point(0,.25),torso_point(-1,.52),torso_point(waist,.83),torso_point(chest,.32)],(59,37,92))
        pygame.draw.lines(spr,light,False,[torso_point(-sw+3,.04),torso_point(1,.29),torso_point(-7,.78)],2)
        for frac in (.4,.53,.66):
            pygame.draw.line(spr,shade(light,.67),torso_point(-4,frac),torso_point(4,frac-.03),1)
    else:
        for sign in (-1,1):
            poly(spr,[torso_point(sign*3,.06),torso_point(sign*(sw-2),.04),torso_point(sign*chest,.34),
                      torso_point(sign*8,.54),torso_point(sign*3,.41)],(232,219,180))
            pygame.draw.lines(spr,(247,188,67),False,[torso_point(sign*(sw-4),.10),torso_point(sign*(chest-3),.30),torso_point(sign*8,.49)],2)
        poly(spr,[torso_point(-waist,.58),torso_point(0,.68),torso_point(waist,.58),torso_point(waist,.77),torso_point(0,.89),torso_point(-waist,.77)],(117,91,61))
    pygame.draw.line(spr,dark,torso_point(-hips,.99),torso_point(hips,.99),7)
    pygame.draw.line(spr,light,torso_point(-4,.98),torso_point(4,.98),3)
    if spec.key=="iron":
        for sign in (-1,1):
            px=shoulder[0]+sign*23;py=shoulder[1]+4
            poly(spr,[pt((px-13,py-7)),pt((px+13,py-7)),pt((px+15,py+12)),pt((px-10,py+17))],shade(c,.8))
            pygame.draw.line(spr,light,pt((px-9,py-4)),pt((px+10,py-4)),3)
        pygame.draw.circle(spr,light,pt((shoulder[0],shoulder[1]+20)),9)
        pygame.draw.circle(spr,(91,40,28),pt((shoulder[0],shoulder[1]+20)),5)
    else:
        poly(spr,[pt((shoulder[0],shoulder[1]+8)),pt((shoulder[0]+8,shoulder[1]+18)),pt((shoulder[0],shoulder[1]+27)),pt((shoulder[0]-8,shoulder[1]+18))],light,width=1)
    sx,sy=shoulder
    # High-contrast unique costume motifs.
    if spec.key=="volt":
        pygame.draw.lines(spr,(221,247,255),False,[pt((sx-11,sy+5)),pt((sx-15,sy+19)),pt((sx-6,sy+19)),pt((sx-12,sy+36))],2)
        pygame.draw.line(spr,dark,pt((sx+12,sy+3)),pt((hip[0]+8,hip[1]-6)),3)
        for yy in (sy+23,sy+30):pygame.draw.line(spr,light,pt((sx+9,yy)),pt((sx+15,yy)),1)
    elif spec.key=="iron":
        for yy in (sy+8,sy+33):
            pygame.draw.line(spr,dark,pt((sx-22,yy)),pt((sx-9,yy+3)),3)
            pygame.draw.line(spr,dark,pt((sx+9,yy+3)),pt((sx+22,yy)),3)
        for xx in (sx-15,sx+15):
            pygame.draw.circle(spr,light,pt((xx,sy+31)),2)
        pygame.draw.circle(spr,(255,225,132),pt((sx,sy+20)),3)
    elif spec.key=="shade":
        pygame.draw.line(spr,shade(light,.66),pt((sx-14,sy+3)),pt((hip[0]+10,hip[1]-6)),3)
        pygame.draw.line(spr,dark,pt((sx+13,sy+4)),pt((hip[0]-8,hip[1]-6)),3)
        for j in (0,1,2):pygame.draw.circle(spr,light,pt((sx-12+j*5,sy+31)),1)
    else:
        for sign in (-1,1):
            poly(spr,[pt((sx+sign*7,sy+7)),pt((sx+sign*18,sy+1)),pt((sx+sign*19,sy+13)),pt((sx+sign*10,sy+21))],(230,223,185),width=1)
        pygame.draw.circle(spr,(255,244,181),pt((sx,sy+21)),8)
        pygame.draw.circle(spr,(182,119,51),pt((sx,sy+21)),8,2)
        pygame.draw.line(spr,(192,93,43),pt((hip[0]-14,hip[1]-7)),pt((hip[0]+14,hip[1]-7)),3)
    # Secondary silhouette detail: racer straps, forged hip shields,
    # long angled tails and gold tabards; follows hip and shoulder during attacks.
    hx0,hy0=hip
    if spec.key=="volt":
        for sign in (-1,1):
            poly(spr,[pt((hx0+sign*8,hy0+1)),pt((hx0+sign*(hips+4),hy0-3)),
                      pt((hx0+sign*(hips+2),hy0+10)),pt((hx0+sign*10,hy0+13))],shade(dark,1.25),width=1)
            pygame.draw.line(spr,light,pt((hx0+sign*(hips-2),hy0+2)),pt((hx0+sign*10,hy0+8)),2)
    elif spec.key=="iron":
        for sign in (-1,1):
            poly(spr,[pt((hx0+sign*9,hy0-3)),pt((hx0+sign*25,hy0-3)),pt((hx0+sign*24,hy0+15)),
                      pt((hx0+sign*12,hy0+19)),pt((hx0+sign*9,hy0+9))],shade(c,.86))
            pygame.draw.line(spr,light,pt((hx0+sign*14,hy0+2)),pt((hx0+sign*22,hy0+2)),2)
    elif spec.key=="shade":
        sway=math.sin(age*.16)*5
        for sign in (-1,1):
            poly(spr,[pt((hx0+sign*7,hy0-6)),pt((hx0+sign*15,hy0-5)),
                      pt((hx0+sign*21+sway-lean*.17,hy0+36)),pt((hx0+sign*8+sway*.6,hy0+23))],shade(dark,.92))
            pygame.draw.line(spr,shade(light,.72),pt((hx0+sign*13,hy0+3)),pt((hx0+sign*19+sway-lean*.17,hy0+32)),2)
    else:
        for sign in (-1,1):
            poly(spr,[pt((hx0+sign*6,hy0-4)),pt((hx0+sign*20,hy0-5)),
                      pt((hx0+sign*26,hy0+22)),pt((hx0+sign*17,hy0+34)),pt((hx0+sign*11,hy0+18))],(223,209,171))
            pygame.draw.lines(spr,(230,158,64),False,[pt((hx0+sign*18,hy0)),pt((hx0+sign*23,hy0+21)),pt((hx0+sign*17,hy0+29))],2)
    # Open, expressive faces. Draw behind front arm to preserve pose occlusion.
    hx,hy=pt(head)
    hy+=10
    poly(spr,[(hx-neck,hy+8),(hx+neck,hy+8),(pt(shoulder)[0]+neck,pt(shoulder)[1]+3),
               (pt(shoulder)[0]-neck,pt(shoulder)[1]+3)],skin)
    pygame.draw.line(spr,dark,(hx-neck,hy+15),(pt(shoulder)[0]-neck,pt(shoulder)[1]+4),3)
    if render_head:
        draw_head(spr,spec,(hx,hy),expression or expression_for(f),tick,
                  size={"volt":76,"iron":76,"shade":75,"prism":77}[spec.key])
    arm(hand_front,False)
    # Accent filigree, secondary armour plates and cloth seam details.
    hx,hy=pt(hip)
    pygame.draw.line(spr,shade(light,.72),(hx-11,hy-1),(hx-11,hy+12),1)
    pygame.draw.line(spr,shade(light,.72),(hx+11,hy-1),(hx+11,hy+12),1)
    if spec.key=="volt":
        for k in range(3):
            pygame.draw.line(spr,shade(light,.9),pt((sx-16,sy+8+k*6)),pt((sx-9,sy+8+k*6)),1)
        pygame.draw.circle(spr,light,pt((sx+15,sy+5)),3)
    elif spec.key=="iron":
        for k in range(3):
            pygame.draw.line(spr,shade(light,.75),pt((sx-14,sy+27+k*4)),pt((sx+14,sy+27+k*4)),1)
        pygame.draw.circle(spr,light,pt((sx,sy+20)),4)
    elif spec.key=="shade":
        for k in range(4):
            pygame.draw.line(spr,shade(light,.78),pt((-39,-85+k*11)),pt((-42,-81+k*11+math.sin(age*.12)*4)),1)
    else:
        for k in range(3):
            pygame.draw.line(spr,shade(light,.85),pt((sx-13,sy+29+k*4)),pt((sx+13,sy+29+k*4)),1)
    if f.flash and f.flash%2==1:
        tint=pygame.Surface(spr.get_size(),pygame.SRCALPHA);tint.fill((255,255,255,85))
        # brighten only nontransparent sprite pixels
        spr.fill((35,35,35,0),special_flags=pygame.BLEND_RGB_ADD)
    if f.facing<0:spr=pygame.transform.flip(spr,True,False)
    if state=="ko":spr=pygame.transform.rotate(spr,90 if f.facing==1 else -90)
    if scale!=1:
        spr=pygame.transform.scale(spr,(max(1,int(spr.get_width()*scale)),max(1,int(spr.get_height()*scale))))
    return spr

def draw_fighter(s,f,tick):
    shadow_w=int(76*f.spec.build)
    pygame.draw.ellipse(s,(13,18,30),(int(f.x-shadow_w/2),FLOOR-5,shadow_w,14))
    spr=fighter_surface(f,tick)
    if f.state=="ko":
        s.blit(spr,(int(f.x-spr.get_width()/2),int(FLOOR-spr.get_height()/2-17)))
    else:
        if f.state=="dash" or (f.state=="attack" and f.move_key=="ultimate"):
            for n in (3,2,1):
                ghost=spr.copy();ghost.set_alpha(20+n*12)
                s.blit(ghost,(int(f.x-ANCHOR_X-f.facing*n*15),int(f.y-ANCHOR_Y)))
        s.blit(spr,(int(f.x-ANCHOR_X),int(f.y-ANCHOR_Y)))

def portrait(spec, facing=1, size=(148,164), tick=0, expression=None):
    """High-resolution close-up of the actual fighter, with animated expressions."""
    from .combat import Fighter
    w,h=size
    out=pygame.Surface(size).convert()
    base=shade(spec.dark_color,.67)
    for y in range(h):
        pygame.draw.line(out,blend(base,shade(spec.color,.48),y/max(1,h-1)),(0,y),(w,y))
    for i in range(6):
        xx=i*(w//5)
        pygame.draw.line(out,shade(spec.color,.75),(xx+36,0),(xx-30,h),1)
    pygame.draw.circle(out,shade(spec.color,.9),(w//2,h//2-10),int(min(w,h)*.44),2)
    # Enlarge the costume and draw the face again at portrait resolution.
    spr=fighter_surface(Fighter(spec,0,facing),tick,render_head=False)
    crop=spr.subsurface(pygame.Rect(115,17,110,131))
    result=pygame.transform.smoothscale(crop,(w,int(h*1.10)))
    out.blit(result,(0,0))
    lean={"volt":5,"iron":2,"shade":-4,"prism":1}[spec.key]
    leg={"volt":1.40,"iron":1.42,"shade":1.50,"prism":1.43}[spec.key]
    torso={"volt":1.23,"iron":1.27,"shade":1.24,"prism":1.27}[spec.key]
    hy=ANCHOR_Y-65*leg+(-81+math.sin(tick*.14)*5)*torso+10
    hx=ANCHOR_X+lean+2 if facing==1 else SPRITE_W-1-(ANCHOR_X+lean+2)
    center=((hx-115)*w/110,(hy-17)*h*1.10/131)
    draw_head(out,spec,center,expression or PERSONAL_EXPRESSIONS[spec.key],tick,
              size=round(w*{"volt":.83,"iron":.86,"shade":.84,"prism":.85}[spec.key]),facing=facing)
    pygame.draw.rect(out,spec.light_color,(0,0,w,h),2)
    return out
