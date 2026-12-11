"""Deterministic 60 Hz fighting engine, independent of rendering."""
from dataclasses import dataclass, field
import math
import random

WIDTH, HEIGHT, FLOOR = 960, 540, 432
LEFT, RIGHT = 52, 908
MAX_PULSE = 100
ROUND_SECONDS = 60

@dataclass(frozen=True)
class Move:
    name: str
    startup: int
    active: int
    recovery: int
    damage: int
    reach: int
    height: int
    stun: int
    knock: float
    cost: int = 0
    rush: float = 0
    projectile: bool = False
    launch: float = 0
    low: bool = False
    style: str = "strike"

    @property
    def total(self):
        return self.startup + self.active + self.recovery

@dataclass(frozen=True)
class FighterSpec:
    key: str
    name: str
    title: str
    origin: str
    health: int
    speed: float
    jump: float
    build: float
    color: tuple
    light_color: tuple
    dark_color: tuple
    skin: tuple
    moves: dict

FIGHTERS = (
    FighterSpec("volt", "ZAIRA VOLT", "Relámpago urbano", "Distrito Nébula", 1000, 4.9, 12.1, .93,
                (36,160,225),(144,240,255),(22,48,90),(203,143,101), {
        "light": Move("Jab de fase",5,4,11,58,66,115,16,4),
        "heavy": Move("Impacto de arco",12,6,19,105,100,100,25,8),
        "special": Move("Descarga fugaz",8,9,23,162,120,115,34,12,35,6.1),

        "kick": Move("Tacón de tránsito",7,5,14,74,117,115,19,5,style="kick"),
        "sweep": Move("Cable a tierra",10,6,18,82,110,25,25,7,low=True,style="sweep"),
        "upper": Move("Ascenso de arco",9,6,21,96,83,143,27,7,launch=9.5,style="upper"),
        "air": Move("Perno celeste",6,9,13,70,91,66,22,6,style="air"),
        "ultimate": Move("APAGÓN TOTAL",19,13,40,350,168,115,44,17,100,8.5,style="ultimate"),
    }),
    FighterSpec("iron", "BRONT FERRUM", "Coloso de hierro", "Santuario de Ceniza", 1160, 3.5, 10.5, 1.28,
                (180,77,39),(255,192,93),(76,43,42),(151,108,86), {
        "light": Move("Martillo corto",7,5,13,73,74,115,18,6),
        "heavy": Move("Ruptura",15,7,24,146,120,105,30,11),
        "special": Move("Núcleo volcánico",15,10,25,214,140,115,38,15,40,2.0),

        "kick": Move("Pisotón de fragua",11,7,20,113,121,109,27,8,style="kick"),
        "sweep": Move("Raíz de escoria",15,8,24,130,132,25,30,12,low=True,style="sweep"),
        "upper": Move("Yunque ascendente",13,7,25,148,94,143,33,10,launch=11,style="upper"),
        "air": Move("Meteorito de hierro",11,9,20,105,101,66,27,9,style="air"),
        "ultimate": Move("JUICIO DE LA FORJA",28,10,49,420,225,101,50,20,100,2.1,style="ultimate"),
    }),
    FighterSpec("shade", "NOX VELA", "Sombra errante", "Andén Boreal", 900, 5.7, 12.8, .85,
                (126,80,218),(220,174,255),(43,31,88),(187,164,184), {
        "light": Move("Corte de sombra",4,4,10,49,68,115,15,3),
        "heavy": Move("Eclipse",9,6,17,92,112,100,24,8),
        "special": Move("Orbe umbrío",11,2,21,142,85,115,29,9,32,0,True),

        "kick": Move("Talón espectral",5,5,12,67,124,113,17,5,style="kick"),
        "sweep": Move("Segador rasante",8,6,15,73,126,25,23,7,low=True,style="sweep"),
        "upper": Move("Ascenso sin luna",7,6,17,85,88,143,24,6,launch=10,style="upper"),
        "air": Move("Caída del velo",5,9,12,64,100,66,20,6,style="air"),
        "ultimate": Move("ECLIPSE ETERNO",23,4,43,335,110,108,43,16,100,0,True,style="ultimate"),
    }),
    FighterSpec("prism", "IRIA PRISMA", "Guardiana del alba", "Santuario de Ceniza", 1030, 4.1, 11.5, 1.04,
                (230,169,69),(255,248,189),(74,80,91),(122,78,58), {
        "light": Move("Pulso solar",6,4,12,64,73,115,17,5),
        "heavy": Move("Órbita dorada",12,6,18,115,106,103,27,9),
        "special": Move("Proyección prisma",10,2,25,166,85,115,33,10,38,0,True),

        "kick": Move("Órbita creciente",8,6,16,86,131,114,22,7,style="kick"),
        "sweep": Move("Corona rasante",11,7,19,96,122,25,26,8,low=True,style="sweep"),
        "upper": Move("Cénit radiante",10,7,20,110,90,143,29,8,launch=10,style="upper"),
        "air": Move("Rayo descendente",7,9,16,81,105,66,23,7,style="air"),
        "ultimate": Move("SOL DEL ÚLTIMO DÍA",25,4,44,375,110,110,46,18,100,0,True,style="ultimate"),
    }),
)

