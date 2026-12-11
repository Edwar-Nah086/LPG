"""Run the actual game renderer in a virtual SDL window."""
import os
from pathlib import Path
from .combat import Match, CPU, Input, FIGHTERS
from .art import STAGES
import pygame

def run(preview_dir=None):
    from .game import Game
    g=Game(test=True)
    try:
        g.render()
        if not g.buttons:raise RuntimeError("Menu has no buttons")
        if preview_dir:
            preview_dir=Path(preview_dir);preview_dir.mkdir(parents=True,exist_ok=True)
            pygame.image.save(g.s,str(preview_dir/"LPG-Menu.png"))
        g.cursor=0;g.confirm();g.render()
        if g.state!="select" or len(g.buttons)!=4:raise RuntimeError("Character selection failed")
        g.cursor=0;g.confirm();g.cursor=2;g.confirm();g.render()
        if g.state!="stage" or len(g.buttons)!=3:raise RuntimeError("Stage selection failed")
        g.cursor=0;g.confirm()
        if g.state!="fight":raise RuntimeError("Fight not started")
        g.match.phase="fight"
        g.match.fighters[0].x=415;g.match.fighters[1].x=485
        g.match.fighters[0].pulse=85
        for i in range(10):g.match.step(Input(special=i==0),Input())
        g.render()
        if preview_dir:pygame.image.save(g.s,str(preview_dir/"LPG-Combate.png"))
        # Every fighter, animation and arena must render successfully.
        for i in range(4):
            g.choices=[i,(i+1)%4]
            for arena in range(3):
                g.stage=arena;g.new_match();g.match.phase="fight"
                g.match.fighters[0].x=420;g.match.fighters[1].x=490
                g.match.fighters[0].pulse=100;g.match.fighters[1].pulse=100
                for i2 in range(40):
                    g.match.step(Input(special=i2==0),Input(guard=i2<9,heavy=i2==14))
                    if i2%5==0:g.render()
        g.paused=True;g.render();g.paused=False
        g.state="controls";g.render()
        m=Match(0,1);a=CPU(1,1);b=CPU(1,2)
        for i in range(20000):
            m.step(a.play(m,0),b.play(m,1))
            if m.phase=="match_over":break
        if m.phase!="match_over":raise RuntimeError("CPU did not finish match")
        g.match=m;g.state="fight";g.render()
        return "PASS: original fighters, 3 arenas, menu/selection, combat, pause, results, CPU and SDL rendering."
    finally:pygame.quit()
