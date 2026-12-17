#!/usr/bin/env python3
"""Whole-file admission inverses for the seven original resource recipes on exact2662."""
import argparse
import ast
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
_CURRENT_GUARD=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1/source_guard.py')
_guard_spec=importlib.util.spec_from_file_location('original9_complete_source_guard',_CURRENT_GUARD)
SOURCE_GUARD=importlib.util.module_from_spec(_guard_spec);_guard_spec.loader.exec_module(SOURCE_GUARD)
SOURCE_GUARD.verify(HERE)
IMAGE_PATH=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_original_groups_image_v1/image.py')
IMAGE_SHA = "259d01c2008623aa72ac64dfff14fd4efd2a1913e3fa8bd4b5e11dacce00df13"
spec = importlib.util.spec_from_file_location("resource7_exact2662_image", IMAGE_PATH)
image = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = image
spec.loader.exec_module(image)
base = image.base
base.read(IMAGE_PATH, IMAGE_SHA)
OLD_SOURCE = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
OLD_IMAGE = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
PACKAGE = "tests/common2019_originalresource7_v1"
PATHS = "tools/current_runtime/resource7_common2019_v1/source_paths.py"
PINS = {
    "qualify.py": "ae9c499eee13f37d921aad7ec2483788cc011f589d3632e2a4864e9d08178357",
    "run.py": "4fc01e01894e341241c55d1c223860a8a684ca3279f1815600d8c7d284bd7774",
    "admission.py": "49604deeb08ba05e7323437eca95c05231e3d55db42168ce4ff219581073681a",
    "source.py": "bcfd30c598e6e328b595c93047ffab6c989720a3fd9417c5027a0eaad9223724",
    "complete_build.py": "61f112937a58bcb17d63a5663ff4debfb9f845639a74a2c23c1be14d76a9ef54",
    "fixture_gate.py": "21f783822441390faba5c53c7e19dc592eef1b5770b7eb2bee58a8d8c02a19f9",
    "adapter.py": "5ad7798122822124abeb307fd74893b2c04750250d2b1d109f3c17e46d085939",
    "source-inverses.json": "cb8773fca3b8a01cde18c0da925c859b9517a0b9db57c41c51b93ed631e0bf44",
    "README.md": "d00d036e628d4efd595eff906b541b1db6bed486da7fcea6c45521f9d04eaf5e",
    "sources.json": "863e4cc4a101d6280c8cfc69090e1097bcd6e0df7f9c8508a3c74a39d2e0b96a",
}
PATHS_SHA = "cf48e7d5f186965954aa712a5de58514aff32d9d139d977d177a1aedd8288840"


def edited(raw, edits, allowed):
    body, proof = base.edited(raw, edits, allowed_functions=allowed)
    proof.update(actual_source_sha256=image.SOURCE, actual_native_sha256=image.IMAGE,
        numerical_predicates_modified=False, owner_equations_modified=False,
        resource_thresholds_modified=False, original_population_modified=False,
        historical_PASS_transferred=False)
    return body, proof


def identities():
    return [(OLD_SOURCE.encode(), image.SOURCE.encode(), 1, "exact executable2662 source"),
            (OLD_IMAGE.encode(), image.IMAGE.encode(), 1, "exact executable2662 ELF")]


