import unittest
from unittest.mock import patch
import pocket as p

PKG = "com.tungsten.fcl"
NODE = '<node package="com.tungsten.fcl" text="Play" bounds="[10,20][50,60]" enabled="true" clickable="true"/>'

class TestPocket(unittest.TestCase):
    def setUp(self):
        self.nodes = NODE
        self.sent = []

    def run_device(self, *args):
        if "uiautomator" in args:
            return "<hierarchy>" + self.nodes + "</hierarchy>UI dumped"
        if args[-1].startswith("input"):
            self.sent.append(args[-1])
        return "mCurrentFocus=Window{a u0 com.tungsten.fcl/.Main}"

    def test_tap(self):
        p.tap(self.run_device, PKG, "Play")
        self.assertEqual(self.sent, ["input tap 30 40"])

    def test_ambiguous(self):
        self.nodes += NODE
        self.assertRaises(ValueError, p.tap, self.run_device, PKG, "Play")
        self.assertFalse(self.sent)

    def test_wrong_focus(self):
        self.assertRaises(ValueError, p.tap, self.run_device, "com.retroarch", "Play")
        self.assertFalse(self.sent)

    def test_disabled(self):
        self.nodes = NODE.replace('enabled="true"', 'enabled="false"')
        self.assertRaises(ValueError, p.tap, self.run_device, PKG, "Play")
        self.assertFalse(self.sent)

    def test_settings(self):
        self.assertRaises(ValueError, p.tap, self.run_device, "com.android.settings", "OK")
        self.assertFalse(self.sent)

    def test_disconnected_or_wrong(self):
        for rows in ["", "a offline", "a device\nb device", "a unauthorized", "a device"]:
            with patch.object(p, "adb", side_effect=["devices\n" + rows, "other"]):
                self.assertRaises(ValueError, p.connect)

    def test_changed_activity(self):
        with patch.object(p, "focus", side_effect=[(PKG, "Main")]*5 + [(PKG, "Other")]):
            self.assertRaises(ValueError, p.tap, self.run_device, PKG, "Play")
        self.assertFalse(self.sent)

if __name__ == "__main__":
    unittest.main()
