import unittest
from prepare import parse_directed_script

class DirectedStoryboardTests(unittest.TestCase):
    def test_tagged_lines(self):
        x=parse_directed_script("[walking] You walk.\n[shocked] A door opens.")
        self.assertEqual(x,[("You walk.","walking"),("A door opens.","shocked")])
    def test_plain_script_unchanged(self):
        x=parse_directed_script("What if time stopped? You wake up.")
        self.assertTrue(x)
        self.assertTrue(all(action is None for _,action in x))
    def test_unknown_action_fails(self):
        with self.assertRaises(ValueError):
            parse_directed_script("[teleporting] Hello there.")
    def test_mixed_lines_fail(self):
        with self.assertRaises(ValueError):
            parse_directed_script("[walking] You walk.\nThen stop.")
    def test_directives_not_in_spoken_text(self):
        self.assertNotIn("[reaching]",parse_directed_script("[reaching] Touch the door.")[0][0])

if __name__=="__main__":
    unittest.main()
