"""scripts/neueste_versionen.py ohne Internet."""
import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "neueste_versionen", Path(__file__).resolve().parents[1] / "scripts" / "neueste_versionen.py")
nv = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(nv)

MANIFEST = [
    {"version": "3.16.0-alpha.2", "stable": False},
    {"version": "3.15.2", "stable": True},
    {"version": "3.15.10", "stable": True},
    {"version": "3.9.25", "stable": True},
]


def test_neueste_stabile_ohne_vorabversion_und_numerisch():
    assert nv.neueste_stabile(MANIFEST) == "3.15.10"


def test_main_meldet_veraltetes_python(monkeypatch, capsys):
    class Antwort:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def read(self):
            import json
            return json.dumps(MANIFEST).encode()

    monkeypatch.setattr(nv.urllib.request, "urlopen", lambda *a, **k: Antwort())
    assert nv.main(["--python", "3.15.2"]) == 1
    assert "3.15.10" in capsys.readouterr().out
    assert nv.main(["--python", "3.15.10"]) == 0
