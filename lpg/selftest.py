"""Run the actual game renderer and audio in a virtual SDL window."""
from pathlib import Path
from .combat import Match, CPU, Input, FIGHTERS
from .art import STAGES
import pygame

def run(preview_dir=None):
    from .game import Game
    g=Game(test=True)
    def screenshot(name):
        if preview_dir:
            directory=Path(preview_dir);directory.mkdir(parents=True,exist_ok=True)
            pygame.image.save(g.s,str(directory/name))
    def complete_dialogue():
        while g.dialogue:
            g.next_dialogue()
    try:
        g.render()
        if not g.buttons:raise RuntimeError("Menu has no buttons")
        if not g.sound.music_started or not pygame.mixer.music.get_busy():
            raise RuntimeError("Metal menu soundtrack did not start")
        for track in ("menu","nebula","ash","boreal"):
            if not g.sound.music(track):raise RuntimeError("Missing soundtrack: "+track)
        g.sound.music("menu")
        screenshot("LPG-Menu.png")
        g.cursor=0;g.confirm();g.render()
        if g.state!="select" or len(g.buttons)!=4:raise RuntimeError("Character selection failed")
        screenshot("LPG-Personajes.png")
        g.cursor=0;g.confirm();g.cursor=2;g.confirm();g.render()
        if g.state!="stage" or len(g.buttons)!=3:raise RuntimeError("Stage selection failed")
        g.cursor=0;g.confirm()
        if g.state!="fight" or g.dialogue_kind!="intro" or len(g.dialogue)!=2:
            raise RuntimeError("Opening dialogue not started")
        tick=g.match.phase_ticks
        for _ in range(10):g.update()
        if g.match.phase_ticks!=tick:raise RuntimeError("Fight timer advanced during dialogue")
        g.render();g.next_dialogue();g.render()
        screenshot("LPG-Dialogo.png")
        complete_dialogue()
        if g.dialogue:raise RuntimeError("Cannot advance complete dialogue")
        g.match.phase="fight"
        g.match.fighters[0].x=415;g.match.fighters[1].x=485
        g.match.fighters[0].pulse=85
        for i in range(10):g.match.step(Input(special=i==0),Input())
        g.render();screenshot("LPG-Combate.png")
        for i in range(4):
            g.choices=[i,(i+1)%4]
            for arena in range(3):
                g.stage=arena;g.new_match();g.skip_dialogue();g.match.phase="fight"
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
        g.match=m;g.state="fight";g.outro_started=False;g.skip_dialogue();g.update()
        if g.dialogue_kind!="outro" or not g.dialogue or g.dialogue[0].speaker!=m.winner:
            raise RuntimeError("Victory dialogue missing")
        g.next_dialogue();g.render();screenshot("LPG-Victoria.png")
        complete_dialogue();g.render()
        return "PASS: 4 original fighter redesigns, 3 arenas, looped soundtrack x4, opening and closing dialogue, pause, results, CPU and SDL rendering."
    finally:pygame.quit()
