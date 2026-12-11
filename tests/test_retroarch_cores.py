import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "retroarch-cores.json"


class RetroArchCoresTest(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads(CATALOG.read_text("utf-8"))
        self.packages = self.doc["packages"]
        self.prefix = "https://github.com/Droid-Deck/DroidDeck-Components/releases/download/%s/" % self.doc["release"]

    def test_every_core_is_a_zip_of_its_libretro_library_on_the_catalog_release(self):
        cores = [pkg for pkg in self.packages if pkg.get("kind") != "licenses"]
        self.assertTrue(cores)
        for pkg in cores:
            self.assertEqual(self.prefix + "%s_libretro.so.zip" % pkg["id"], pkg["url"])
            self.assertTrue(pkg["license"])
        ids = [pkg["id"] for pkg in self.packages]
        self.assertEqual(len(ids), len(set(ids)))

    def test_the_licence_texts_go_with_the_cores(self):
        licences = [pkg for pkg in self.packages if pkg.get("kind") == "licenses"]
        self.assertEqual(1, len(licences))
        self.assertTrue(licences[0]["url"].startswith(self.prefix))

    def test_every_file_has_a_sha256_and_size(self):
        for pkg in self.packages:
            self.assertRegex(pkg["sha256"], r"^[0-9a-f]{64}$")
            self.assertIsInstance(pkg["size"], int)
            self.assertGreater(pkg["size"], 0)

    def test_the_release_is_dated(self):
        self.assertRegex(self.doc["release"], r"^retroarch-cores-\d{4}-\d{2}-\d{2}$")

    def test_the_mirror_checks_every_file_against_its_sha256_and_size(self):
        out = subprocess.run([sys.executable, str(ROOT / "tools/mirror/expectations.py"), self.doc["release"], str(CATALOG)],
                             capture_output=True, text=True, check=True).stdout
        expected = {pkg["url"].rsplit("/", 1)[1]: [{"sha256": pkg["sha256"], "size": pkg["size"]}] for pkg in self.packages}
        self.assertEqual(expected, json.loads(out))


if __name__ == "__main__":
    unittest.main()
