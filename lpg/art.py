"""Original procedural 2D art, drawn entirely from local code."""
import math
import random
import pygame
from .combat import WIDTH, HEIGHT, FLOOR, FIGHTERS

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

def fighter_surface(f, tick=0, scale=1.0):
    """Paint an articulated original fighter; motion uses distinct combat poses."""
    spec=f.spec; c=spec.color; light=spec.light_color; dark=spec.dark_color; skin=spec.skin
    body=spec.build
    spr=pygame.Surface((260,223),pygame.SRCALPHA)
    cx,cy=130,199
    age=f.age+tick
    state=f.state
    idle=math.sin(age*.1)*2
    stride=math.sin(age*.28)*18 if state=="walk" else 0
    lean=0; crouch=0
    hand_front=(28,-83); hand_back=(-26,-83)
    foot_front=(24,0); foot_back=(-22,0)
    if state=="walk":
        foot_front=(24+stride,-max(0,math.sin(age*.28))*5);foot_back=(-22-stride,-max(0,-math.sin(age*.28))*5)
        hand_front=(26-stride*.45,-85);hand_back=(-27+stride*.45,-82)
    elif state=="jump":
        foot_front=(31,-12);foot_back=(-24,-28);hand_front=(38,-98);hand_back=(-32,-108)
        crouch=5
    elif state=="guard":
        crouch=10;hand_front=(40,-111);hand_back=(32,-84);lean=-6
    elif state=="dash":
        lean=18;foot_front=(31,-2);foot_back=(-34,-2);hand_front=(35,-75);hand_back=(-35,-94)
    elif state=="hit":
        lean=-17;hand_front=(26,-78);hand_back=(-43,-102);foot_front=(24,0);foot_back=(-23,0)
    elif state=="attack" and f.move:
        m=f.move
        progress=f.attack_tick
        active=(m.startup<=progress<m.startup+m.active)
        p=min(1,progress/max(1,m.startup)) if progress<m.startup+m.active else max(0,1-(progress-m.startup-m.active)/max(1,m.recovery))
        if f.move_key=="light":
            lean=6*p;hand_front=(28+59*p,-84+2*p);hand_back=(-24,-92)
        elif f.move_key=="heavy":
            lean=-6*p;hand_back=(-34,-99);hand_front=(34,-108)
            foot_front=(24+73*p,-76*p)
        else:
            lean=10*p;hand_front=(30+47*p,-91);hand_back=(12+31*p,-105)
            foot_front=(27,0);foot_back=(-29,0)
            if active:
                pygame.draw.circle(spr,(*light,95),(cx+int(67*p),cy-88),26,3)
    hip=(lean*.45,-65+crouch)
    shoulder=(lean,-116+crouch+idle)
    head=(lean+2,-146+crouch+idle)
    def pt(xy):return (int(cx+xy[0]),int(cy+xy[1]))
    # moving coats/scarves establish different silhouettes
    if spec.key=="shade":
        tail=math.sin(age*.14)*7
        poly(spr,[pt((shoulder[0]-12,shoulder[1]-3)),pt((-37-abs(lean),-105)),pt((-53,-28+tail)),pt((-20,-44)),pt((hip[0]-7,-58))],dark)
        pygame.draw.line(spr,c,pt((-39,-93)),pt((-47,-30+tail)),3)
    elif spec.key=="prism":
        tail=math.sin(age*.14)*8
        poly(spr,[pt((shoulder[0]-13,shoulder[1]-7)),pt((-42,-115)),pt((-60,-81+tail)),pt((-35,-89)),pt((shoulder[0]-3,shoulder[1]+5))],(192,93,43))
    # back leg and front leg, jointed for stance and kicks
    for i,foot in enumerate((foot_back,foot_front)):
        is_front=i==1
        start=(hip[0]+(10 if is_front else -11)*body,hip[1]+2)
        knee=(start[0]*.48+foot[0]*.52+(-4 if is_front else 5), (start[1]+foot[1])*.53-3)
        ankle=(foot[0],foot[1]-9)
        upper=dark if not is_front else shade(dark,1.28)
        segment(spr,pt(start),pt(knee),13*body,10*body,upper,shade(upper,1.38))
        segment(spr,pt(knee),pt(ankle),10*body,8*body,shade(c,.56 if not is_front else .72),shade(light,.63))
        # asymmetric shin plates and strong sole
        poly(spr,[pt((knee[0]-6,knee[1]+1)),pt((knee[0]+6,knee[1])),pt((ankle[0]+7,ankle[1]-3)),pt((ankle[0]-5,ankle[1]-2))],shade(c,.82),width=1)
        poly(spr,[pt((foot[0]-9,foot[1]-11)),pt((foot[0]+7,foot[1]-11)),pt((foot[0]+15,foot[1]-3)),pt((foot[0]+13,foot[1]+1)),pt((foot[0]-10,foot[1]+1))],dark)
        pygame.draw.line(spr,light,pt((foot[0]+2,foot[1]-5)),pt((foot[0]+12,foot[1]-5)),2)
    # rear arm
    def arm(hand,back=False):
        sx=shoulder[0]+(-15 if back else 16)*body;sy=shoulder[1]+4
        elbow=((sx+hand[0])*.5+(-5 if back else 6),(sy+hand[1])*.5+8)
        armc=shade(c,.65 if back else 1.0)
        segment(spr,pt((sx,sy)),pt(elbow),11*body,8*body,armc,shade(light,.7))
        segment(spr,pt(elbow),pt(hand),9*body,7*body,dark,shade(c,1.2))
        hx,hy=pt(hand)
        pygame.draw.rect(spr,(15,20,35),(hx-9,hy-8,18,16),border_radius=5)
        pygame.draw.rect(spr,skin if spec.key=="volt" else c,(hx-7,hy-6,14,12),border_radius=4)
        pygame.draw.line(spr,light,(hx-4,hy-4),(hx+5,hy-4),2)
    arm(hand_back,True)
    # costume chest, chest and waist gradients
    torso_pts=[pt((shoulder[0]-19*body,shoulder[1]-1)),pt((shoulder[0]+19*body,shoulder[1]-1)),
               pt((hip[0]+15*body,hip[1]+3)),pt((hip[0]-15*body,hip[1]+3))]
    poly(spr,torso_pts,c)
    poly(spr,[torso_pts[0],pt((shoulder[0]-2,shoulder[1]+9)),pt((hip[0]-5,hip[1]+3)),torso_pts[3]],shade(c,.7),width=0)
    poly(spr,[pt((shoulder[0]+7,shoulder[1]+5)),pt((shoulder[0]+13,shoulder[1]+10)),pt((hip[0]+8,hip[1]-3)),pt((hip[0]+3,hip[1]-3))],shade(light,.78),width=0)
    pygame.draw.line(spr,dark,pt((hip[0]-16*body,hip[1]-4)),pt((hip[0]+16*body,hip[1]-4)),7)
    pygame.draw.line(spr,light,pt((hip[0]-3,hip[1]-5)),pt((hip[0]+4,hip[1]-5)),3)
    if spec.key=="iron":
        for sign in (-1,1):
            px=shoulder[0]+sign*23;py=shoulder[1]+4
            poly(spr,[pt((px-13,py-7)),pt((px+13,py-7)),pt((px+15,py+12)),pt((px-10,py+17))],shade(c,.8))
            pygame.draw.line(spr,light,pt((px-9,py-4)),pt((px+10,py-4)),3)
        pygame.draw.circle(spr,light,pt((shoulder[0],shoulder[1]+20)),9)
        pygame.draw.circle(spr,(91,40,28),pt((shoulder[0],shoulder[1]+20)),5)
    else:
        poly(spr,[pt((shoulder[0],shoulder[1]+8)),pt((shoulder[0]+8,shoulder[1]+18)),pt((shoulder[0],shoulder[1]+27)),pt((shoulder[0]-8,shoulder[1]+18))],light,width=1)
    # neck, head silhouettes, hair and visor
    hx,hy=pt(head)
    pygame.draw.rect(spr,dark,(hx-7,hy+14,14,15))
    if spec.key=="iron":
        poly(spr,[(hx-16,hy-9),(hx+14,hy-13),(hx+18,hy+4),(hx+10,hy+20),(hx-12,hy+16)],dark)
        pygame.draw.rect(spr,c,(hx-12,hy-9,24,15),border_radius=3)
        pygame.draw.rect(spr,light,(hx+2,hy+2,14,4))
        pygame.draw.line(spr,shade(light,.75),(hx-9,hy+12),(hx+8,hy+12),2)
    elif spec.key=="shade":
        poly(spr,[(hx-18,hy+7),(hx-16,hy-8),(hx,hy-20),(hx+15,hy-7),(hx+17,hy+10),(hx+8,hy+19),(hx-10,hy+18)],dark)
        poly(spr,[(hx-8,hy-5),(hx+10,hy-7),(hx+13,hy+7),(hx+3,hy+14),(hx-7,hy+8)],(199,187,211))
        pygame.draw.line(spr,light,(hx+1,hy+1),(hx+11,hy-1),3)
    else:
        poly(spr,[(hx-13,hy-10),(hx+10,hy-12),(hx+14,hy+5),(hx+9,hy+16),(hx-5,hy+19),(hx-14,hy+9)],skin)
        pygame.draw.line(spr,shade(skin,.6),(hx+4,hy+9),(hx+9,hy+8),2)
        pygame.draw.line(spr,(15,22,38),(hx+3,hy),(hx+11,hy-1),2)
        if spec.key=="volt":
            poly(spr,[(hx-14,hy+1),(hx-22,hy-13),(hx-8,hy-10),(hx-7,hy-24),(hx+2,hy-15),(hx+17,hy-21),(hx+11,hy-6),(hx-3,hy-3)],(31,49,81))
            pygame.draw.line(spr,light,(hx-12,hy-11),(hx+6,hy-12),3)
        else:
            poly(spr,[(hx-16,hy+5),(hx-15,hy-13),(hx+2,hy-20),(hx+15,hy-7),(hx+3,hy-3),(hx-5,hy+1),(hx-6,hy+12)],(220,190,116))
            poly(spr,[(hx-15,hy-7),(hx-25,hy-2),(hx-27,hy+16),(hx-20,hy+27),(hx-15,hy+12)],(178,130,78))
    arm(hand_front,False)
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
        s.blit(spr,(int(f.x-130),int(f.y-199)))