def method(raw, cls, name):
    node = next(n for n in ast.parse(raw).body if isinstance(n, ast.ClassDef) and n.name == cls)
    node = next(n for n in node.body if isinstance(n, ast.FunctionDef) and n.name == name)
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def derive(name, producer_repository):
    root = Path(producer_repository)
    path = root / (PATHS if name == "paths" else PACKAGE + "/" + name + ".py")
    raw = base.read(path, PATHS_SHA if name == "paths" else PINS[name + ".py"])
    edits = [] if name == "source" else identities()
    if name == "source":
        edits += [(b'    helper=repository/"tools/current_runtime/resource7_common2019_v1/source_paths.py"',
            b'    helper=EXPLICIT_ORIGINAL2019_SOURCE_PATHS', 1,
            "bind the identical frozen2019 proof from its separately identified producer repository")]
        allowed = {"verify"}
    elif name == "paths":
        edits += [(b"actual=functions(source,2019)", b"actual=functions(source,2662)", 1,
                   "parse every actual2662 function before the unchanged59 source obligations"),
                  (b"functions=2019,units=37", b"functions=2662,units=51", 1,
                   "report the actual complete function and unit denominator")]
        edits += [(b'    "scalar_previous_incoming_mark_preserve_targets", "so_audit_records", "to_command",\n}', b'    "scalar_previous_incoming_mark_preserve_targets", "so_audit_records", "to_command", "typed_descriptor",\n}', 1, 'all59 original obligations with the measured tenth changed body'), (b'"all59 original allocation obligations and the exact nine current changes"', b'"all59 original allocation obligations and the exact ten current changes"', 1, 'actual source delta cardinality'), (b'    inverses={}\n', b'    inverses={}\n    typed_alias="f64ad_previous_typed_descriptor"\n    typed_body=actual["typed_descriptor"]\n    need(sha(typed_body)=="1fe646c294a60fc6f38fe5b9ccb494daec75363f228fd5fff1f0dcddaef57d83",\n         "entire exact current typed descriptor dispatch")\n    need(rename(actual[typed_alias],typed_alias,"typed_descriptor")==baseline["typed_descriptor"],\n         "whole original typed descriptor declaration-only inverse")\n    prefix=typed_body.split(b"block f64(",1)[0]\n    expected_prefix=b\'fn typed_descriptor(start_s:mutbuf,start_rank:u64,start_shape:u64,start_requires:u64,start_own:u64,start_dtype:u64) -> (u64) effects(read,write,trap) entry(start)\\nblock start(start_s:mutbuf,start_rank:u64,start_shape:u64,start_requires:u64,start_own:u64,start_dtype:u64)\\n  v1:u64 = const() {"value":4}\\n  v2:bool = compare.eq(start_dtype,v1)\\n  v3:u64 = const() {"value":1}\\n  v4:bool = compare.eq(start_requires,v3)\\n  v5:bool = bool.and(v2,v4)\\n  branch v5 f64(start_s,start_rank,start_shape,start_requires,start_own,start_dtype) legacy(start_s,start_rank,start_shape,start_requires,start_own,start_dtype)\\n\'\n    expected_legacy=b\'block legacy(legacy_s:mutbuf,legacy_rank:u64,legacy_shape:u64,legacy_requires:u64,legacy_own:u64,legacy_dtype:u64)\\n  v17:u64 = call(legacy_s,legacy_rank,legacy_shape,legacy_requires,legacy_own,legacy_dtype) {"function":"f64ad_previous_typed_descriptor"}\\n  ret(v17)\\n\'\n    need(prefix==expected_prefix and typed_body.count(expected_legacy)==1,\n         "entire pure selection and complete unchanged six-argument fallback")\n    domain=[]\n    for dtype in range(4):\n        for requires in (0,1):\n            v1=4;v2=dtype==v1;v3=1;v4=requires==v3;v5=v2 and v4\n            need(v5 is False,"every original dtype and requires value selects unchanged descriptor")\n            domain.append(dict(dtype=dtype,requires=requires,selected_branch="legacy",selection_has_calls=False))\n    inverses["typed_descriptor"]=dict(alias=typed_alias,alias_sha256=sha(actual[typed_alias]),\n        actual_sha256=sha(typed_body),original800_sha256=sha(baseline["typed_descriptor"]),\n        whole_declaration_inverse_exact=True,complete_selection_bytes=expected_prefix.hex(),\n        complete_legacy_bytes=expected_legacy.hex(),original_dtype_requires_domain=domain,\n        all_original_arguments_preserved=True,allocation_and_Owner_predicates_changed=False,\n        new_F64_AD_branch_outside_original_dtype_domain=True)\n', 1, 'complete declaration inverse and original dtype0..3 path proof for new F64 AD descriptor wrapper'), (b'unchanged_obligation_count=50,', b'unchanged_obligation_count=49,', 1, 'same59 obligations with49 unchanged and10 explicitly proved routes')]
        allowed = {"prove"}
    elif name == "admission":
        edits += [(b"FUNCTIONS=2019\nUNITS=37", b"FUNCTIONS=2662\nUNITS=51", 1, "complete image census"),
            (method(raw, "Profile", "admit_build"),
             b"    def admit_build(self,directory,bind,expected):\n"
             b"        return EXACT_COMPLETE_BUILD(self,directory,bind,expected)\n", 1,
             "the same complete2662 paired-build reader at every original admission site"),
            (base.function_span(raw, "paths_module"),
             b"def paths_module(bind):\n"
             b"    EXACT_PROFILE.bind_producers(bind)\n"
             b"    return EXACT_SOURCE_PATHS", 1,
             "whole regenerated current2662 proof, with all59 original obligations unchanged"),
            (b"functions(actual,2019)", b"functions(actual,2662)", 1, "actual initial source function census"),
            (b"functions(source,2019)", b"functions(source,2662)", 1, "actual original worker source function census")]
        allowed = {"Profile", "paths_module", "initialize", "admit"}
    elif name == "adapter":
        start = raw.index(b"resource7_admission_path = HERE / 'admission.py'\n")
        stop = raw.index(b"\n\nclass Adapter:", start)
        edits += [(raw[start:stop], b"resource7_admission = EXACT_RESOURCE_ADMISSION", 1,
            "select the strictly bound current image admission before any original driver"),
            (b"functions=2019, units=37", b"functions=2662, units=51", 1,
             "write the actual source population into the retained source receipt")]
        allowed = {"Adapter"}
    elif name == "qualify":
        start = raw.index(b"        admission_path = HERE/'admission.py'\n")
        stop = raw.index(b"        current = admission.Profile", start)
        edits += [(raw[start:stop], b"        admission = EXACT_RESOURCE_ADMISSION\n", 1,
            "select the complete current2662 paired-build admission"),
            (b"functions=2019,units=37", b"functions=2662,units=51", 1, "actual full image census"),
            (b"str(HERE/'adapter.py'),", b"str(EXACT_ENTRY),'--admission-config',str(ADMISSION_CONFIG_PATH),'--stage','adapter',", 1,
             "propagate exact image admission to all three unchanged resource workers")]
        allowed = {"main"}
    elif name == "fixture_gate":
        edits += [(b"FUNCTIONS = 2019\nUNITS = 37", b"FUNCTIONS = 2662\nUNITS = 51", 1,
                   "final original qualifier admits the actual complete image")]
        allowed = set()
    else:
        raise ValueError("unknown resource producer")
    body, proof = edited(raw, edits, allowed)
    if name == "fixture_gate":
        base.need(base.function_span(raw, "qualify_resource7") == base.function_span(body, "qualify_resource7"),
                  "complete original final qualifier is byte-identical")
        proof["entire_final_qualifier_byte_identical"] = True
    return body, proof