@dataclass
class Input:
    move: int = 0
    jump: bool = False
    guard: bool = False
    light: bool = False
    heavy: bool = False
    special: bool = False
    dash: bool = False
    kick: bool = False
    sweep: bool = False
    upper: bool = False
    ultimate: bool = False

@dataclass
class Fighter:
    spec: FighterSpec
    x: float
    facing: int
    hp: int = field(init=False)
    y: float = FLOOR
    vy: float = 0
    pulse: float = 25
    state: str = "idle"
    move_key: str = ""
    attack_tick: int = 0
    connected: bool = False
    stun: int = 0
    guard_stun: bool = False
    flash: int = 0
    knockback: float = 0
    dash_ticks: int = 0
    dash_dir: int = 1
    dash_cd: int = 0
    guarding: bool = False
    combo: int = 0
    combo_timer: int = 0
    wins: int = 0
    grounded: bool = True
    age: int = 0

    def __post_init__(self):
        self.hp = self.spec.health

    @property
    def hurtbox(self):
        w = 24 * self.spec.build
        height = {"volt":190,"iron":203,"shade":198,"prism":195}[self.spec.key]
        return (self.x-w, self.y-height, self.x+w, self.y-4)

    @property
    def move(self):
        return self.spec.moves.get(self.move_key)

    def reset(self, x, facing):
        wins = self.wins
        self.__dict__.update(Fighter(self.spec,x,facing).__dict__)
        self.wins = wins

    def attack_box(self):
        m = self.move
        if not m:
            return (0,0,0,0)
        front = self.x + self.facing * 15
        edge = self.x + self.facing * m.reach
        return (min(front,edge), self.y-m.height-27, max(front,edge), self.y-m.height+25)

    def begin_attack(self, key):
        m = self.spec.moves[key]
        if self.pulse < m.cost:
            return False
        self.pulse -= m.cost
        self.move_key = key
        self.attack_tick = 0
        self.state = "attack"
        self.connected = False
        self.guarding = False
        return True

@dataclass
class Projectile:
    owner: int
    x: float
    y: float
    vx: float
    move: Move
    color: tuple
    life: int = 95

    @property
    def box(self):
        r=25 if self.move.style=="ultimate" else 14
        return (self.x-r,self.y-r,self.x+r,self.y+r)

@dataclass(frozen=True)
class HitEvent:
    kind: str
    x: float
    y: float
    owner: int
    damage: int = 0
    color: tuple = (255,255,255)
    move_key: str = ""

def overlap(a,b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]

