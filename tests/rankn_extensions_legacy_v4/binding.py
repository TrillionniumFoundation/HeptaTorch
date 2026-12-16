"""Bind complete original Sum32 to the frozen exact2537 image admission."""
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = HERE.with_name("rankn_extensions_legacy_v2")
COMMON = HERE.with_name("triangle_integrated_original35_v1")
ORIGINAL = HERE.with_name("triangle_integrated_original_sum32_v1")
UTILITY = COMMON / "admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
KIND = "extensions2537-complete-original-sum32-v4"
RECHECKER = PREVIOUS / "build_recheck.py"
GETTER_ADAPTER = ROOT / "tools/current_runtime/integrated_activation1177_gradfn_mode/observer_adapter.py"
GETTER_ADAPTER_SHA = "de17ccab84ee8367f9e0936b874c87da3ac02a9e3140d5bf0c066aa462331432"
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
    "source.py": "fb3c52d1742a1965114cd22e278d86507454ca32a0ef75ed8a09b067402e387a",
    "suite.py": "5082bc2d44798c2327d372b3e8daf1ac8b7495c77a35c8e9ad1218a7260b83f8",
    "worker.py": "c95524c8fef21ce1e3d28279fe430847c04425b281ec2301a746937637f4a5e9",
    "read.py": "d9d553a2f13d4533c01192fdbb3c9ad98a2f2c4d842b69accf482c52ee747159",
}
COMMON_PINS = {
    "admission.py": UTILITY_SHA,
    "ci_admission.py": "401b2fb82cf8ae0f2bacfad64bca26570781b975ff714ab159a65d20e10ff17f",
    "legacy76.py": "5f2c8929c541450e85afd91b2a769852125fdf1e7b58f2811e38ce71cf4e3357",
}

_spec = importlib.util.spec_from_file_location("sum32_exact2537_complete_inverse_utilities", UTILITY)
utility = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)
for _name, _pin in FROZEN_V2.items():
    utility.read(PREVIOUS / _name, _pin)
for _name, _pin in ORIGINAL_PINS.items():
    utility.read(ORIGINAL / _name, _pin)
for _name, _pin in COMMON_PINS.items():
    utility.read(COMMON / _name, _pin)
utility.read(GETTER_ADAPTER, GETTER_ADAPTER_SHA)
image = utility.module(utility.read(PREVIOUS / "image.py", FROZEN_V2["image.py"]),
    PREVIOUS / "image.py", "sum32_frozen_complete2537_image")
utility.need(image.FUNCTIONS == 2537 and image.UNITS == 45
             and image.SOURCE == "a0e88058fc6add7ac038038602f1f4602372fe08f3efab0f330eaa66b6c9712a"
             and image.IMAGE == "1c521aca5d469d6589d88cfcfd8f53051f372f3a45ddd562fcdff6d5f7909d42",
             "the exact previously frozen2537 image, with no build qualification inferred")
_profile_body, _profile_inverse = image.derive()
# Preparation imports the original fixture/final qualifier before a run config
# exists. Give that whole source its exact IMAGE and full Profile definitions;
# no Profile is constructed and no native/build admission runs here.
admission = utility.module(_profile_body, image.BASE_PATH, "admission", dict(EXACT_IMAGE=image))


def current_derivation():
    path = HERE / "derive.py"
    return utility.module(utility.read(path), path, "sum32_exact2537_whole_source_derivation")


def getter():
    path = HERE / "getter.py"
    return utility.module(utility.read(path), path, "sum32_complete_explicit_gradfn_getter")


def planned():
    rows = {"exact2537-profile.py": _profile_body,
            "exact2537-profile-inverse.json": image.json_bytes(_profile_inverse)}
    checker = utility.module(utility.read(RECHECKER, FROZEN_V2["build_recheck.py"]),
                             RECHECKER, "sum32_frozen2537_build_recheck")
    body, inverse = checker.derive()
    rows.update({"exact2537-build-rechecker.py": body,
                 "exact2537-build-rechecker-inverse.json": image.json_bytes(inverse)})
    extra = current_derivation().files()
    utility.need(not rows.keys() & extra.keys(), "disjoint whole Sum32 and exact image derivations")
    rows.update(extra)
    return rows


def source_paths():
    # Keep the ten immutable v2 producers; its later execution and Library
    # receipts are evidence, never inherited numerical qualification here.
    paths = {path for path in image.producer_paths() if path.parent != PREVIOUS}
    paths.update(PREVIOUS / name for name in FROZEN_V2)
    paths.update(COMMON / name for name in COMMON_PINS)
    paths.update(ORIGINAL / name for name in ORIGINAL_PINS)
    paths.update(path for path in HERE.iterdir()
                 if path.is_file() and path.suffix in (".py", ".json", ".md"))
    paths.add(GETTER_ADAPTER)
    paths.update(ROOT / path for path in (
        "tests/current_runtime_legacy/run.py", "tests/current_runtime_legacy/sum32.py",
        "tests/qualify_current_runtime.py", "tests/current_runtime_fixtures.py",
        "tests/current_runtime_process.py"))
    return sorted(paths)


def checked(config, name, raw):
    row = config["executed_derivations"][name]
    path = Path(row["path"]).resolve(strict=True)
    utility.need(path == Path(config["derivations_directory"]).resolve(strict=True) / name,
                 "one explicitly retained Sum32 whole-source derivation")
    expected = {key: row[key] for key in ("bytes", "sha256")}
    utility.need(utility.identity(raw) == expected == config["producers"][str(path)]
                 and utility.read(path, expected["sha256"]) == raw,
                 "whole actual Sum32/image reader equals its retained complete inverse: " + name)


def install(config_path):
    config = json.loads(utility.read(config_path))
    utility.need(config["sum32_admission"] == KIND
                 and config["schema"] == image.CONFIG_SCHEMA
                 and config["image_admission"] == image.KIND,
                 "explicit original Sum32 on the frozen complete2537 image admission")
    generated = planned()
    utility.need(set(config["executed_derivations"]) == set(generated),
                 "all and only the executed complete Sum32 and image derivations")
    for name, raw in generated.items():
        checked(config, name, raw)
    actual = image.install(config_path)
    utility.need(actual.SOURCE == image.SOURCE and actual.IMAGE == image.IMAGE
                 and actual.FUNCTIONS == 2537 and actual.UNITS == 45,
                 "native and pure workers select the identical full2537 Profile")
    return actual
