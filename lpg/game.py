"""LPG original arcade fighting game. Keyboard, local versus, and gamepads."""
from __future__ import annotations

import math
import os
import random
import struct
import sys
from pathlib import Path
from array import array
import pygame

from . import __version__, __author__
from .combat import WIDTH, HEIGHT, FLOOR, FIGHTERS, Fighter, Input, Match, CPU
from .art import STAGES, make_stage, stage_ambient, fighter_surface, draw_fighter, shade, portrait
from .dialogue import opening, closing

WHITE=(239,244,255); MUTED=(162,177,207); DARK=(12,17,31); PANEL=(22,29,49)
LINE=(57,72,109); ACCENT=(101,236,225); GOLD=(255,204,102); RED=(255,99,119)
CONTROLS = [
    dict(left=pygame.K_a,right=pygame.K_d,jump=pygame.K_w,guard=pygame.K_s,light=pygame.K_f,heavy=pygame.K_g,special=pygame.K_h,dash=pygame.K_r),
    dict(left=pygame.K_LEFT,right=pygame.K_RIGHT,jump=pygame.K_UP,guard=pygame.K_DOWN,light=pygame.K_j,heavy=pygame.K_k,special=pygame.K_l,dash=pygame.K_u),
]

class Sound:
    def __init__(self):
        self.sounds={}
        self.muted=False
        self.track=None
        self.music_started=False
        self.music_dir=Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parents[1]))/'assets'/'music'
        try:
            rate,fmt,channels=pygame.mixer.get_init() or (0,0,0)
            if not rate:return
            for key,freq,duration in [("hit",145,.09),("block",415,.055),("pulse",520,.16),("select",690,.05),("round",210,.32),("dash",280,.045)]:
                samples=array("h")
                rng=random.Random(77+freq)
                for n in range(int(rate*duration)):
                    t=n/rate
                    env=max(0,1-t/duration)**2
                    tone=math.sin(2*math.pi*(freq*t-100*t*t))
                    noise=rng.uniform(-1,1)*(.55 if key=="hit" else .12)
                    val=int(11500*env*(tone*.52+noise))
                    samples.extend([val]*channels)
                self.sounds[key]=pygame.mixer.Sound(buffer=samples.tobytes())
        except (pygame.error,ValueError):self.sounds={}
    def play(self,key):
        if not self.muted and key in self.sounds:self.sounds[key].play()
    def toggle(self):
        self.muted=not self.muted
        try:pygame.mixer.music.set_volume(0.0 if self.muted else .64)
        except pygame.error:pass
    def music(self,key):
        if key==self.track:return self.music_started
        self.track=key;self.music_started=False
        path=self.music_dir/(key+".wav")
        if not pygame.mixer.get_init() or not path.is_file():return False
        try:
            pygame.mixer.music.load(str(path))
            pygame.mixer.music.set_volume(0.0 if self.muted else .64)
            pygame.mixer.music.play(-1,fade_ms=180)
            self.music_started=True
        except pygame.error:pass
        return self.music_started

class Controller:
    def __init__(self):
        self.pads=[]
        self.previous=[{},{}]
        self.refresh()
    def refresh(self):
        self.pads=[]
        for i in range(min(2,pygame.joystick.get_count())):
            try:
                joystick=pygame.joystick.Joystick(i);joystick.init();self.pads.append(joystick)
            except pygame.error: pass
    def pad_state(self,i):
        if i>=len(self.pads):return {}
        try:
            p=self.pads[i]
            def btn(n):return p.get_button(n) if n<p.get_numbuttons() else False
            axis=p.get_axis(0) if p.get_numaxes()>0 else 0
            hat=p.get_hat(0) if p.get_numhats() else (0,0)
            return dict(left=axis<-.35 or hat[0]<0,right=axis>.35 or hat[0]>0,
                        jump=btn(0) or hat[1]>0,guard=btn(4) or hat[1]<0,
                        light=btn(2),heavy=btn(3),special=btn(1),dash=btn(5))
        except pygame.error:return {}
    def get(self,index):
        keys=pygame.key.get_pressed()
        pad=self.pad_state(index)
        active={key:bool(keys[value]) or bool(pad.get(key)) for key,value in CONTROLS[index].items()}
        old=self.previous[index];self.previous[index]=active
        edge=lambda k:active[k] and not old.get(k,False)
        return Input(int(active["right"])-int(active["left"]),edge("jump"),active["guard"],edge("light"),edge("heavy"),edge("special"),edge("dash"))

