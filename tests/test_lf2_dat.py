import tempfile
import unittest
from pathlib import Path

from tools import lf2_dat


ROOT = Path(__file__).resolve().parents[1]
ORIGIN = ROOT / "origin"


class Lf2DatTests(unittest.TestCase):
    def test_decrypt_known_fixtures(self):
        fixtures = {
            "data/woody.dat": ["<bmp_begin>", "name: Woody"],
            "data/weapon0.dat": ["<bmp_begin>", "weapon_hp:"],
            "data/woody_ball.dat": ["<bmp_begin>", "woody_ball.bmp"],
            "bg/sys/thv/bg.dat": ["name: Tai_Hom_Village", "width:"],
            "data/stage.dat": ["<stage> id: 50", "<phase>"],
        }

        for relative, expected_parts in fixtures.items():
            with self.subTest(relative=relative):
                encrypted = (ORIGIN / relative).read_bytes()
                plain = lf2_dat.decrypt_bytes(encrypted)
                offset, marker, suspicious = lf2_dat.find_marker(plain)
                text = plain[offset:].decode(lf2_dat.TEXT_ENCODING, errors="replace")
                self.assertEqual(offset, lf2_dat.STANDARD_PREFIX_LENGTH)
                self.assertIsNotNone(marker)
                self.assertFalse(suspicious)
                for expected in expected_parts:
                    self.assertIn(expected, text)

    def test_round_trip_fixture_matches_original(self):
        encrypted = (ORIGIN / "data" / "woody.dat").read_bytes()
        plain = lf2_dat.decrypt_bytes(encrypted)
        self.assertEqual(lf2_dat.encrypt_bytes(plain), encrypted)

    def test_bulk_decrypt_encrypt_verify(self):
        with tempfile.TemporaryDirectory(dir=Path("C:/tmp")) as tmp:
            tmp_path = Path(tmp)
            decrypted = tmp_path / "decrypted"
            build = tmp_path / "build"

            decrypt_result = lf2_dat.decrypt_all(ORIGIN, decrypted)
            self.assertEqual(decrypt_result["processed"], 79)
            self.assertEqual(decrypt_result["failures"], 0)
            self.assertTrue((decrypted / "data" / "woody.dat.txt").exists())
            self.assertTrue((decrypted / "bg" / "sys" / "thv" / "bg.dat.txt").exists())

            encrypt_result = lf2_dat.encrypt_all(decrypted, build)
            self.assertEqual(encrypt_result["processed"], 79)

            verify_result = lf2_dat.verify_round_trip(ORIGIN, build, decrypted)
            self.assertTrue(verify_result["success"])

    def test_manifest_validation(self):
        result = lf2_dat.validate_manifest(ORIGIN)
        self.assertEqual(result["references"], 77)
        self.assertEqual(result["missing"], [])


if __name__ == "__main__":
    unittest.main()
