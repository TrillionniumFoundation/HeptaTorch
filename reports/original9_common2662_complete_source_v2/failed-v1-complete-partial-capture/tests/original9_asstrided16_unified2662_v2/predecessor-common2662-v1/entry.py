#!/usr/bin/env python3
"""Exact2662 admission for all four complete original AsStrided16 readers."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
_CURRENT_GUARD=Path('/data/heptatorch-26f138-original9-unified2662-v1/source/tests/original9_unified2662_common_v1/source_guard.py')
_guard_spec=importlib.util.spec_from_file_location('original9_complete_source_guard',_CURRENT_GUARD)
SOURCE_GUARD=importlib.util.module_from_spec(_guard_spec);_guard_spec.loader.exec_module(SOURCE_GUARD)
SOURCE_GUARD.verify(HERE)
IMAGE_PATH=Path('/data/heptatorch-26f138-unified-sqrt-l9-2662-candidate01/source/tests/unified_sqrt_l9_original_groups_image_v1/image.py')
IMAGE_SHA = "259d01c2008623aa72ac64dfff14fd4efd2a1913e3fa8bd4b5e11dacce00df13"
spec = importlib.util.spec_from_file_location("asstrided16_exact2662_image", IMAGE_PATH)
image = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = image
spec.loader.exec_module(image)
base = image.base
base.read(IMAGE_PATH, IMAGE_SHA)
ORIGINAL_SOURCE = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
ORIGINAL_IMAGE = "083a92ad78977396f6d2cacff7b7f559cec4871dfcfb67624db48b6f8d64c3d5"
PINS = {
    "common.py": "edc725271b693a18e556710aae42795ddf28222950250e89093de328c55911fa",
    "worker.py": "c81f5eb69cdd98847f10e28280588dec03a369e3fd94ca3a41ad2d2bf4f20bc0",
    "qualify.py": "0e090798a82bee05d809f7c15b4b24c96a0196bb21aeedc9ba2ce56d137ad13e",
    "sources.json": "28ebdd8182315916c6caa58220f3225fae30050038b2419f674d28ddcad9639b",
}
STATE_HEADER = "53f91fb22e2363dc607c2d8a9a1b343e2875b3b4540be72f8035b82a06680c86"
STATE_DELEGATE = "2d8c85f0b97bb4011655115a512e6079319913caf6f1e9a7b2a5f92488e65cbb"
ORIGINAL_STATE_HEADER = "1474cd592a1041c01c517e2bd27c206c07f826dfe498c1f4374212333633e980"


def actual_tag(functions, historical, name, pin, tag):
    """Bind the actual format checker, including its complete renamed old body."""
    literal = ('{"value":' + str(struct.unpack("<Q", tag.encode())[0]) + '}').encode()
    old = historical[name]
    base.need(base.sha(old) == pin and literal in old, "fixed original tag checker")
    actual = functions[name]
    if name != "state_header":
        base.need(actual == old, "entire actual original format function unchanged: " + name)
        return dict(actual=base.identity(actual), original=base.identity(old),
                    complete_body_byte_identical=True, tag=tag)
    base.need(tag == "HTSINT02" and pin == ORIGINAL_STATE_HEADER
        and base.sha(actual) == STATE_HEADER, "complete exact2662 state_header wrapper")
    delegated = functions["ua2019_state_header"]
    before, after = b"fn state_header(", b"fn ua2019_state_header("
    base.need(base.sha(delegated) == STATE_DELEGATE and delegated.count(after) == 1
        and delegated.replace(after, before, 1) == old
        and old.count(before) == 1 and old.replace(before, after, 1) == delegated,
        "every original state checker byte recovered by the sole function-name change")
    base.need(b'call(v0) {"function":"ua2019_state_header"}' in actual
        and b"branch v3 size(v0) previous(v1)" in actual
        and b"block previous(v4:u64)\n  ret(v4)" in actual
        and literal in delegated, "actual wrapper delegates complete original tag validation first")
    return dict(actual=base.identity(actual), delegated=base.identity(delegated), original=base.identity(old),
        complete_original_checker_inverse_exact=True, only_checker_name_changed=True,
        added_wrapper_family_guard_values=[0, 217, 220], tag=tag,
        runtime_compatibility_inferred_from_source=False)


def common_import(raw, module_name):
    start = raw.index(b"_spec=importlib.util.spec_from_file_location(")
    end = raw.index(b"_spec.loader.exec_module(common)", start) + len(b"_spec.loader.exec_module(common)")
    return raw[start:end], b"common=EXACT_COMMON  # installed from complete bound " + module_name.encode() + b" derivation"


def derive(repository, kind):
    original = Path(repository) / "tests/current_runtime_asstrided"
    raw = base.read(original / (kind + ".py"), PINS[kind + ".py"])
    edits = []
    if kind == "common":
        edits += [
            (("SOURCE = '" + ORIGINAL_SOURCE + "'").encode(), ("SOURCE = '" + image.SOURCE + "'").encode(), 1,
             "actual2662 whole source identity"),
            (("IMAGE = '" + ORIGINAL_IMAGE + "'").encode(), ("IMAGE = '" + image.IMAGE + "'").encode(), 1,
             "actual2662 whole ELF identity"),
            (b"dict(source_sha256=SOURCE,native_sha256=IMAGE,functions=800,units=15)",
             b"dict(source_sha256=ORIGINAL_SOURCE,native_sha256=ORIGINAL_IMAGE,functions=800,units=15)", 1,
             "retain the entire immutable original800 source manifest as a historical input"),
            (b"    current = module(repository/'tools/current_runtime/qualification.py',\n                     'asstrided16_current_admission', inputs)",
             b"    inputs.bind(repository/'tools/current_runtime/qualification.py')\n    current = EXACT_PROFILE", 1,
             "strict complete actual2662 paired-build admission"),
            (b"(current.SOURCE,current.IMAGE,current.FUNCTIONS,current.UNITS)==(SOURCE,IMAGE,800,15)",
             b"(current.SOURCE,current.IMAGE,current.FUNCTIONS,current.UNITS)==(SOURCE,IMAGE,2662,51)", 1,
             "actual2662 source and unit census"),
            (b"    raw = inputs.bind(build/'runtime.hepta', SOURCE)\n",
             b"    actual_raw = inputs.bind(build/'runtime.hepta', SOURCE)\n"
             b"    raw, successor_inverse = current.restore_800(actual_raw, inputs.bind)\n"
             b"    require(sha(raw)==ORIGINAL_SOURCE, 'entire historical800 byte inverse')\n", 1,
             "prove whole2662-to800 inverse before retaining every original historical source proof"),
            (b"and view_route['source_sha256'] == SOURCE", b"and view_route['source_sha256'] == ORIGINAL_SOURCE", 1,
             "the unchanged historical route proof explicitly concerns recovered800, not actual2662"),
            (b"    layout = []\n", b"    historical_functions = functions\n"
             b"    _, functions = EXACT_SPLIT_HIA(actual_raw, 2662)\n"
             b"    layout = []\n", 1,
             "original observer geometry checked against actual2662 bodies, never substituted old bodies"),
        ]
        start = raw.index(b"    tags = []\n")
        end = raw.index(b"    reference_pin = pins['references'][suite]", start)
        old = raw[start:end]
        new = (b"    tags = []\n"
            b"    for tag, bodies in pins['current_owner_tag_functions'].items():\n"
            b"        checked = {}\n"
            b"        for name,pin in bodies.items():\n"
            b"            checked[name] = EXACT_TAG(functions, historical_functions, name, pin, tag)\n"
            b"        tags.append(dict(tag=tag,functions=checked))\n")
        edits.append((old, new, 1, "whole actual state wrapper plus exact renamed original checker; other tag bodies unchanged"))
        edits += [
            (b"        functions=800,units=15,original_layout_functions=layout,current_tag_functions=tags,",
             b"        functions=2662,units=51,original_layout_functions=layout,current_tag_functions=tags,\n"
             b"        complete2662_original800_source_inverse=successor_inverse,\n"
             b"        historical_source_proofs_scope='complete recovered800 source; no actual2662 runtime compatibility inferred',",
             1, "separate actual geometry and whole inverse from all retained historical source proofs"),
        ]
        for key in ("predicate_source_inverse", "bf16_source_inverse", "half_mul_source_inverse",
                    "half_neg_source_inverse", "half_addsub_source_inverse", "wide_neg_source_inverse",
                    "half_div_source_inverse", "public_f64_arithmetic_source_inverse", "typed_relu_source_inverse",
                    "index_signbit_source_inverse", "public_f64_view_original_domain_route", "same_f64_arithmetic_source_inverse"):
            edits.append((("        " + key + "=").encode(), ("        historical800_" + key + "=").encode(), 1,
                          "label preserved complete historical800 source proof: " + key))
        allowed = {"admit"}
    elif kind in ("worker", "qualify"):
        old, new = common_import(raw, kind)
        edits.append((old, new, 1, "install the fully bound common admission before original driver definitions"))
        allowed = set()
        if kind == "qualify":
            edits += [
                (b"str(Path(report['source_directory'])/'worker.py')",
                 b"str(EXACT_ENTRY), '--admission-config', str(EXACT_CONFIG), '--stage', 'worker'", 1,
                 "exact supervised worker receipt includes explicit configuration"),
                (b"str(HERE/'worker.py')",
                 b"str(EXACT_ENTRY),'--admission-config',str(EXACT_CONFIG),'--stage','worker'", 1,
                 "route each unchanged original worker through explicit exact2662 admission"),
                (b"report['functions']==800 and report['units']==15",
                 b"report['functions']==2662 and report['units']==51", 1, "actual whole source and unit identity"),
                (b"        functions=800,units=15,required_suites=list(SUITES)",
                 b"        functions=2662,units=51,required_suites=list(SUITES)", 1, "report actual whole image census"),
                (b"'heptatorch.current800.asstrided16.v1'", b"'heptatorch.exact2662.asstrided16.v1'", 2,
                 "independent successor report schema; original finite numerical population unchanged"),
            ]
            allowed = {"read_execution", "qualify_asstrided16", "main"}
    else:
        raise ValueError("unknown original AsStrided producer")
    body, proof = base.edited(raw, edits, allowed_functions=allowed)
    proof.update(actual_source_sha256=image.SOURCE, actual_native_sha256=image.IMAGE,
        all_original16_cases_expectations_comparisons_and_denominators_unchanged=True,
        native_getter_requests_unchanged=True, previous_PASS_transferred=False)
    if kind == "worker":
        base.need(base.function_span(raw, "main") == base.function_span(body, "main"),
                  "entire original native worker main byte-identical")
        proof["every_original_function_and_class_byte_identical"] = True
    if kind == "qualify":
        for name in ("check_source_inverses", "inspect_frame_pairs", "inspect_owner_archives", "read_suite", "observed_execution"):
            base.need(base.function_span(raw, name) == base.function_span(body, name),
                      "entire original numerical/Owner/frame comparison unchanged: " + name)
        proof["all_original_numeric_owner_frame_and_source_inverse_readers_byte_identical"] = True
    return body, proof


def planned(repository):
    result = {}
    body, proof = image.derive()
    result["exact2662-derived-profile.py"] = body
    result["exact2662-profile-inverse.json"] = image.json_bytes(proof)
    for kind in ("common", "worker", "qualify"):
        body, proof = derive(repository, kind)
        result["asstrided16/" + kind + ".py"] = body
        result["asstrided16/" + kind + "-inverse.json"] = image.json_bytes(proof)
    result["asstrided16/sources.json"] = base.read(
        Path(repository) / "tests/current_runtime_asstrided/sources.json", PINS["sources.json"])
    return result


def install(config_path):
    admission = image.install(config_path)
    profile = admission.Profile(config_path)
    config = profile.config
    raws = planned(profile.repository)
    paths = {}
    for name, raw in raws.items():
        pin = config["executed_derivations"][name]
        path = Path(pin["path"]).resolve(strict=True)
        base.need(path == Path(config["derivations_directory"]).resolve(strict=True) / name
            and base.identity(raw) == {k: pin[k] for k in ("bytes", "sha256")}
            and base.read(path, pin["sha256"]) == raw
            and config["producers"][str(path)] == base.identity(raw), "whole regenerated original16 admission source")
        profile.retain(name, raw)
        paths[name] = path
    common = base.module(raws["asstrided16/common.py"], paths["asstrided16/common.py"],
        "exact2662_asstrided16_common", dict(EXACT_PROFILE=profile, ORIGINAL_SOURCE=ORIGINAL_SOURCE,
            ORIGINAL_IMAGE=ORIGINAL_IMAGE, EXACT_SPLIT_HIA=base.split_hia, EXACT_TAG=actual_tag))
    worker = base.module(raws["asstrided16/worker.py"], paths["asstrided16/worker.py"],
        "exact2662_asstrided16_original_worker", dict(EXACT_COMMON=common))
    qualifier = base.module(raws["asstrided16/qualify.py"], paths["asstrided16/qualify.py"],
        "exact2662_asstrided16_original_qualifier", dict(EXACT_COMMON=common,
            EXACT_ENTRY=Path(__file__).resolve(), EXACT_CONFIG=profile.config_path))
    return admission, profile, common, worker, qualifier


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--admission-config", type=Path, required=True)
    parser.add_argument("--stage", choices=("qualify", "worker"), required=True)
    args, rest = parser.parse_known_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
              "all original assertions enabled in isolated Python")
    admission, profile, common, worker, qualifier = install(args.admission_config)
    inputs = common.Inputs()
    profile.admit_build(profile.build_directory, inputs.bind)
    chosen = qualifier if args.stage == "qualify" else worker
    sys.argv = [str(chosen.__file__)] + rest
    code = chosen.main()
    inputs.recheck()
    return code


if __name__ == "__main__":
    raise SystemExit(main())
