"""Check channel help without importing Home Assistant."""
import ast
import json
from pathlib import Path
import unittest
from xml.etree import ElementTree

COMPONENT = Path(__file__).resolve().parents[1] / "custom_components/svitlobot_reporter"


class KeyHelpTests(unittest.TestCase):
    def test_localized_disclosure(self):
        flow = ast.parse((COMPONENT / "config_flow.py").read_text())
        markup = next(
            ast.literal_eval(node.value)
            for node in flow.body
            if isinstance(node, ast.Assign)
            and getattr(node.targets[0], "id", None) == "KEY_HELP_MARKUP"
        )
        for lang in ("en", "uk"):
            strings = json.loads((COMPONENT / "translations" / f"{lang}.json").read_text())
            for step in ("user", "reconfigure"):
                with self.subTest(lang=lang, step=step):
                    helper = strings["config"]["step"][step]["data_description"]["channel_key"]
                    self.assertNotIn("<", helper)
                    rendered = helper.format_map(markup)
                    self.assertNotRegex(rendered, r"[{}]")
                    root = ElementTree.fromstring(rendered)
                    self.assertEqual(root.tag, "details")
                    self.assertEqual(root[0].tag, "summary")
                    self.assertTrue(root[0].text.strip())
                    self.assertEqual(len(root.findall("ol/li")), 2)
                    self.assertEqual(root.find("ol/li/a").get("href"), "https://telegram.me/SvitloUkraineBot")