class Match:
    def __init__(self, first=0, second=1, rounds_to_win=2):
        self.fighters = [Fighter(FIGHTERS[first],265,1),Fighter(FIGHTERS[second],695,-1)]
        self.rounds_to_win = rounds_to_win
        self.round_number = 1
        self.phase = "intro"
        self.phase_ticks = 125
        self.time_ticks = ROUND_SECONDS*60
        self.winner = None
        self.round_winner = None
        self.projectiles = []
        self.events = []
        self.tick = 0
        self.freeze = 0

    @property
    def seconds(self):
        return max(0,math.ceil(self.time_ticks/60))

    def next_round(self):
        self.round_number += 1
        for f,x,face in zip(self.fighters,(265,695),(1,-1)):
            f.reset(x,face)
        self.projectiles.clear()
        self.phase = "intro"
        self.phase_ticks = 120
        self.time_ticks = ROUND_SECONDS*60
        self.round_winner = None
        self.freeze = 0

    def finish_round(self):
        f,g = self.fighters
        if f.hp <= 0 and g.hp <= 0: winner = None
        elif f.hp <= 0: winner = 1
        elif g.hp <= 0: winner = 0
        else:
            ratios = (f.hp/f.spec.health,g.hp/g.spec.health)
            winner = None if abs(ratios[0]-ratios[1]) < .00001 else int(ratios[1] > ratios[0])
        self.round_winner = winner
        if winner is not None:
            self.fighters[winner].wins += 1
        self.phase = "round_over"
        self.phase_ticks = 120
        self.projectiles.clear()
        for f in self.fighters:
            f.move_key = ""
            f.attack_tick = 0
            f.guarding = False
            f.state = "ko" if f.hp<=0 else "idle"
            f.y = FLOOR
            f.vy = 0
        self.events.append(HitEvent("round",480,200,winner if winner is not None else -1))

    def _movement(self,f,g,controls):
        f.age += 1
        f.flash=max(0,f.flash-1)
        f.dash_cd=max(0,f.dash_cd-1)
        f.combo_timer=max(0,f.combo_timer-1)
        if f.combo_timer==0: f.combo=0
        if f.hp<=0: f.state="ko"; return
        if f.state not in ("attack","dash","hit"):
            f.facing = 1 if g.x >= f.x else -1
        f.guarding=False
        if f.stun:
            f.stun-=1
            f.state="guard" if f.guard_stun and f.grounded else "hit"
            f.guarding=f.guard_stun and f.grounded
            f.x+=f.knockback
            f.knockback*=.83
        elif f.state=="attack" and f.move:
            m=f.move
            f.attack_tick+=1
            if m.rush and f.attack_tick<=m.startup+m.active:
                f.x+=m.rush*f.facing
            if f.attack_tick>=m.total:
                f.move_key=""
                f.state="idle" if f.grounded else "jump"
        elif f.dash_ticks and f.grounded and (controls.kick or controls.ultimate) and f.begin_attack("ultimate" if controls.ultimate else "kick"):
            # Allow a shoulder-button chord after the dash already started.
            f.dash_ticks=0
            self.events.append(HitEvent("attack",f.x,f.y-f.move.height,self.fighters.index(f),color=f.spec.light_color,move_key=f.move_key))
        elif f.dash_ticks:
            f.state="dash"
            f.x += f.dash_dir*12
            f.dash_ticks -= 1
            if not f.dash_ticks: f.state="idle"
        else:
            f.state="idle" if f.grounded else "jump"
            # Directional modifiers and dedicated controls use the same engine inputs.
            attack = ("ultimate" if controls.ultimate else
                      "air" if not f.grounded and (controls.light or controls.heavy or controls.kick) else
                      "upper" if controls.upper and f.grounded else
                      "sweep" if controls.sweep and f.grounded else
                      "kick" if controls.kick and f.grounded else
                      "special" if controls.special else
                      "heavy" if controls.heavy else "light" if controls.light else "")
            if attack and (attack!="ultimate" or f.grounded) and f.begin_attack(attack):
                self.events.append(HitEvent("attack",f.x,f.y-f.move.height,self.fighters.index(f),color=f.spec.light_color,move_key=attack))
            elif controls.guard and f.grounded:
                f.state="guard"; f.guarding=True
            elif controls.dash and f.grounded and not f.dash_cd:
                f.dash_ticks=8; f.dash_cd=28; f.dash_dir=controls.move or f.facing; f.state="dash"
                self.events.append(HitEvent("dash",f.x,f.y-15,self.fighters.index(f),color=f.spec.color))
            else:
                if controls.jump and f.grounded:
                    f.vy=-f.spec.jump; f.grounded=False; f.state="jump"
                if controls.move:
                    f.x+=max(-1,min(1,controls.move))*f.spec.speed*(1 if f.grounded else .85)
                    if f.grounded:f.state="walk"
        # Gravity continues during attacks and hit-stun.
        if not f.grounded:
            f.y+=f.vy; f.vy+=.66
            if f.y>=FLOOR:
                f.y=FLOOR; f.vy=0; f.grounded=True
        f.x=max(LEFT,min(RIGHT,f.x))

    def _separate(self):
        f,g=self.fighters
        if abs(f.y-g.y)>70:return
        gap=35*(f.spec.build+g.spec.build)/2
        if abs(f.x-g.x)<gap:
            direction=1 if g.x>=f.x else -1
            overlap_amount=gap-abs(g.x-f.x)
            if f.x<=LEFT+1 or f.x>=RIGHT-1:
                g.x=max(LEFT,min(RIGHT,g.x+direction*overlap_amount))
            elif g.x<=LEFT+1 or g.x>=RIGHT-1:
                f.x=max(LEFT,min(RIGHT,f.x-direction*overlap_amount))
            else:
                f.x=max(LEFT,min(RIGHT,f.x-direction*overlap_amount/2))
                g.x=max(LEFT,min(RIGHT,g.x+direction*overlap_amount/2))

    def _hit(self,owner,victim,m,origin):
        attacker=self.fighters[owner]; defender=self.fighters[victim]
        direction=1 if defender.x>=origin else -1
        blocked=defender.guarding and defender.facing==-direction and defender.grounded
        damage=max(1,int(m.damage*.12)) if blocked and m.cost else (0 if blocked else m.damage)
        defender.hp=max(0,defender.hp-damage)
        defender.move_key=""
        defender.attack_tick=0
        defender.dash_ticks=0
        defender.stun=8 if blocked else m.stun
        defender.guard_stun=blocked
        defender.state="guard" if blocked else "hit"
        defender.knockback=direction*m.knock*(.45 if blocked else 1)
        defender.flash=3 if blocked else 7
        if m.launch and not blocked and defender.hp>0:
            defender.vy=-m.launch
            defender.grounded=False
        if m.low and not blocked and defender.hp>0:
            defender.vy=-5
            defender.grounded=False
        attacker.pulse=min(MAX_PULSE,attacker.pulse+(3 if blocked else (9 if m.cost==0 else 0)))
        defender.pulse=min(MAX_PULSE,defender.pulse+(4 if blocked else 7))
        if not blocked:
            attacker.combo=(attacker.combo+1) if attacker.combo_timer else 1
            attacker.combo_timer=70
        key=next((key for key,move in attacker.spec.moves.items() if move is m),"")
        self.freeze=max(self.freeze,2 if blocked else (12 if key=="ultimate" else 5 if m.cost else 3))
        self.events.append(HitEvent("block" if blocked else "hit",defender.x-direction*15,defender.y-m.height,owner,damage,attacker.spec.light_color,key))

    def step(self,a=Input(),b=Input()):
        self.events=[]
        self.tick+=1
        if self.phase=="match_over": return self.events
        if self.phase=="intro":
            self.phase_ticks-=1
            if self.phase_ticks<=0:self.phase="fight"
            return self.events
        if self.phase=="round_over":
            self.phase_ticks-=1
            if self.phase_ticks<=0:
                if any(f.wins>=self.rounds_to_win for f in self.fighters):
                    self.winner=next(i for i,f in enumerate(self.fighters) if f.wins>=self.rounds_to_win)
                    self.phase="match_over"
                else:self.next_round()
            return self.events
        if self.freeze:
            self.freeze-=1
            # Accept attack input after freeze on subsequent input frames.
            return self.events
        self.time_ticks-=1
        self._movement(self.fighters[0], self.fighters[1], a)
        self._movement(self.fighters[1], self.fighters[0], b)
        self._separate()
        impacts=[]
        for i, f in enumerate(self.fighters):
            m=f.move
            if f.state!="attack" or m is None or f.connected:continue
            if m.startup<=f.attack_tick<m.startup+m.active:
                if m.projectile:
                    self.projectiles.append(Projectile(i,f.x+f.facing*43,f.y-m.height,(12 if f.move_key=="ultimate" else 8.5)*f.facing,m,f.spec.light_color))
                    f.connected=True
                    self.events.append(HitEvent("pulse",f.x,f.y-m.height,i,color=f.spec.light_color,move_key=f.move_key))
                elif overlap(f.attack_box(),self.fighters[1-i].hurtbox):
                    f.connected=True
                    impacts.append((i,1-i,m,f.x))
        remaining=[]
        for p in self.projectiles:
            p.x+=p.vx;p.life-=1
            if overlap(p.box,self.fighters[1-p.owner].hurtbox):
                impacts.append((p.owner,1-p.owner,p.move,p.x-p.vx))
            elif p.life>0 and LEFT-30<p.x<RIGHT+30:
                remaining.append(p)
        self.projectiles=remaining
        for impact in impacts:self._hit(*impact)
        if any(f.hp<=0 for f in self.fighters) or self.time_ticks<=0:
            self.finish_round()
        return self.events