class Game:
    def __init__(self,test=False):
        pygame.mixer.pre_init(44100,-16,1,512)
        pygame.init();pygame.joystick.init()
        self.window=pygame.display.set_mode((960,540) if test else (1200,675),pygame.RESIZABLE)
        pygame.display.set_caption("LPG · Liga del Pulso — Nah086")
        self.s=pygame.Surface((WIDTH,HEIGHT)).convert()
        icon=pygame.Surface((64,64),pygame.SRCALPHA)
        pygame.draw.rect(icon,(18,26,47),(2,2,60,60),border_radius=12)
        pygame.draw.lines(icon,ACCENT,False,[(7,33),(19,33),(25,16),(34,49),(42,25),(47,33),(57,33)],4)
        pygame.display.set_icon(icon)
        self.backgrounds=[make_stage(i) for i in range(len(STAGES))]
        self.fonts={};self.clock=pygame.time.Clock()
        self.sound=Sound();self.controls=Controller()
        self.state="menu";self.mode="cpu";self.difficulty=1;self.choices=[0,1];self.cursor=0
        self.select_player=0;self.stage=0;self.match=None;self.ai=CPU(1);self.alive=True;self.paused=False
        self.ticks=0;self.particles=[];self.shake=0;self.buttons=[];self.fullscreen=False
        self.dialogue=[];self.dialogue_index=0;self.dialogue_reveal=0;self.dialogue_kind=""
        self.outro_started=False
        self.portraits={(spec.key,facing):portrait(spec,facing,(142,160)) for spec in FIGHTERS for facing in (-1,1)}
        self.sound.music("menu")
    def font(self,size,bold=False):
        k=(size,bold)
        if k not in self.fonts:
            self.fonts[k]=pygame.font.SysFont("bahnschrift" if bold else "segoeui",size,bold=bold)
        return self.fonts[k]
    def text(self,text,x,y,size=20,color=WHITE,bold=False,anchor="topleft",surface=None):
        surface=surface or self.s
        img=self.font(size,bold).render(str(text),True,color)
        rect=img.get_rect();setattr(rect,anchor,(int(x),int(y)));surface.blit(img,rect)
        return rect
    def button(self,label,detail,x,y,w,h,index,selected=False,click=None):
        rect=pygame.Rect(x,y,w,h)
        pygame.draw.rect(self.s,(35,52,74) if selected else PANEL,rect,border_radius=8)
        pygame.draw.rect(self.s,ACCENT if selected else LINE,rect,2 if selected else 1,border_radius=8)
        if selected:pygame.draw.rect(self.s,ACCENT,(x+3,y+8,4,h-16),border_radius=2)
        self.text(label,x+17,y+10,21,WHITE,True)
        if detail:self.text(detail,x+17,y+37,12,MUTED)
        self.buttons.append((rect,index,click))
    def overlay(self,color,alpha):
        layer=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA);layer.fill((*color,alpha));self.s.blit(layer,(0,0))
    def backdrop(self,index=0,alpha=155):
        self.s.blit(self.backgrounds[index],(0,0));stage_ambient(self.s,index,self.ticks);self.overlay(DARK,alpha)
    def topbar(self,title,subtitle=""):
        self.text("LPG  /  LIGA DEL PULSO",30,21,14,ACCENT,True)
        self.text(title,30,45,36,WHITE,True)
        if subtitle:self.text(subtitle,32,91,14,MUTED)
        pygame.draw.line(self.s,LINE,(32,117),(928,117),1)
    def footer(self,left="← → / Enter   ·   Esc volver"):
        self.text(left,32,514,13,MUTED)
        self.text(f"NAH086  /  V{__version__}   ·   M audio",928,514,12,MUTED,anchor="topright")
    def start_selection(self,mode):
        self.mode=mode;self.state="select";self.select_player=0;self.cursor=self.choices[0];self.sound.play("select")
    def confirm(self):
        self.sound.play("select")
        if self.state=="fight" and self.dialogue:
            self.next_dialogue();return
        if self.state=="menu":
            if self.cursor==0:self.start_selection("cpu")
            elif self.cursor==1:self.start_selection("local")
            elif self.cursor==2:self.difficulty=(self.difficulty+1)%3
            else:self.state="controls";self.cursor=0
        elif self.state=="select":
            self.choices[self.select_player]=self.cursor
            if self.select_player==0:
                self.select_player=1;self.cursor=self.choices[1]
            else:self.state="stage";self.cursor=self.stage
        elif self.state=="stage":
            self.stage=self.cursor;self.new_match()
        elif self.state=="controls":self.state="menu";self.cursor=0
        elif self.state=="fight" and self.match.phase=="match_over":
            if self.cursor==0:self.new_match()
            else:self.state="menu";self.cursor=0
        elif self.state=="fight" and self.paused:
            if self.cursor==0:self.paused=False
            else:self.state="menu";self.paused=False;self.cursor=0
    def back(self):
        if self.state=="menu":self.alive=False
        elif self.state=="select":
            if self.select_player==1:self.select_player=0;self.cursor=self.choices[0]
            else:self.state="menu";self.cursor=0
        elif self.state=="stage":self.state="select";self.select_player=1;self.cursor=self.choices[1]
        elif self.state=="controls":self.state="menu";self.cursor=0
        elif self.state=="fight":
            if self.dialogue:self.skip_dialogue()
            elif self.match.phase=="match_over":self.state="menu";self.cursor=0
            else:self.paused=not self.paused;self.cursor=0
    def change_cursor(self,direction):
        if self.state=="fight" and self.dialogue:return
        count={"menu":4,"select":len(FIGHTERS),"stage":len(STAGES),"controls":1,"fight":2}[self.state]
        if self.state=="fight" and not self.paused and self.match.phase!="match_over":return
        self.cursor=(self.cursor+direction)%count;self.sound.play("select")
    def new_match(self):
        self.match=Match(*self.choices);self.ai=CPU(self.difficulty)
        self.particles=[];self.controls.previous=[{},{}];self.paused=False;self.cursor=0;self.state="fight"
        self.outro_started=False
        a,b=(f.spec.key for f in self.match.fighters)
        self.set_dialogue("intro",opening(a,b))
        self.sound.music(("nebula","ash","boreal")[self.stage])
    def set_dialogue(self,kind,lines):
        self.dialogue_kind=kind
        self.dialogue=list(lines)
        self.dialogue_index=0
        self.dialogue_reveal=0
        self.buttons=[]
    def next_dialogue(self):
        if not self.dialogue:return
        line=self.dialogue[self.dialogue_index]
        if self.dialogue_reveal<len(line.text):
            self.dialogue_reveal=len(line.text)
            return
        self.dialogue_index+=1
        self.dialogue_reveal=0
        if self.dialogue_index>=len(self.dialogue):self.skip_dialogue()
    def skip_dialogue(self):
        self.dialogue=[]
        self.dialogue_index=0
        self.dialogue_reveal=0
        self.cursor=0
        self.buttons=[]
    def logical_pos(self,pos):
        w,h=self.window.get_size();factor=min(w/WIDTH,h/HEIGHT)
        return ((pos[0]-(w-WIDTH*factor)/2)/factor,(pos[1]-(h-HEIGHT*factor)/2)/factor)
    def process(self,ev):
        if ev.type==pygame.QUIT:self.alive=False;return
        if ev.type in (pygame.JOYDEVICEADDED,pygame.JOYDEVICEREMOVED):self.controls.refresh()
        if ev.type==pygame.KEYDOWN:
            if ev.key==pygame.K_m:self.sound.toggle();return
            if ev.key==pygame.K_F11:
                self.fullscreen=not self.fullscreen
                self.window=pygame.display.set_mode((0,0),pygame.FULLSCREEN) if self.fullscreen else pygame.display.set_mode((1200,675),pygame.RESIZABLE)
                return
            if ev.key==pygame.K_ESCAPE:self.back();return
            if self.state=="fight" and self.dialogue:
                if ev.key in (pygame.K_RETURN,pygame.K_SPACE):self.confirm()
                return
            if self.state=="fight" and not self.paused and self.match.phase!="match_over":
                if ev.key==pygame.K_p:self.back()
                return
            if ev.key in (pygame.K_LEFT,pygame.K_UP,pygame.K_a,pygame.K_w):self.change_cursor(-1)
            elif ev.key in (pygame.K_RIGHT,pygame.K_DOWN,pygame.K_d,pygame.K_s):self.change_cursor(1)
            elif ev.key in (pygame.K_RETURN,pygame.K_SPACE):self.confirm()
        elif ev.type==pygame.JOYBUTTONDOWN:
            if self.state=="fight" and self.dialogue:
                if ev.button==0:self.confirm()
                elif ev.button==1:self.back()
                return
            if self.state=="fight" and not self.paused and self.match.phase!="match_over":
                if ev.button in (7,9):self.back()
            elif ev.button==0:self.confirm()
            elif ev.button==1:self.back()
        elif ev.type==pygame.JOYHATMOTION and (self.state!="fight" or self.paused or self.match.phase=="match_over"):
            if ev.value[0]:self.change_cursor(ev.value[0])
            elif ev.value[1]:self.change_cursor(-ev.value[1])
        elif ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
            x,y=self.logical_pos(ev.pos)
            for rect,idx,action in self.buttons:
                if rect.collidepoint(x,y):
                    self.cursor=idx
                    if action:action()
                    else:self.confirm()
                    break
    def spawn(self,ev):
        rng=random.Random(self.ticks+int(ev.x)*13+ev.owner)
        count=18 if ev.kind=="hit" else 9 if ev.kind=="block" else 12
        for i in range(count):
            angle=rng.uniform(0,math.tau);speed=rng.uniform(1.7,6.5)
            self.particles.append([ev.x,ev.y,math.cos(angle)*speed,math.sin(angle)*speed,rng.randint(9,27),ev.color])
        self.particles=self.particles[-240:]
        self.shake=5 if ev.kind=="hit" else 2
        self.sound.play(ev.kind)
    def update(self):
        self.ticks+=1
        self.sound.music(("nebula","ash","boreal")[self.stage] if self.state=="fight" else "menu")
        if self.state=="fight" and self.dialogue:
            self.dialogue_reveal=min(len(self.dialogue[self.dialogue_index].text),self.dialogue_reveal+2)
            return
        if self.state=="fight" and not self.paused:
            if self.match.phase!="match_over":
                a=self.controls.get(0)
                b=self.controls.get(1) if self.mode=="local" else self.ai.play(self.match)
                for ev in self.match.step(a,b):
                    if ev.kind in {"hit","block","pulse","dash"}:self.spawn(ev)
                    elif ev.kind=="round":self.sound.play("round")
            if self.match.phase=="match_over" and not self.outro_started:
                self.outro_started=True
                a,b=(f.spec.key for f in self.match.fighters)
                self.set_dialogue("outro",closing(a,b,self.match.winner,self.match.round_number))
            self.shake=max(0,self.shake-1)
            for p in self.particles:
                p[0]+=p[2];p[1]+=p[3];p[3]+=.12;p[4]-=1
            self.particles=[p for p in self.particles if p[4]>0]
    def render_menu(self):
        self.backdrop(0,105)
        # Oversized original fighter silhouettes beside the title.
        for i,idx,x in [(0,0,760),(1,2,887)]:
            preview=Fighter(FIGHTERS[idx],x,-1)
            spr=fighter_surface(preview,self.ticks,2.35-i*.3)
            self.s.blit(spr,(int(x-spr.get_width()/2),int(465-spr.get_height()*.9)))
        self.text("ARCADIA / CIRCUITO 01",35,33,14,ACCENT,True)
        self.text("LPG",32,43,97,WHITE,True)
        self.text("LIGA DEL PULSO",40,146,26,GOLD,True)
        self.text("Domina el ritmo. Rompe la guardia.",42,180,15,MUTED)
        labels=[("DESAFÍO VS CPU","Combate contra un rival automático"),("VERSUS LOCAL","Dos jugadores en el mismo equipo"),
                ("CPU · "+("FÁCIL","NORMAL","DIFÍCIL")[self.difficulty],"Cambiar dificultad del rival"),("CONTROLES","Teclado y mandos")]
        for i,(a,b) in enumerate(labels):self.button(a,b,40,220+67*i,367,59,i,i==self.cursor)
        self.text("4 LUCHADORES · 3 ARENAS",928,484,12,GOLD,True,anchor="topright")
        self.footer("↑ ↓ Seleccionar · Enter confirmar · F11 pantalla completa")
    def render_select(self):
        self.backdrop((self.select_player+1)%3,178)
        player="JUGADOR 1" if self.select_player==0 else ("RIVAL CPU" if self.mode=="cpu" else "JUGADOR 2")
        self.topbar(f"Elige tu luchador · {player}","Cada combatiente posee alcance, velocidad, resistencia y técnicas de Pulso propias.")
        for i,spec in enumerate(FIGHTERS):
            x=32+i*227;y=140;w=212;h=331
            rect=pygame.Rect(x,y,w,h)
            pygame.draw.rect(self.s,(30,40,62) if self.cursor==i else PANEL,rect,border_radius=9)
            pygame.draw.rect(self.s,spec.light_color if self.cursor==i else LINE,rect,3 if self.cursor==i else 1,border_radius=9)
            pygame.draw.rect(self.s,shade(spec.color,.7),(x+7,y+7,w-14,175),border_radius=6)
            for n in range(7):
                pygame.draw.line(self.s,shade(spec.color,.9),(x+9+n*31,y+9),(x+9+n*25,y+181),1)
            preview=Fighter(spec,0,1);spr=fighter_surface(preview,self.ticks,.96)
            clip=self.s.get_clip();self.s.set_clip(pygame.Rect(x+7,y+7,w-14,175))
            self.s.blit(spr,(x+w//2-spr.get_width()//2,y+6));self.s.set_clip(clip)
            self.text(f"0{i+1}",x+16,y+15,12,WHITE,True)
            self.text(spec.name,x+11,y+191,19,WHITE,True)
            self.text(spec.title,x+11,y+217,13,spec.light_color)
            self.text("VITALIDAD",x+11,y+243,10,MUTED,True)
            pygame.draw.rect(self.s,LINE,(x+11,y+258,w-22,6),border_radius=3)
            pygame.draw.rect(self.s,spec.color,(x+11,y+258,int((w-22)*spec.health/1160),6),border_radius=3)
            self.text("VELOCIDAD",x+11,y+273,10,MUTED,True)
            pygame.draw.rect(self.s,LINE,(x+11,y+288,w-22,6),border_radius=3)
            pygame.draw.rect(self.s,spec.color,(x+11,y+288,int((w-22)*spec.speed/5.7),6),border_radius=3)
            self.text("PULSO · "+spec.moves["special"].name,x+11,y+305,10,WHITE)
            if self.select_player==1 and i==self.choices[0]:self.text("P1",x+w-17,y+15,13,GOLD,True,anchor="topright")
            self.buttons.append((rect,i,None))
        self.footer()
    def render_stage(self):
        self.backdrop(self.cursor,176)
        self.topbar("Elige la arena","Tres lugares originales para disputar la Liga del Pulso.")
        for i,(name,desc,*_) in enumerate(STAGES):
            x=32+i*302;y=156;w=286;h=278
            rect=pygame.Rect(x,y,w,h);pygame.draw.rect(self.s,PANEL,rect,border_radius=9)
            pygame.draw.rect(self.s,ACCENT if self.cursor==i else LINE,rect,3 if self.cursor==i else 1,border_radius=9)
            preview=pygame.transform.smoothscale(self.backgrounds[i],(w-14,160))
            self.s.blit(preview,(x+7,y+7))
            self.text(f"ARENA 0{i+1}",x+13,y+177,11,ACCENT,True)
            self.text(name,x+13,y+198,17,WHITE,True)
            # short stage description fits the card width
            self.text(desc,x+13,y+226,11,MUTED)
            self.buttons.append((rect,i,None))
        self.footer()
    def hud(self):
        for i,f in enumerate(self.match.fighters):
            left=22 if i==0 else 550;w=388;y=42;h=22
            pygame.draw.rect(self.s,(10,17,32),(left-3,y-3,w+6,h+6),border_radius=5)
            pygame.draw.rect(self.s,(77,38,54),(left,y,w,h),border_radius=3)
            ratio=max(0,f.hp/f.spec.health);fill=int(w*ratio)
            if fill:
                bar=pygame.Rect(left if i==0 else left+w-fill,y,fill,h)
                pygame.draw.rect(self.s,f.spec.color,bar,border_radius=3)
                pygame.draw.line(self.s,f.spec.light_color,(bar.x+2,y+2),(bar.right-2,y+2),3) if fill>5 else None
            avatar_x=left if i==0 else left+w
            anchor="topleft" if i==0 else "topright"
            self.text(("P1  " if i==0 else ("CPU  " if self.mode=="cpu" else "P2  "))+f.spec.name,avatar_x,18,18,WHITE,True,anchor)
            self.text(f"{f.hp} / {f.spec.health}",avatar_x,y+26,11,MUTED,anchor=anchor)
            meter_y=502;meterw=245;meter_x=22 if i==0 else WIDTH-22-meterw
            pygame.draw.rect(self.s,(13,20,36),(meter_x-2,meter_y-2,meterw+4,16),border_radius=4)
            pygame.draw.rect(self.s,LINE,(meter_x,meter_y,meterw,12),border_radius=3)
            amount=int(meterw*f.pulse/100)
            if amount:pygame.draw.rect(self.s,GOLD if f.pulse>=f.spec.moves["special"].cost else f.spec.color,(meter_x if i==0 else meter_x+meterw-amount,meter_y,amount,12),border_radius=3)
            for cut in range(1,4):pygame.draw.line(self.s,DARK,(meter_x+cut*meterw/4,meter_y),(meter_x+cut*meterw/4,meter_y+12),2)
            self.text("PULSO  "+str(int(f.pulse))+"%",meter_x if i==0 else meter_x+meterw,478,12,GOLD if f.pulse>=f.spec.moves["special"].cost else MUTED,True,"topleft" if i==0 else "topright")
            for j in range(self.match.rounds_to_win):
                xx=(left+9+j*17) if i==0 else (left+w-9-j*17)
                pygame.draw.circle(self.s,GOLD if j<f.wins else LINE,(xx,93),6)
            if f.combo>=2 and f.combo_timer:
                self.text(f"{f.combo} IMPACTOS",30 if i==0 else 930,130,24,f.spec.light_color,True,"topleft" if i==0 else "topright")
        pygame.draw.rect(self.s,DARK,(424,19,112,76),border_radius=8)
        pygame.draw.rect(self.s,LINE,(424,19,112,76),1,border_radius=8)
        self.text(str(self.match.seconds).zfill(2),480,20,45,WHITE,True,"midtop")
        self.text(f"RONDA {self.match.round_number}",480,72,11,GOLD,True,"midtop")
        self.text(STAGES[self.stage][0],480,500,11,MUTED,True,"midtop")
    def render_fight(self):
        self.s.blit(self.backgrounds[self.stage],(0,0));stage_ambient(self.s,self.stage,self.ticks)
        for f in self.match.fighters:draw_fighter(self.s,f,self.ticks)
        for p in self.match.projectiles:
            radius=13+int(math.sin(self.ticks*.3)*3)
            pygame.draw.circle(self.s,shade(p.color,.4),(int(p.x),int(p.y)),radius+7)
            pygame.draw.circle(self.s,p.color,(int(p.x),int(p.y)),radius)
            pygame.draw.circle(self.s,WHITE,(int(p.x),int(p.y)),5)
            pygame.draw.line(self.s,shade(p.color,.6),(p.x-p.vx*4,p.y),(p.x,p.y),5)
        for x,y,vx,vy,life,color in self.particles:
            pygame.draw.line(self.s,color,(int(x),int(y)),(int(x-vx*2),int(y-vy*2)),2)
        self.hud()
        m=self.match
        if self.dialogue:
            self.draw_dialogue()
            return
        if m.phase=="intro":
            message=f"RONDA {m.round_number}" if m.phase_ticks>40 else "¡DUELO!"
            self.draw_banner(message,GOLD if m.phase_ticks>40 else ACCENT)
        elif m.phase=="round_over":
            self.draw_banner("EMPATE" if m.round_winner is None else "¡PULSO DECISIVO!" if min(f.hp for f in m.fighters)==0 else "TIEMPO",GOLD)
            if m.round_winner is not None:self.text(m.fighters[m.round_winner].spec.name+" GANA LA RONDA",480,278,20,WHITE,True,"midtop")
        elif m.phase=="match_over":
            self.overlay(DARK,205)
            winner=m.fighters[m.winner];self.text("CAMPEÓN DE LA ARENA",480,72,17,ACCENT,True,"midtop")
            self.text(winner.spec.name,480,119,48,WHITE,True,"midtop")
            self.text(f"{m.fighters[0].wins}  —  {m.fighters[1].wins}",480,190,35,GOLD,True,"midtop")
            self.button("REVANCHA","Jugar otra pelea",320,280,320,65,0,self.cursor==0)
            self.button("MENÚ PRINCIPAL","Volver a la selección",320,358,320,65,1,self.cursor==1)
        if self.paused:
            self.overlay(DARK,207);self.text("DUELO EN PAUSA",480,130,44,WHITE,True,"midtop")
            self.button("CONTINUAR","Volver al combate",320,230,320,67,0,self.cursor==0)
            self.button("MENÚ PRINCIPAL","Salir de esta partida",320,308,320,67,1,self.cursor==1)
    def wrap_dialogue(self,text,max_width,font_size=19):
        lines=[];current=""
        for word in text.split():
            candidate=word if not current else current+" "+word
            if self.font(font_size).size(candidate)[0]>max_width and current:
                lines.append(current);current=word
            else:current=candidate
        if current:lines.append(current)
        return lines
    def draw_dialogue(self):
        self.overlay(DARK,126)
        line=self.dialogue[self.dialogue_index]
        speaker=self.match.fighters[line.speaker].spec
        phase="ANTES DEL DUELO" if self.dialogue_kind=="intro" else "VEREDICTO FINAL"
        box=pygame.Rect(24,316,912,207)
        pygame.draw.rect(self.s,(9,14,28),box,border_radius=10)
        pygame.draw.rect(self.s,speaker.light_color,box,2,border_radius=10)
        pygame.draw.rect(self.s,speaker.color,(27,319,906,4),border_radius=3)
        # Both original portrait windows; inactive portrait is visibly muted.
        for index,x in enumerate((36,782)):
            fighter=self.match.fighters[index]
            active=index==line.speaker
            pic=self.portraits[(fighter.spec.key,1 if index==0 else -1)].copy()
            if not active:
                dim=pygame.Surface(pic.get_size(),pygame.SRCALPHA);dim.fill((10,15,27,129));pic.blit(dim,(0,0))
            self.s.blit(pic,(x,334))
            pygame.draw.rect(self.s,fighter.spec.light_color if active else LINE,(x,334,142,160),3 if active else 1)
            self.text("P1" if index==0 else ("CPU" if self.mode=="cpu" else "P2"),x+71,497,11,WHITE if active else MUTED,True,"midtop")
        self.text(phase+"   /   "+f"{self.dialogue_index+1:02d}/{len(self.dialogue):02d}",194,334,11,MUTED,True)
        self.text(speaker.name,193,355,26,speaker.light_color,True)
        pygame.draw.line(self.s,LINE,(194,392),(766,392),1)
        count=self.dialogue_reveal
        for i,part in enumerate(self.wrap_dialogue(line.text,554,19)):
            if count<=0:break
            self.text(part[:count],195,406+i*23,19,WHITE)
            count-=len(part)+1
        hint="Enter / A  ·  "+("Siguiente" if self.dialogue_reveal>=len(line.text) else "Completar texto")
        self.text(hint,195,497,12,GOLD,True)
        self.text("Esc / B  ·  Omitir",766,497,12,MUTED,anchor="topright")
        # Clicking the dialogue panel is the accessible mouse equivalent of Enter.
        self.buttons=[(box,0,self.next_dialogue)]
    def draw_banner(self,label,color):
        strip=pygame.Surface((WIDTH,92),pygame.SRCALPHA);strip.fill((12,19,33,186));self.s.blit(strip,(0,185))
        self.text(label,480,196,51,color,True,"midtop")
    def render_controls(self):
        self.backdrop(1,185);self.topbar("Controles","Mantén la guardia; alterna ataques, conserva el Pulso y anticipa al rival.")
        entries=[("Moverse","A / D","← / →","Stick o cruceta"),
                 ("Saltar","W","↑","A / cruz"),
                 ("Guardia","S","↓","LB / L1"),
                 ("Ataque rápido","F","J","X / cuadrado"),
                 ("Ataque fuerte","G","K","Y / triángulo"),
                 ("Técnica de Pulso","H","L","B / círculo"),
                 ("Desplazamiento rápido","R","U","RB / R1")]
        self.text("ACCIÓN",40,139,12,ACCENT,True);self.text("JUGADOR 1",339,139,12,ACCENT,True);self.text("JUGADOR 2",504,139,12,ACCENT,True);self.text("MANDO TIPO XBOX / PS",675,139,12,ACCENT,True)
        for i,(a,b,c,d) in enumerate(entries):
            y=165+i*41;pygame.draw.rect(self.s,PANEL if i%2==0 else (30,39,61),(32,y,896,35),border_radius=4)
            self.text(a,41,y+7,15,WHITE,True);self.text(b,340,y+7,15,WHITE);self.text(c,506,y+7,15,WHITE);self.text(d,676,y+7,15,WHITE)
        self.text("Esc / P pausa  ·  F11 pantalla completa  ·  M silenciar audio",33,468,14,GOLD)
        self.footer("Enter / Esc volver")
    def render(self):
        self.buttons=[]
        if self.state=="menu":self.render_menu()
        elif self.state=="select":self.render_select()
        elif self.state=="stage":self.render_stage()
        elif self.state=="fight":self.render_fight()
        else:self.render_controls()
        w,h=self.window.get_size();factor=min(w/WIDTH,h/HEIGHT);dest=(max(1,int(WIDTH*factor)),max(1,int(HEIGHT*factor)))
        scaled=pygame.transform.smoothscale(self.s,dest)
        self.window.fill((5,7,14))
        self.window.blit(scaled,((w-dest[0])//2,(h-dest[1])//2))
        pygame.display.flip()
    def run(self):
        accumulator=0.0
        while self.alive:
            elapsed=min(.10,self.clock.tick(120)/1000)
            for ev in pygame.event.get():self.process(ev)
            accumulator+=elapsed
            while accumulator>=1/60:
                self.update();accumulator-=1/60
            self.render()
        pygame.quit()

def launch():
    Game().run()
