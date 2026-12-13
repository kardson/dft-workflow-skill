"""Hand-constructed two-site protocol test. No solver or external data."""
import json
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import paired_exchange as x


def sample():
    s = ["He", "He"]
    g = dict(species=s, labels=s, indices=[1,2], fixed=[[False]*3]*2,
             cell_A=[[6,0,0],[0,6,0],[0,0,6]], fractional=[[0,0,0],[.5,.5,.5]], pbc=[True]*3)
    row = dict(id="one", geometry=g, species=s, species_representation="ordinary_atoms",
               units=["eV","angstrom"], energy_eV=0, energy_reference="relative to frame zero",
               dft_group="toy", forces_eV_per_angstrom=[[0,0,0]]*2,
               stress_unit="GPa", stress_convention="tension xyz",stress=[[0,0,0]]*3)
    row["configuration_sha256"] = x.identity(row)
    return dict(kind="evaluate", source="artificial",reason="test",records=[row])


class Exchange(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        self.a,self.b = [self.root / n / "binding.json" for n in ("DFT","MD")]
        for a,b in [(self.a,self.b),(self.b,self.a)]:
            a.parent.mkdir()
            x.publish(a,dict(version=1,role=a.parent.name,peer="../"+b.parent.name+"/binding.json",ledger=".."))
            x.publish(a.parent/"task.json",sample())
            x.publish(a.parent/"answer.json",dict(sample(),kind="result"))

    def test_roles(self):
        for a,b in [(self.a,self.b),(self.b,self.a)]:
            task = x.operate(a,"request",payload="task.json")
            with self.assertRaises(ValueError):
                x.operate(a,"reply",task,"answer.json")
            def answer(_):
                try:
                    x.operate(b,"reply",task,"answer.json")
                    return 1
                except FileExistsError:
                    return 0
            with ThreadPoolExecutor(2) as pool:
                self.assertEqual(sum(pool.map(answer,range(2))),1)
            self.assertEqual(x.operate(a,"show",task)["status"],"answered")
            (self.root/(task+".request.json")).write_text("{}")
            with self.assertRaises(KeyError):
                x.operate(b,"show",task)

    def test_guards(self):
        with self.assertRaises(ValueError):
            x.operate(self.a,"request",payload="../MD/task.json")
        for k,v in [("units",["J","m"]),("species_representation","pseudo_atoms"),
                    ("configuration_sha256","bad")]:
            payload = sample()
            payload["records"][0][k] = v
            with self.assertRaises(ValueError):
                x.validate(payload)
        row = sample()
        row["records"][0]["geometry"]["fractional"].reverse()
        with self.assertRaises(ValueError):
            x.validate(row)
        self.b.write_text('{"version": 9}')
        with self.assertRaises(ValueError):
            x.bound(self.a)
        self.b.unlink()
        with self.assertRaises(OSError):
            x.bound(self.a)

    def test_export(self):
        target = self.root/"DFT/ref.json"
        x.export_reference(self.a.parent/"task.json",target)
        self.assertEqual(x.read(target)["records"],sample()["records"])

if __name__ == "__main__":
    unittest.main()
