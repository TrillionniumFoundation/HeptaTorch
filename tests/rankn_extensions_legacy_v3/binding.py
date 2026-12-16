"""Reuse the complete frozen exact2537 image admission for original76."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = HERE.with_name("rankn_extensions_legacy_v2")
COMMON = HERE.with_name("triangle_integrated_original35_v1")
UTILITY = COMMON / "admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
KIND = "extensions2537-complete-original76-v3"
RECHECKER = PREVIOUS / "build_recheck.py"
FROZEN_V2 = {
    "README.md": "1eb00105a3761ab2127394fdf2e46563155049c3c5e432ee481770ad4b8c5e78",
    "audit.json": "37c490b2810ffd32ed3d861f0789fcaa573e45280d7fd59446c1806aa5c4297c",
    "audit.py": "b37655c9788423793d1e1149c8ff5526a6ad5d8390a0df5c1bbdde60740b8187",
    "build_recheck.py": "8673f6f37c89cbe6d549738a0d11e250425c8c4a35e2511427f3e77df744759b",
    "check.py": "2a7d77acdae0530f51c03d00a2dd06d49b4d467a63295061ab71c705a6e73f1e",
    "derive.py": "4eff27e281fb3efcfd8e2169af92567eb20794796233233e472b06da73d58e20",
    "entry.py": "c31dcf3510567c96668bc95f35aa93244bf395308a61700827cbd97fbcbad9c6",
    "image.py": "c415e6524c60513713b947bb75428bf684be1dbebbb16e45ecda6edfa6de1f08",
    "run.py": "e3a59b5be33c025738cbf328a1aa84cc6012241159418e2607301c33261e767d",
    "source-proof.json": "f0498f6e80184db6076b7cde665fba6d7d863a7a882ee1869846c3717a2eb6eb",
}
ORIGINAL_PINS = {
    "legacy76.py": "5f2c8929c541450e85afd91b2a769852125fdf1e7b58f2811e38ce71cf4e3357",
    "legacy76_explicit.py": "1ced35371cf8743bf359098524ce52abf9c1eebe417f03e85c8fa66a44fe0773",
    "legacy76_read.py": "c2ee7a2636c086a8ceb8a826e14d68661b0c82b9751117a60f3fc1351e95be54",
    "legacy76_suite.py": "69afda1b9265f6bd33ce57f8805aebc4d7f6a7d5794ac8181dcafba90c8df9a8",
    "ci_entry.py": "b59715ae7a34cb8b3e7d78ca01efca24d80177299a8967dc88cd62ab565d0f93",
    "ci_admission.py": "401b2fb82cf8ae0f2bacfad64bca26570781b975ff714ab159a65d20e10ff17f",
    "f32.py": "aa651981efd9e8478b2097d3657471d67d2e84ca57c613be95f2b0a02ebf54b7",
    "f32_replay.py": "19f4cb9c6ceab4a0d652b2046901bec630b778696bca2eefd6946bbb6c0ede47",
}

_spec = importlib.util.spec_from_file_location("original76_exact2537_inverse_utility", UTILITY)
utility = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)
for _name, _pin in FROZEN_V2.items():
    utility.read(PREVIOUS / _name, _pin)
for _name, _pin in ORIGINAL_PINS.items():
    utility.read(COMMON / _name, _pin)
_old_derive = utility.module(utility.read(PREVIOUS / "derive.py", FROZEN_V2["derive.py"]),
    PREVIOUS / "derive.py", "original76_frozen2537_f32_derivation")
_body, _inverse = _old_derive.derive("entry")
previous_entry = utility.module(_body, PREVIOUS / "entry.py", "original76_frozen2537_image_entry",
    dict(LEGACY_PROFILE_FILES=_old_derive.profile_files, WHOLE_F32_WRAPPER_INVERSE=_inverse))
image = previous_entry.image
utility.need(image.FUNCTIONS == 2537 and image.UNITS == 45
             and image.SOURCE == "a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a"
             and image.IMAGE == "1c521aca5d469d6589d88cfcfd8f53051f372f3a45ddd562fcdff6d5f7909d42",
             "only the already frozen complete2537 image admission")


def current_derivation():
    path = HERE / "derive.py"
    return utility.module(utility.read(path), path, "original76_exact2537_coordinator_derivation")


def planned():
    rows = previous_entry.planned()
    extra = current_derivation().files()
    utility.need(not rows.keys() & extra.keys(), "distinct complete original76 wrapper derivations")
    rows.update(extra)
    return rows


def source_paths():
    # The ten pre-execution v2 sources are immutable inputs. Its subsequent
    # qualification/Library receipts are evidence, not executable producers or
    # inherited runtime qualification, and are deliberately not inputs here.
    paths = {path for path in image.producer_paths() if path.parent != PREVIOUS}
    paths.update(PREVIOUS / name for name in FROZEN_V2)
    paths.update(COMMON / name for name in ORIGINAL_PINS)
    paths.update(path for path in HERE.iterdir()
                 if path.is_file() and path.suffix in (".py", ".json", ".md"))
    paths.update((ROOT / "tests/current_runtime_legacy/run.py",
                  ROOT / "tests/qualify_current_runtime.py",
                  ROOT / "tests/current_runtime_fixtures.py",
                  ROOT / "tests/current_runtime_process.py",
                  ROOT / "tools/current_runtime/integrated_activation1177_gradfn_mode/observer_adapter.py"))
    return sorted(paths)


def install(config_path):
    config = json.loads(utility.read(config_path))
    utility.need(config["original76_admission"] == KIND
                 and config["schema"] == image.CONFIG_SCHEMA
                 and config["image_admission"] == image.KIND,
                 "explicit complete original76 on the frozen exact2537 admission")
    for name, raw in planned().items():
        previous_entry.checked(config, name, raw)
    admission, f32 = previous_entry.install(config_path)
    admission.need(admission.SOURCE == image.SOURCE and admission.IMAGE == image.IMAGE
                   and admission.FUNCTIONS == 2537 and admission.UNITS == 45
                   and Path(f32.__file__).resolve() == COMMON / "f32.py",
                   "actual original76 and captured-Owner readers share the complete2537 profile")
    return admission
