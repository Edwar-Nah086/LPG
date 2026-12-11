import unittest
from lpg.combat import Match, Input, FIGHTERS, FLOOR, MAX_PULSE
from lpg.lore import WORLD, BIOS, ARENAS
from lpg.sfx import synth, KEYS, DURATION

class ExpansionTests(unittest.TestCase):
    def match(self,i=0,j=1):
        m=Match(i,j);m.phase="fight";m.fighters[0].x=430;m.fighters[1].x=490
        return m

    def frames(self,m,n,a=Input(),b=Input()):
        events=[]
        for i in range(n):
            events.extend(m.step(a if i==0 else Input(),b))
        return events

    def test_all_moves_unique(self):
        self.assertTrue(all(set(f.moves)==set(KEYS) for f in FIGHTERS))
        names=[m.name for f in FIGHTERS for m in f.moves.values()]
        self.assertEqual(len(names),32)
        self.assertEqual(len(set(names)),32)

    def test_ground_attacks_all_fighters(self):
        for i,spec in enumerate(FIGHTERS):
            for key in ("kick","sweep","upper"):
                with self.subTest(fighter=spec.key,move=key):
                    m=self.match(i,(i+1)%4)
                    target=m.fighters[1]
                    events=self.frames(m,100,Input(**{key:True}))
                    self.assertEqual(target.hp,target.spec.health-spec.moves[key].damage)
                    self.assertEqual(sum(e.kind=="hit" for e in events),1)
                    self.assertTrue(any(e.kind=="attack" and e.move_key==key for e in events))
                    self.assertTrue(any(e.kind=="hit" and e.move_key==key for e in events))

    def test_upper_launch(self):
        m=self.match()
        m.step(Input(upper=True))
        for _ in range(30):
            events=m.step()
            if any(e.kind=="hit" for e in events):break
        self.assertFalse(m.fighters[1].grounded)
        self.assertLess(m.fighters[1].vy,0)

    def test_sweep_low_and_guard(self):
        m=self.match()
        events=self.frames(m,50,Input(sweep=True),Input(guard=True))
        self.assertTrue(any(e.kind=="block" for e in events))
        self.assertEqual(m.fighters[1].hp,m.fighters[1].spec.health)

    def test_air_attack(self):
        m=self.match();m.step(Input(jump=True));self.frames(m,6)
        events=self.frames(m,50,Input(light=True))
        self.assertTrue(any(e.kind=="attack" and e.move_key=="air" for e in events))
        self.assertTrue(any(e.kind=="hit" and e.move_key=="air" for e in events))

    def test_ultimate_full_pulse_only(self):
        for i in range(4):
            m=self.match(i,(i+1)%4);f,g=m.fighters
            f.pulse=99
            events=self.frames(m,120,Input(ultimate=True))
            self.assertEqual(g.hp,g.spec.health)
            self.assertEqual(f.pulse,99)
            self.assertFalse(any(e.kind=="attack" for e in events))
            f.pulse=100
            events=self.frames(m,130,Input(ultimate=True))
            self.assertEqual(f.pulse,0)
            self.assertEqual(g.hp,g.spec.health-f.spec.moves["ultimate"].damage)
            self.assertEqual(sum(e.kind=="hit" and e.move_key=="ultimate" for e in events),1)

    def test_ultimate_projectiles(self):
        for i in (2,3):
            m=self.match(i,0);m.fighters[0].x=200;m.fighters[1].x=650;m.fighters[0].pulse=100
            events=self.frames(m,130,Input(ultimate=True))
            self.assertTrue(any(e.kind=="hit" and e.move_key=="ultimate" for e in events))
            self.assertFalse(m.projectiles)

    def test_ultimate_can_ko_and_block(self):
        m=self.match();m.fighters[0].pulse=100;m.fighters[1].hp=250
        self.frames(m,100,Input(ultimate=True))
        self.assertEqual(m.round_winner,0)
        m=self.match();m.fighters[0].pulse=100
        events=self.frames(m,100,Input(ultimate=True),Input(guard=True))
        self.assertTrue(any(e.kind=="block" and e.move_key=="ultimate" for e in events))
        self.assertGreater(m.fighters[1].hp,m.fighters[1].spec.health-100)

    def test_dash_attack_chord(self):
        m=self.match();m.step(Input(dash=True));m.step(Input(kick=True))
        self.assertEqual(m.fighters[0].move_key,"kick")
        self.assertEqual(m.fighters[0].dash_ticks,0)

    def test_story_complete(self):
        self.assertEqual(set(BIOS),{f.key for f in FIGHTERS})
        self.assertEqual(len(WORLD),3)
        self.assertEqual(len(ARENAS),3)
        self.assertTrue(all(len(b)==3 and all(b) for b in BIOS.values()))

    def test_sound_buffers(self):
        for f in FIGHTERS:
            for key in KEYS:
                samples=synth(key,f.key,rate=8000,channels=2)
                self.assertEqual(len(samples),int(8000*DURATION[key])*2)
                self.assertLess(max(abs(x) for x in samples),32768)
                self.assertGreater(max(abs(x) for x in samples),1000)
        self.assertNotEqual(synth("ultimate","volt",8000),synth("ultimate","iron",8000))

if __name__=="__main__":unittest.main()
