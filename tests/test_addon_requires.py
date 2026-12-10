"""Every third-party module the add-on imports must be declared in addon.xml."""
import ast
import pathlib
import sys
import unittest
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent

# top-level module name -> Kodi add-on that provides it
KODI_MODULES = {
    "requests": "script.module.requests",
    "six": "script.module.six",
}


def imported_top_level_modules():
    names = set()
    for path in ROOT.rglob("*.py"):
        if "tests" in path.relative_to(ROOT).parts:
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                names.add(node.module.split(".")[0])
    return names


class AddonRequiresTest(unittest.TestCase):
    def test_imported_modules_are_declared(self):
        declared = {
            el.get("addon")
            for el in ET.parse(ROOT / "addon.xml").getroot().iter("import")
        }
        missing = sorted(
            addon
            for module, addon in KODI_MODULES.items()
            if module in imported_top_level_modules() and addon not in declared
        )
        self.assertEqual(missing, [], "addon.xml <requires> is missing these add-ons")


if __name__ == "__main__":
    unittest.main()
