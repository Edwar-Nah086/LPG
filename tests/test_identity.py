"""Visual identity, expressive faces and character-theme regression tests."""
from array import array
from pathlib import Path
import os
import tempfile
import unittest
import wave
import pygame

from lpg.art import fighter_surface, portrait
from lpg.character_art import PROFILES, expression_for, face_surface, PERSONAL_EXPRESSIONS
from lpg.combat import Fighter, FIGHTERS, Match
from lpg.metal import CHARACTER_THEMES, RATE, render
from lpg.game import Game


class IdentityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
        pygame.init()
        pygame.display.set_mode((32,32))

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_distinct_cosmetic_anatomy(self):
        keys={f.key for f in FIGHTERS}
        self.assertEqual(set(PROFILES),keys)
        self.assertEqual(len(set(PROFILES.values())),4)
        # Cosmetic hip/shoulder ratios convey the characters' different silhouettes.
        for key in ("volt","prism"):
            sw,chest,waist,hips,*_=PROFILES[key]
            self.assertGreater(hips,waist)
            self.assertGreaterEqual(hips,sw)
        for key in ("iron","shade"):
            sw,chest,waist,hips,*_=PROFILES[key]
            self.assertGreater(sw,hips)

    def test_faces_are_expressive_and_distinct(self):
        signatures=set()
        for spec in FIGHTERS:
            images=[]
            for emotion in ("focus","rage","smirk","pain","talk","defeat","victory"):
                image=face_surface(spec,emotion,False,2)
                self.assertEqual(image.get_size(),(160,160))
                self.assertGreater(image.get_bounding_rect().width,65)
                images.append(pygame.image.tobytes(image,"RGBA"))
            self.assertGreaterEqual(len(set(images)),5)
            signatures.add(images[0])
            self.assertNotEqual(
                pygame.image.tobytes(face_surface(spec,"focus",False,2),"RGBA"),
                pygame.image.tobytes(face_surface(spec,"focus",True,2),"RGBA"))
        self.assertEqual(len(signatures),4)

    def test_expression_follows_fight_state(self):
        for spec in FIGHTERS:
            f=Fighter(spec,200,1)
            for state,move,expected in (
                ("idle","",PERSONAL_EXPRESSIONS[spec.key]),("guard","","focus"),
                ("attack","light","focus"),("attack","ultimate","rage"),
                ("hit","","pain"),("ko","","defeat")):
                f.state=state;f.move_key=move
                self.assertEqual(expression_for(f),expected)
                self.assertGreater(fighter_surface(f,60).get_bounding_rect().width,20)

    def test_facing_and_portraits(self):
        for spec in FIGHTERS:
            a=fighter_surface(Fighter(spec,200,1),45)
            b=fighter_surface(Fighter(spec,200,-1),45)
            self.assertEqual(pygame.image.tobytes(pygame.transform.flip(a,True,False),"RGBA"),
                             pygame.image.tobytes(b,"RGBA"))
            for facing in (-1,1):
                taunt=portrait(spec,facing,(142,160),45,"smirk")
                hurt=portrait(spec,facing,(142,160),45,"pain")
                self.assertEqual(taunt.get_size(),(142,160))
                self.assertNotEqual(pygame.image.tobytes(taunt,"RGB"),pygame.image.tobytes(hurt,"RGB"))

    def test_each_fighter_has_a_distinct_song(self):
        self.assertEqual(set(CHARACTER_THEMES),{f.key for f in FIGHTERS})
        self.assertEqual(len({t[0] for t in CHARACTER_THEMES.values()}),4)
        self.assertEqual(len({t[4] for t in CHARACTER_THEMES.values()}),4)
        signatures=set()
        with tempfile.TemporaryDirectory() as d:
            for key in CHARACTER_THEMES:
                p=Path(d)/(key+".wav")
                seconds=render(key,p,bars=1)
                with wave.open(str(p),"rb") as w:
                    self.assertEqual((w.getnchannels(),w.getsampwidth(),w.getframerate()),(2,2,RATE))
                    self.assertAlmostEqual(w.getnframes()/RATE,seconds,places=4)
                    raw=w.readframes(w.getnframes())
                    samples=array("h");samples.frombytes(raw)
                    self.assertGreater(max(abs(x) for x in samples),5000)
                    self.assertLessEqual(max(abs(x) for x in samples),30000)
                    self.assertNotEqual(samples[0::2],samples[1::2])
                    signatures.add(raw[:4096])
        self.assertEqual(len(signatures),4)

    def test_music_routing(self):
        # Verify routing in isolation, without requiring the mixer or generated files.
        g=Game.__new__(Game)
        g.state="menu";self.assertEqual(g.music_key(),"menu")
        g.state="select"
        for i,f in enumerate(FIGHTERS):
            g.cursor=i;self.assertEqual(g.music_key(),f.key)
        g.state="stage";g.cursor=2;self.assertEqual(g.music_key(),"boreal")
        g.state="fight";g.match=Match(0,2)
        self.assertEqual(g.music_key(),"shade")
        g.match.round_number=2;self.assertEqual(g.music_key(),"volt")
        g.match.phase="match_over";g.match.winner=1
        self.assertEqual(g.music_key(),"shade")
        g.match.winner=0;self.assertEqual(g.music_key(),"volt")


if __name__=="__main__":unittest.main()
