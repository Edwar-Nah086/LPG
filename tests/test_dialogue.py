from pathlib import Path
import tempfile
import unittest
import wave
from array import array
from lpg.combat import FIGHTERS
from lpg.dialogue import opening, closing
from lpg.metal import render, RATE, TRACKS

class NarrativeTests(unittest.TestCase):
    def test_opening_all_matchups(self):
        for first in FIGHTERS:
            for second in FIGHTERS:
                lines=opening(first.key,second.key)
                self.assertEqual([x.speaker for x in lines],[0,1])
                self.assertTrue(all(x.text.strip() and len(x.text)<170 for x in lines))

    def test_final_dialogues_winner_first(self):
        for first in FIGHTERS:
            for second in FIGHTERS:
                for winner in (0,1):
                    lines=closing(first.key,second.key,winner,3)
                    self.assertEqual([x.speaker for x in lines],[winner,1-winner])
                    self.assertTrue(all(x.text.strip() and len(x.text)<170 for x in lines))

    def test_original_soundtrack_format(self):
        self.assertEqual(len(TRACKS),4)
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"test.wav"
            duration=render("menu",p,bars=1)
            with wave.open(str(p),"rb") as w:
                self.assertEqual(w.getnchannels(),2)
                self.assertEqual(w.getsampwidth(),2)
                self.assertEqual(w.getframerate(),RATE)
                self.assertAlmostEqual(w.getnframes()/RATE,duration,places=4)
                samples=array("h");samples.frombytes(w.readframes(w.getnframes()))
                self.assertGreater(max(abs(x) for x in samples),5000)
                self.assertLessEqual(max(abs(x) for x in samples),30000)

if __name__=="__main__":unittest.main()
