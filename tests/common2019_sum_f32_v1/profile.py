"""Complete actual2019 build admission; no historical native acceptance is reused."""
import hashlib
import json
from pathlib import Path
import types

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
FUNCTIONS, UNITS = 2019, 37
READER_SHA = "14a5f6d453f120ab366374f6b85bc3260b6b262e289767cf5e25c23dbd7150d5"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def complete_binding(directory, bind, expected=None):
    directory = Path(directory).resolve(strict=True)
    bind(Path(__file__).resolve())
    need(directory.name == "native", "actual complete native build directory")
    reader_path = ROOT / "tests/typed_view_vjp_combined_v1/build_binding.py"
    raw = bind(reader_path, READER_SHA)
    reader = types.ModuleType("sumf32_actual_complete2019_build_reader")
    reader.__file__ = str(reader_path)
    exec(compile(raw,str(reader_path),"exec",dont_inherit=True,optimize=0),reader.__dict__)
    build_raw = bind(directory / "build.json", expected)
    build = json.loads(build_raw)
    bound = reader.bind_current(directory / "build.json", directory / "heptatorch")
    need(bound["source_sha256"] == SOURCE and bound["native_sha256"] == IMAGE
         and bound["functions"] == FUNCTIONS and bound["units"] == UNITS
         and bound["complete_build_custody_rechecked"] is True
         and bound["all_external_build_inputs_rechecked"] is True
         and bound["complete_parent_and_original_source_inverses_rechecked"] is True
         and bound["complete_child_source_inverses_rechecked"] is True
         and len(bound["complete_native_artifacts"]["artifacts"]) == 117,
         "every actual117 artifact and every complete parent/child source inverse")
    need(hashlib.sha256(bind(directory / "runtime.hepta", SOURCE)).hexdigest() == SOURCE
         and hashlib.sha256(bind(directory / "heptatorch", IMAGE)).hexdigest() == IMAGE,
         "actual executable and its whole source")
    need(build["functions"] == FUNCTIONS and len(build["units"]) == UNITS,
         "actual build report functions and complete unit population")
    need(bind(directory / "build.json", expected) == build_raw, "actual build report unchanged after binding")
    return build, bound


def admit_build(directory, bind, expected=None):
    build, bound = complete_binding(directory, bind, expected)
    build["common2019_complete_binding"] = bound
    return build
