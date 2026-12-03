import os

import pytest

from quincaillerie import __version__
from quincaillerie.cli import main


def test_version(capsys):
    try:
        main(["--version"])
    except SystemExit:
        pass
    assert __version__ in capsys.readouterr().out


def test_list(capsys):
    assert main(["list"]) == 0
    out = capsys.readouterr().out
    assert "M12" in out and "M16" in out and "M20" in out and "CR2032" in out and "zinc_clear" in out


@pytest.mark.slow
def test_generate_and_blender_addon(tmp_path, capsys):
    assert main(["generate", "washer", "M5", "--with", "nut", "--no-scene", "--out", str(tmp_path)]) == 0
    assert sorted(os.listdir(tmp_path / "ISO7089_M5" / "assets")) == [
        "ISO4032_M5_000.usdc",
        "ISO4032_M5_000_newton.usda",  # what only Newton reads: a layer over each file
        "ISO4032_M5_000_physx.usda",  # what only PhysX reads: another one
        "ISO7089_M5_000.usda",
        "ISO7089_M5_000_newton.usda",
        "ISO7089_M5_000_physx.usda",
    ]
    assert main(["generate", "nut", "M5", "--nominal", "--no-scene", "--out", str(tmp_path / "nominal")]) == 0
    nominal = sorted(os.listdir(tmp_path / "nominal" / "ISO4032_M5" / "assets"))
    assert nominal == ["ISO4032_M5.usdc", "ISO4032_M5_newton.usda", "ISO4032_M5_physx.usda"]
    assert main(["generate", "screw", "M5", "--with", "holder", "--out", str(tmp_path)]) == 2
    script = tmp_path / "q.py"
    assert main(["blender-addon", "--out", str(script)]) == 0
    assert "class QUINCAILLERIE_USDHook" in script.read_text()
    import zipfile

    assert main(["blender-addon", "--out", str(tmp_path / "q.zip")]) == 0
    names = zipfile.ZipFile(tmp_path / "q.zip").namelist()
    assert sorted(names) == ["__init__.py", "blender_manifest.toml"]


@pytest.mark.slow
def test_no_physics(tmp_path):
    from pxr import Usd, UsdPhysics

    assert main(["generate", "holder", "AA", "--with", "cell", "--no-physics", "--out", str(tmp_path)]) == 0
    for f in (tmp_path / "Holder_AA" / "assets").iterdir():
        st = Usd.Stage.Open(str(f))
        assert not any(p.HasAPI(UsdPhysics.RigidBodyAPI) or p.HasAPI(UsdPhysics.CollisionAPI) for p in st.Traverse())
        assert not any(p.IsA(UsdPhysics.Joint) for p in st.Traverse())
