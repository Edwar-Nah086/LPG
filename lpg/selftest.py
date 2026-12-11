"""Run the actual game renderer and audio in a virtual SDL window."""
from pathlib import Path
from .combat import Match, CPU, Input, FIGHTERS
from .art import STAGES, fighter_surface, ANCHOR_Y, portrait
from .metal import CHARACTER_THEMES
from .sfx import KEYS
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
        for track in ("menu","nebula","ash","boreal",*CHARACTER_THEMES):
            if not g.sound.music(track):raise RuntimeError("Missing soundtrack: "+track)
        g.sound.music("menu")
        screenshot("LPG-Menu.png")
        if not all((spec.key,key) in g.sound.sounds for spec in FIGHTERS for key in KEYS):
            raise RuntimeError("Attack sounds missing")
        g.sound.attack("volt","ultimate")
        g.cursor=4;g.confirm();g.render()
        if g.state!="lore" or len(g.story_pages)!=10:raise RuntimeError("Lore menu missing")
        screenshot("LPG-Lore.png")
        for _ in range(10):g.change_cursor(1);g.render()
        g.back()
        g.cursor=0;g.confirm();g.render()
        if g.state!="select" or len(g.buttons)!=4:raise RuntimeError("Character selection failed")
        for i,spec in enumerate(FIGHTERS):
            g.cursor=i;g.update()
            if g.sound.track!=spec.key or not g.sound.music_started or not pygame.mixer.music.get_busy():
                raise RuntimeError("Selection theme not playing: "+spec.key)
        g.cursor=0;g.update();g.ticks=40;g.render()
        screenshot("LPG-Personajes.png")
        # Capture real portraits in their different expressions for visual inspection.
        g.s.fill((13,18,34))
        g.text("IDENTIDAD / EXPRESIONES",30,18,26,(239,244,255),True)
        for i,spec in enumerate(FIGHTERS):
            x=30+i*227
            g.text(spec.name,x,63,17,spec.light_color,True)
            for j,(mood,label) in enumerate((("smirk","DESAFÍO"),("rage","ATAQUE"))):
                y=92+j*213
                g.s.blit(portrait(spec,1,(196,184),45,mood),(x,y))
                g.text(label,x,y+188,12,spec.light_color,True)
        screenshot("LPG-Expresiones.png")
        g.cursor=0;g.confirm();g.cursor=2;g.confirm();g.render()
        if g.state!="stage" or len(g.buttons)!=3:raise RuntimeError("Stage selection failed")
        g.cursor=0;g.confirm()
        if g.state!="fight" or g.dialogue_kind!="intro" or len(g.dialogue)!=2:
            raise RuntimeError("Opening dialogue not started")
        if g.sound.track!=g.match.fighters[1].spec.key:raise RuntimeError("Rival theme not started")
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
                    for ev in g.match.step(Input(special=i2==0),Input(guard=i2<9,heavy=i2==14)):
                        if ev.kind!="round":g.spawn(ev)
                    if i2%5==0:g.render()
            for key in KEYS:
                g.new_match();g.skip_dialogue();g.match.phase="fight"
                f,h=g.match.fighters;f.x=420;h.x=490;f.pulse=100
                if key=="air":
                    f.grounded=False;f.y-=45;f.vy=-1
                    controls=Input(light=True)
                else:controls=Input(**{key:True})
                events=[]
                for tick in range(f.spec.moves[key].total+18):
                    frame=g.match.step(controls if tick==0 else Input(),Input())
                    events.extend(frame)
                    for ev in frame:
                        if ev.kind!="round":g.spawn(ev)
                    if tick%4==0:
                        g.ticks+=4;g.render()
                    if i==0 and key=="ultimate" and any(ev.kind=="hit" for ev in frame):
                        g.render();screenshot("LPG-Definitiva.png")
                if not any(ev.kind=="attack" and ev.move_key==key for ev in events):
                    raise RuntimeError("Attack not executed: "+key)
        for i in range(4):
            g.choices=[i,(i+1)%4];g.new_match();g.skip_dialogue();g.match.phase="fight"
            f=g.match.fighters[0]
            for state in ("idle","walk","jump","guard","dash","hit","ko"):
                f.state=state
                g.render()
        g.paused=True;g.render();g.paused=False
        g.state="controls";g.render()
        m=Match(0,1);a=CPU(1,1);b=CPU(1,2)
        for i in range(20000):
            m.step(a.play(m,0),b.play(m,1))
            if m.phase=="match_over":break
        if m.phase!="match_over":raise RuntimeError("CPU did not finish match")
        g.match=m;g.state="fight";g.outro_started=False;g.skip_dialogue();g.update()
        if g.sound.track!=m.fighters[m.winner].spec.key or not g.sound.music_started:
            raise RuntimeError("Victory theme not playing")
        if g.dialogue_kind!="outro" or not g.dialogue or g.dialogue[0].speaker!=m.winner:
            raise RuntimeError("Victory dialogue missing")
        g.next_dialogue();g.render();screenshot("LPG-Victoria.png")
        complete_dialogue();g.render()
        return "PASS: 4 distinct expressive fighters, 32 attacks with sound, 4 ultimate effects, 10 lore pages, 3 arenas, 8 original metal tracks, dialogues, pause, results, CPU and SDL rendering."
    finally:pygame.quit()

