"""Aufruf im Hauptordner: .venv/Scripts/python -m unittest discover -s tests"""
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "handy"))
import server  # noqa: E402


class PongTest(unittest.TestCase):
    def setUp(self):
        self.p = server.Pong()
        self.p.melde("a", 0.5, 0)
        self.p.melde("b", 0.5, 0)
        self.p.punkte = [6, 3]

    def b_ist_weg(self):
        self.p.melde("a", 0.5, 5)
        self.p.schritt(0, 5)
        self.assertIsNone(self.p.spieler[1])

    def test_kurz_weg_behaelt_punkte_und_ball(self):
        self.b_ist_weg()
        ball = (self.p.x, self.p.y, self.p.vx, self.p.vy)
        self.assertEqual(self.p.melde("b", 0.2, 30), 1)
        self.assertEqual(self.p.punkte, [6, 3])
        self.assertEqual((self.p.x, self.p.y, self.p.vx, self.p.vy), ball)
        self.assertEqual(self.p.pos(1), 0.2)

    def test_beide_kurz_weg(self):
        self.p.schritt(0, 5)
        self.assertEqual(self.p.spieler, [None, None])
        self.assertEqual((self.p.melde("b", 0.5, 20), self.p.melde("a", 0.5, 21)), (1, 0))
        self.assertEqual(self.p.punkte, [6, 3])

    def test_zu_lange_weg_beginnt_neu(self):
        self.b_ist_weg()
        self.assertEqual(self.p.melde("b", 0.5, 61), 1)
        self.assertEqual(self.p.punkte, [0, 0])

    def test_neuer_spieler_beginnt_neu_und_verdraengt(self):
        self.b_ist_weg()
        self.assertEqual(self.p.melde("c", 0.5, 6), 1)
        self.assertEqual(self.p.punkte, [0, 0])
        self.assertEqual(self.p.melde("b", 0.5, 7), -1)

    def test_nach_neuem_spiel_kein_altes_fortsetzen(self):
        self.p.schritt(0, 5)
        self.p.melde("c", 0.5, 6)      # neues Spiel auf Platz 0
        self.p.punkte = [2, 0]
        self.assertEqual(self.p.melde("b", 0.5, 7), 1)
        self.assertEqual(self.p.punkte, [0, 0])

    def test_zuschauer_laesst_kurz_den_platz_frei(self):
        self.assertEqual(self.p.melde("c", 0.5, 4), -1)
        self.b_ist_weg()
        self.assertEqual(self.p.melde("c", 0.5, 5), -1)
        self.assertEqual(self.p.melde("b", 0.5, 10), 1)
        self.assertEqual(self.p.punkte, [6, 3])

    def test_zuschauer_rueckt_nach(self):
        self.p.melde("c", 0.5, 4)
        self.b_ist_weg()
        for t in range(5, 21):
            self.assertEqual(self.p.melde("c", 0.5, t), -1)
        self.assertEqual(self.p.melde("c", 0.5, 21), 1)
        self.assertEqual(self.p.punkte, [0, 0])


class BauTest(unittest.TestCase):
    def baue(self, zusatz=""):
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t)
            shutil.copytree(ROOT / "src", t / "src")
            for f in ("build.py", "svg.py"):
                shutil.copy(ROOT / f, t)
            with open(t / "src" / "00-index.html", "a", encoding="utf-8") as f:
                f.write(zusatz)
            r = subprocess.run([sys.executable, "-X", "utf8", "build.py"], cwd=t, capture_output=True, text=True, encoding="utf-8")
            return r, sorted(p.name for p in t.glob("*.html"))

    def test_bau_gelingt(self):
        r, seiten = self.baue()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("anleitung.html", seiten)

    def test_link_auf_druckfassung_ist_erlaubt(self):
        r, seiten = self.baue('<a href="projekt8.html">x</a><a href="anleitung.html">y</a><a href="kurzblatt.html">z</a>')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertLessEqual({"projekt8.html", "projekt9.html", "projekt10.html", "anleitung.html", "kurzblatt.html"}, set(seiten))

    def test_toter_link_bricht_vor_dem_schreiben_ab(self):
        r, seiten = self.baue('<a href="p99-fehlt.html">x</a>')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("index verlinkt auf fehlende Seite p99-fehlt", r.stderr)
        self.assertEqual(seiten, [])


if __name__ == "__main__":
    unittest.main()
