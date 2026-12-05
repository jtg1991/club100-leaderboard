import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "scripts"))
from update import parse_splits
F = pathlib.Path(__file__).resolve().parent / "fixtures"
def test_doubles():
    r = parse_splits((F / "gallagher_hambleton.txt").read_text())
    assert r["time"] == "01:00:11"
    assert r["runs"] == "2:34 2:49 2:54 2:57 3:04 2:56 2:57 4:17".split()
    assert r["stations"] == "4:11 1:57 3:11 2:44 4:27 1:28 3:21 3:48".split()
def test_solo():
    r = parse_splits((F / "reilly.txt").read_text())
    assert r["time"] == "01:16:41"
    assert r["stations"][-1] == "4:19" and r["runs"][-1] == "5:23"
def test_unfinished():
    assert parse_splits("Holly Lane\nWOMEN\nResults will appear after the race") is None
if __name__ == "__main__":
    test_doubles(); test_solo(); test_unfinished(); print("all tests passed")
