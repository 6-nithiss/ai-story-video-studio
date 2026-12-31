"""Fast offline safeguards for the What If shot planner."""
import importlib.util
import unittest
from pathlib import Path

spec=importlib.util.spec_from_file_location("what_if_prepare",Path(__file__).with_name("prepare.py"))
prepare=importlib.util.module_from_spec(spec)
spec.loader.exec_module(prepare)

def words(sentence):
    return [{"text":v,"start":i*12,"end":i*12+11}
            for i,v in enumerate(sentence.split())]

class SceneMotionTests(unittest.TestCase):
    def test_action_verbs_drive_distinct_motions(self):
        cases={
            "You jump high into the cold river right now.":"jumping",
            "You dodge the incoming object without warning.":"dodging",
            "The clock stops and everything freezes around you.":"time",
            "You run across the city as fast as possible.":"running",
            "You look through the window into the street.":"window",
            "You think about how to solve the puzzle.":"thinking",
            "You suddenly fall from a high platform.":"falling",
        }
        for sentence,expected in cases.items():
            with self.subTest(sentence=sentence):
                w=words(sentence)
                shots=prepare.shots_from_words(w,120)
                self.assertEqual(shots[0]["action"],expected)

    def test_no_timeline_gaps_or_zero_duration_shots(self):
        sentence=("You wake up. A clock stops. You run outside. "
                  "Your friend jumps in surprise. An entire city goes silent. "
                  "You point at the dark sky and think about tomorrow.")
        w=words(sentence)
        shots=prepare.shots_from_words(w,max(1,w[-1]["end"]+16))
        self.assertGreater(len(shots),2)
        self.assertEqual(shots[0]["start"],0)
        self.assertEqual(shots[-1]["end"],w[-1]["end"]+16)
        for a,b in zip(shots,shots[1:]):
            self.assertGreater(a["end"],a["start"])
            self.assertEqual(a["end"],b["start"])

    def test_caption_fallback_never_drops_words(self):
        sentence="A surprising result follows from this unusual experiment."
        result,is_native=prepare.timed_words(sentence,[],3.5)
        self.assertFalse(is_native)
        self.assertEqual(len(result),len(sentence.split()))
        self.assertAlmostEqual(result[-1]["end"],3.5)

if __name__=="__main__":
    unittest.main()
