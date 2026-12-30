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
    assert "ISO8734_6x18" in out and "H7 G7 F8" in out


def test_generate_pins(tmp_path, capsys):
    out = str(tmp_path)
    assert main(["generate", "pin", "6", "--with", "pin_block", "--hole-class", "H7", "--no-scene", "--out", out]) == 0
    names = sorted(
        f for f in os.listdir(tmp_path / "ISO8734_6x18" / "assets") if not f.endswith(("_newton.usda", "_physx.usda"))
    )
    assert names == ["ISO8734_6x18_000.usda", "PinBlock_6H7_000.usda"]
    assert main(["generate", "pin", "6", "--length", "7", "--out", out]) == 2
    assert main(["generate", "screw", "M6", "--hole-class", "H7", "--out", out]) == 2
    assert "pin length 7 mm" in capsys.readouterr().err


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


@pytest.mark.parametrize("command", ["sim-test", "blender-test"])
def test_a_folder_that_does_not_exist_is_named(tmp_path, capsys, command):
    missing = tmp_path / "output" / "nothing"
    with pytest.raises(SystemExit) as stop:
        main([command, str(missing)])
    assert stop.value.code == 2
    message = capsys.readouterr().err
    assert f"{missing} does not exist" in message and "quincaillerie generate" in message
    assert not missing.exists()


def test_a_test_of_nothing_fails(tmp_path, capsys):
    pytest.importorskip("mujoco")
    assert main(["generate", "washer", "M5", "--detail", "low", "--no-scene", "--out", str(tmp_path)]) == 0
    assert main(["sim-test", str(tmp_path / "ISO7089_M5"), "--only", "no_such_check"]) == 1
    assert "no check named 'no_such_check'" in capsys.readouterr().err
    with pytest.raises(SystemExit) as stop:  # the folder above the set
        main(["sim-test", str(tmp_path)])
    assert stop.value.code == 2
    assert "give the folder of one set" in capsys.readouterr().err
    assert [f.name for f in tmp_path.iterdir()] == ["ISO7089_M5"]


def test_a_second_run_replaces_the_first(tmp_path):
    """Fewer instances, another part, no scene: nothing of the first run stays among them."""
    from quincaillerie.pack import check_pack, read_manifest

    common = ["--detail", "low", "--out", str(tmp_path)]
    folder = tmp_path / "ISO4032_M5"
    assert main(["generate", "nut", "M5", "--with", "washer", "--count", "3", "--usdz", *common]) == 0
    assert read_manifest(folder)["assets"] == 6
    mine = folder / "assets" / "mine.txt"
    mine.write_text("not written by quincaillerie")
    assert main(["generate", "nut", "M5", "--engines", "newton", "--no-scene", *common]) == 0
    assert sorted(f.name for f in folder.iterdir()) == ["assets", "instances.csv", "manifest.json", "materials"]
    assert sorted(os.listdir(folder / "assets")) == ["ISO4032_M5_000.usdc", "ISO4032_M5_000_newton.usda", "mine.txt"]
    assert read_manifest(folder)["assets"] == 1 and check_pack(folder) == []