class CPU:
    def __init__(self,difficulty=1,seed=None):
        self.rng=random.Random(seed)
        self.difficulty=max(0,min(2,difficulty))
        self.cooldown=0
        self.movement=0
        self.guard_time=0

    def play(self,match,index=1):
        me=match.fighters[index]; other=match.fighters[1-index]
        if match.phase!="fight" or me.hp<=0:return Input()
        if me.stun or me.state=="attack" or me.dash_ticks:return Input()
        direction=1 if other.x>me.x else -1
        distance=abs(other.x-me.x)
        if self.guard_time:
            self.guard_time-=1
            return Input(guard=True)
        if self.cooldown:
            self.cooldown-=1
            return Input(move=self.movement)
        r=self.rng.random()
        self.cooldown=self.rng.randint(9,20)-(self.difficulty*2)
        self.movement=0
        danger=other.state=="attack" and distance < 155
        if danger and self.rng.random()<(.35,.54,.74)[self.difficulty] and me.grounded:
            self.guard_time=self.rng.randint(5,15)
            return Input(guard=True)
        if me.grounded and me.pulse>=100 and distance < (530 if me.spec.moves["ultimate"].projectile else me.spec.moves["ultimate"].reach+20) and r<.7:
            return Input(ultimate=True)
        if not other.grounded and me.grounded and distance < 100 and r<.7:
            return Input(upper=True)
        if not me.grounded and distance<115 and r<.55:
            return Input(light=True)
        if distance>150:
            if me.pulse>=me.spec.moves["special"].cost and me.spec.moves["special"].projectile and r<.4:
                return Input(special=True)
            self.movement=direction
            return Input(move=direction,dash=distance>225 and r<.44,jump=distance>190 and r>.86)
        if distance<me.spec.moves["light"].reach-4:
            if r<.13:self.movement=-direction;return Input(move=-direction)
            if me.pulse>=me.spec.moves["special"].cost and r>.79:return Input(special=True)
            return Input(light=r<.44,heavy=.44<=r<.64,kick=.64<=r<.82,sweep=r>=.82)
        if me.pulse>=me.spec.moves["special"].cost and r>.76:return Input(special=True)
        if distance<me.spec.moves["kick"].reach+5 and r>.55:return Input(kick=True)
        if distance<me.spec.moves["heavy"].reach+5 and r>.36:return Input(heavy=True)
        self.movement=direction
        return Input(move=direction,jump=r<.09)
