import unittest
from lpg.combat import Match, Input, CPU, FIGHTERS, FLOOR, LEFT, RIGHT

class FightTests(unittest.TestCase):
    def match(self,a=0,b=1):
        m=Match(a,b);m.phase="fight";m.fighters[0].x=430;m.fighters[1].x=485
        return m

    def frames(self,m,n,a=Input(),b=Input()):
        events=[]
        for i in range(n): events.extend(m.step(a if i==0 else Input(),b))
        return events

    def test_unique_original_fighters(self):
        self.assertEqual(len(FIGHTERS),4)
        self.assertEqual(len({s.name for s in FIGHTERS}),4)
        self.assertEqual(len({s.speed for s in FIGHTERS}),4)

    def test_light_single_hit(self):
        m=self.match();target=m.fighters[1]
        events=self.frames(m,40,Input(light=True))
        self.assertEqual(target.hp,target.spec.health-m.fighters[0].spec.moves["light"].damage)
        self.assertEqual(sum(e.kind=="hit" for e in events),1)

    def test_whiff_outside_range(self):
        m=self.match();m.fighters[0].x=180;m.fighters[1].x=730
        self.frames(m,40,Input(heavy=True))
        self.assertEqual(m.fighters[1].hp,m.fighters[1].spec.health)

    def test_guard_blocks_normal_move(self):
        m=self.match();events=self.frames(m,35,Input(light=True),Input(guard=True))
        self.assertTrue(any(e.kind=="block" for e in events))
        self.assertEqual(m.fighters[1].hp,m.fighters[1].spec.health)

    def test_pulse_cost_and_damage(self):
        m=self.match();f=m.fighters[0]
        f.pulse=80
        self.frames(m,65,Input(special=True))
        self.assertEqual(f.pulse,80-f.spec.moves["special"].cost)
        self.assertLess(m.fighters[1].hp,m.fighters[1].spec.health)

    def test_special_requires_meter(self):
        m=self.match();f=m.fighters[0];f.pulse=0
        self.frames(m,55,Input(special=True))
        self.assertEqual(m.fighters[1].hp,m.fighters[1].spec.health)
        self.assertEqual(f.pulse,0)

    def test_projectile_hits_from_range(self):
        m=self.match(2,3);f=m.fighters[0];f.pulse=90;f.x=260;m.fighters[1].x=650
        self.frames(m,85,Input(special=True))
        self.assertLess(m.fighters[1].hp,m.fighters[1].spec.health)
        self.assertFalse(m.projectiles)

    def test_jump_and_landing(self):
        m=self.match();f=m.fighters[0]
        m.step(Input(jump=True),Input())
        self.assertLess(f.y,FLOOR)
        self.frames(m,70)
        self.assertEqual(f.y,FLOOR)
        self.assertTrue(f.grounded)

    def test_no_move_before_fight(self):
        m=Match();x=m.fighters[0].x
        m.step(Input(move=1,light=True),Input())
        self.assertEqual(m.fighters[0].x,x)
        self.assertEqual(m.phase,"intro")

    def test_walls(self):
        m=self.match();m.fighters[0].x=LEFT+1
        for i in range(20):m.step(Input(move=-1),Input())
        self.assertGreaterEqual(m.fighters[0].x,LEFT)
        self.assertLessEqual(m.fighters[1].x,RIGHT)

    def test_ko_and_best_of_three(self):
        m=self.match()
        for turn in range(2):
            m.fighters[1].hp=1
            self.frames(m,40,Input(light=True))
            self.assertEqual(m.phase,"round_over")
            self.frames(m,125)
            if turn==0:
                self.assertEqual(m.phase,"intro")
                self.assertEqual(m.fighters[0].wins,1)
                self.frames(m,125)
                m.fighters[0].x=430;m.fighters[1].x=485
        self.assertEqual(m.phase,"match_over")
        self.assertEqual(m.winner,0)

    def test_timeout_uses_health_ratio(self):
        m=self.match();m.time_ticks=1;m.fighters[0].hp=900;m.fighters[1].hp=900
        m.step()
        self.assertEqual(m.round_winner,0)

    def test_ai_can_finish_match(self):
        m=Match();a=CPU(1,1);b=CPU(1,2)
        for i in range(20000):
            m.step(a.play(m,0),b.play(m,1))
            if m.phase=="match_over":break
        self.assertEqual(m.phase,"match_over")
        self.assertIn(m.winner,(0,1))

if __name__=="__main__":unittest.main()