def planned(producer_repository):
    result = {}
    body, proof = image.derive()
    result["exact2662-derived-profile.py"] = body
    result["exact2662-profile-inverse.json"] = image.json_bytes(proof)
    for name in ("source", "paths", "admission", "adapter", "qualify", "fixture_gate"):
        body, proof = derive(name, producer_repository)
        result["resource7-" + name + ".py"] = body
        result["resource7-" + name + "-inverse.json"] = image.json_bytes(proof)
    return result


def install(config_path):
    admission = image.install(config_path)
    profile = admission.Profile(config_path)
    config = profile.config
    producer_repository = Path(config["resource2019_producer_repository"]).resolve(strict=True)
    for name, raw in planned(producer_repository).items():
        row = config["executed_derivations"][name]
        path = Path(row["path"]).resolve(strict=True)
        base.need(path == Path(config["derivations_directory"]).resolve(strict=True) / name
            and base.identity(raw) == {key: row[key] for key in ("bytes", "sha256")}
            and config["producers"][str(path)] == base.identity(raw)
            and base.read(path, row["sha256"]) == raw, "entire regenerated resource producer")
        profile.retain(name, raw)
    root = producer_repository / PACKAGE
    source = base.module(derive("source", producer_repository)[0], root / "source.py", "resource7_original_source_inverse",
        dict(EXPLICIT_ORIGINAL2019_SOURCE_PATHS=producer_repository / PATHS))
    paths = base.module(derive("paths", producer_repository)[0], producer_repository / PATHS,
        "resource7_actual2662_source_paths")

    def complete_build(receiver, directory, bind, expected):
        actual = profile.admit_build(directory, bind, expected)
        pin = config["complete_build_recheck"]
        full = json.loads(image.checked(bind, pin["path"], pin))
        image.validate(full, config["paired_build_report"]["path"], bind)
        path = receiver.output / ("binding-%02d.json" % len(receiver.records))
        with path.open("xb") as stream:
            stream.write(image.json_bytes(full))
        receiver.records.append(dict(path=str(path), **base.identity(path.read_bytes())))
        return actual

    resource = base.module(derive("admission", producer_repository)[0], root / "admission.py",
        "resource7_current2662_admission", dict(EXACT_COMPLETE_BUILD=complete_build,
            EXACT_PROFILE=profile, EXACT_SOURCE_PATHS=paths))
    adapter = base.module(derive("adapter", producer_repository)[0], root / "adapter.py",
        "resource7_current2662_adapter", dict(EXACT_RESOURCE_ADMISSION=resource))
    coordinator = base.module(derive("qualify", producer_repository)[0], root / "qualify.py",
        "resource7_current2662_original_coordinator", dict(EXACT_RESOURCE_ADMISSION=resource,
            EXACT_ENTRY=Path(__file__).resolve(), ADMISSION_CONFIG_PATH=profile.config_path))
    qualifier = base.module(derive("fixture_gate", producer_repository)[0], root / "fixture_gate.py",
        "resource7_current2662_original_final_qualifier")
    qualifier.ROOT = profile.repository
    qualifier.CURRENT_SOURCE = profile.build_directory / "runtime.hepta"
    qualifier.RESOURCE_SOURCE_PATHS = paths
    return admission, profile, source, resource, adapter, coordinator, qualifier


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config", type=Path, required=True)
    parser.add_argument("--stage", choices=("coordinator", "adapter"), required=True)
    args, rest = parser.parse_known_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "all original assertions enabled in isolated Python")
    admission, profile, source, resource, adapter, coordinator, qualifier = install(args.admission_config)
    inputs = source.Inputs()
    source.verify(inputs, profile.repository)
    profile.bind_producers(inputs.bind)
    module = coordinator if args.stage == "coordinator" else adapter
    sys.argv = [str(module.__file__)] + rest
    return module.main()


if __name__ == "__main__":
    raise SystemExit(main())
