#!/usr/bin/env python3
"""Check every paired producer byte, whole-source inverse and sealed kernel before native work."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_path = HERE / "common.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "88a50503bdc7c8e224d932347b695557f57d982c33a0c9d02e83205903ba7777":
    raise AssertionError("complete source checker common helper")
_spec = importlib.util.spec_from_file_location("leaf_source_check_common", _path)
common = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), common.__dict__)
need, identity = common.need, common.identity
PINS = {
    "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py": {
        "bytes": 6372,
        "sha256": "ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py": {
        "bytes": 18770,
        "sha256": "6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta": {
        "bytes": 23515,
        "sha256": "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
    },
    "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta": {
        "bytes": 19708,
        "sha256": "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
    },
    "tools/current_runtime/linker_input32_v1/portable.py": {
        "bytes": 18771,
        "sha256": "ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"
    },
    "tools/current_runtime/linker_image16_v1/portable.py": {
        "bytes": 3844,
        "sha256": "2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d"
    },
    "tools/current_runtime/linker_image16_v1/native-lock.json": {
        "bytes": 1029,
        "sha256": "90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"
    },
    "tools/stack_budget/inspect_stack.py": {
        "bytes": 4962,
        "sha256": "71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/compose.py": {
        "bytes": 10773,
        "sha256": "cb35defe0d2926719255deb0699402a3430ca64e59219c03e0358da5cf600f95"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/source-edits.json": {
        "bytes": 28465,
        "sha256": "428851e9c096d15551438f1003a7fb83f5d92b7f77d7cf9dd5d30fcefa62452c"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/leaf_enable.hepta": {
        "bytes": 1590,
        "sha256": "d276b12b6394866333f1031572d235fadabfab341c527f916f9623e09fe7f4cb"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/build.py": {
        "bytes": 18237,
        "sha256": "0802d0b58b2e85844a570bd727c8cb3900f32bc4e58c203f1994be5cc9ed154a"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/build-edits.json": {
        "bytes": 75206,
        "sha256": "4e4e891345906c6c57a7ddc039a9ae619b29244d8278b6fb0d3b984b2c196253"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/archive.py": {
        "bytes": 5133,
        "sha256": "9bd9faab21d0c67062ed59de76f45372e766ac46f7c0e7e03817836afcd1c06b"
    },
    "tools/current_runtime/public_leaf_canonical_handle_v1/archive-edits.json": {
        "bytes": 7889,
        "sha256": "2fe638e810ff57471aeecb7803b661d079a23b314b10c38d47ea5d2fb5181bbc"
    },
    "tests/public_leaf_canonical_handle_v1/common.py": {
        "bytes": 6961,
        "sha256": "88a50503bdc7c8e224d932347b695557f57d982c33a0c9d02e83205903ba7777"
    },
    "tests/public_leaf_canonical_handle_v1/cases.py": {
        "bytes": 15756,
        "sha256": "94328eeea291cfc8288dc902eb32f946af41a32b06ee10cc4f8cbbb75af46e1a"
    },
    "tests/public_leaf_canonical_handle_v1/admission.py": {
        "bytes": 21402,
        "sha256": "3279294f6c4dc2f0850ffc8b6ac4053f2afe30df73fa234638eb9faaef735af7"
    },
    "tests/public_leaf_canonical_handle_v1/native.py": {
        "bytes": 11236,
        "sha256": "cb34bfb4b6eab3fef2211875cfb6efab786552c5e05a31790eebfafefeb9fc05"
    },
    "tests/public_leaf_canonical_handle_v1/replay.py": {
        "bytes": 14717,
        "sha256": "40be96dc740b5a3b029d8d81ef00b21c632b9306e81c47d9819a71f8abbecf0e"
    },
    "tests/public_leaf_canonical_handle_v1/helper-edits.json": {
        "bytes": 35485,
        "sha256": "b91f66d74a439323ea8a0644e1c71cbff5b18a8ab418de82cbcbf74307f13c91"
    },
    "tests/differentiable_view_native_review/protocol.py": {
        "bytes": 4215,
        "sha256": "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
    },
    "tests/differentiable_view_native_review/owner_client.py": {
        "bytes": 9780,
        "sha256": "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
    },
    "tests/rankn_views/owner_cas.py": {
        "bytes": 3583,
        "sha256": "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b"
    },
    "tests/rankn_clone_fill_v1/physical.py": {
        "bytes": 2360,
        "sha256": "b94d0c9eedabe175795365d49a72ec51631e19335009d40da3a055ea262652d4"
    },
    "tests/rankn_views/observer.py": {
        "bytes": 13429,
        "sha256": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881"
    },
    "tests/rankn_tensor/observer.py": {
        "bytes": 6156,
        "sha256": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547"
    },
    "tools/current_runtime/f32_factory_mode_transport_v1/build.py": {
        "bytes": 18269,
        "sha256": "0456ddba2cc56aaef71527f5fd422372520fa83137fd465b44e24bf426cbfd7a"
    },
    "tools/current_runtime/f32_factory_explicit_modes_v1/archive.py": {
        "bytes": 5023,
        "sha256": "4f9385afd5254cc2bea60f23752b450a937f4d1736e94a30d7f8c33bda8fd9a5"
    },
    ".github/workflows/hia-f32-factory-mode-transport.yml": {
        "bytes": 17527,
        "sha256": "b21e7416b5cb9c91ae03f3b607c00f1bdc183f5cd7111e49e7a915f780393620"
    },
    "reports/f32_factory_explicit_modes_v1/original2440.hepta": {
        "bytes": 7567571,
        "sha256": "c335cab06305999c256f3dc69bb75bcdb61d8e4cceaf84765aa754a4e7f7fc9e"
    },
    "reports/public_leaf_canonical_handle_v1/candidate2440.hepta": {
        "bytes": 7567779,
        "sha256": "56eb22d233e4d5da359a7fc218612d0d2d5c78284f4026f5c62b6185897c497e"
    },
    "tests/typed_triangle_initial_page_v1/native.py": {
        "bytes": 11399,
        "sha256": "ae27451387ec7c0cb5741a83e06b787ca57e1381fdeba3ce3a59dc1fe7bbda54"
    },
    "tests/rankn_triangle_autograd_v1/replay.py": {
        "bytes": 12558,
        "sha256": "8eced79baaec0f4c015d25d5d23446d8322d1ca89147117a75c90e2e96888945"
    }
}
TOOL = ROOT / "tools/current_runtime/public_leaf_canonical_handle_v1"
WORKFLOW = ".github/workflows/hia-public-leaf-canonical-handle.yml"


def definition(raw,name):
    tree = ast.parse(raw)
    found = [node for node in ast.walk(tree) if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))
             and node.name == name]
    need(len(found) == 1, "one complete named function across every actual AST container")
    node = found[0]
    return b"".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])


def file_inverse(inputs,composer,ledger_path,expected_schema):
    ledger_raw = inputs.read(ledger_path)
    ledger = json.loads(ledger_raw)
    need(ledger["schema"] == expected_schema, "explicit complete inverse schema")
    original = inputs.read(ROOT / ledger["original_path"])
    current = inputs.read(ROOT / ledger["current_path"])
    need(ledger["original_text"].encode() == original
         and identity(original) == ledger["original"] and identity(current) == ledger["derived"],
         "entire physical original and current file identities")
    result,journal = composer.rewrite(original,ledger["edits"])
    need(result == current, "complete physical file forward and both whole inverses")
    return dict(original_path=ledger["original_path"],current_path=ledger["current_path"],
        original=identity(original),current=identity(current),ledger=identity(ledger_raw),
        edits=len(journal),complete_forward=True,complete_position_inverse=True,complete_global_inverse=True)


def check():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12),
         "fixed isolated CPython3.12 source-check invocation")
    inputs = common.Inputs()
    raw_files = {}
    for path,fact in PINS.items():
        raw_files[path] = inputs.read(ROOT / path,fact)
    own = Path(__file__).resolve()
    raw_files[own.relative_to(ROOT).as_posix()] = inputs.read(own)
    for path,raw in raw_files.items():
        if path.endswith(".py"):
            ast.parse(raw,filename=path)
            compile(raw,path,"exec",dont_inherit=True,optimize=0)
    composer = common.load(TOOL / "compose.py","leaf_preflight_complete_constructor",
                          PINS["tools/current_runtime/public_leaf_canonical_handle_v1/compose.py"])
    source = raw_files["reports/f32_factory_explicit_modes_v1/original2440.hepta"]
    candidate,source_proof = composer.compose(source,"2440")
    need(candidate == raw_files["reports/public_leaf_canonical_handle_v1/candidate2440.hepta"],
         "entire actual2440 candidate derives from exact sealed original")
    inverses = {}
    for name,schema in (
        ("build","heptatorch.public-leaf-canonical-handle.cold-builder-source-inverse.v1"),
        ("archive","heptatorch.public-leaf-canonical-handle.archive-source-inverse.v1"),
        ("workflow","heptatorch.public-leaf-canonical-handle.paired-workflow-source-inverse.v1"),
    ):
        inverses[name] = file_inverse(inputs,composer,TOOL / (name + "-edits.json"),schema)
    need(inverses["build"]["current_path"] == "tools/current_runtime/public_leaf_canonical_handle_v1/build.py"
         and inverses["archive"]["current_path"] == "tools/current_runtime/public_leaf_canonical_handle_v1/archive.py"
         and inverses["workflow"]["current_path"] == WORKFLOW, "whole expected physical derivation targets")
    builder_ledger = inputs.json(TOOL / "build-edits.json")
    for name,fact in builder_ledger["complete_preserved_helpers"].items():
        old = definition(raw_files[builder_ledger["original_path"]],name)
        current = definition(raw_files[builder_ledger["current_path"]],name)
        need(old == current and identity(current) == fact, "entire original cold process/input/helper body")

    helper_path = HERE / "helper-edits.json"
    helper_raw = inputs.read(helper_path)
    helpers = json.loads(helper_raw)
    need(helpers["schema"] == "heptatorch.public-leaf-canonical-handle.paired-helper-source-inverses.v1",
         "explicit whole original process and replay helper derivations")
    for path,fact in helpers["original_modules"].items():
        raw = inputs.read(ROOT / path)
        need(raw == fact["original_text"].encode() and identity(raw) == {key:fact[key] for key in ("bytes","sha256")},
             "complete original helper module identity")
    for path,fact in helpers["authored_current_modules"].items():
        inputs.read(ROOT / path,fact)
    helper_facts = []
    for row in helpers["helpers"]:
        original = definition(inputs.read(ROOT / row["original_path"]),row["name"])
        current = definition(inputs.read(ROOT / row["current_path"]),row["name"])
        need(original == row["original_body"].encode() and current == row["derived_body"].encode()
             and identity(original) == row["original"] and identity(current) == row["derived"],
             "complete original and current actual function definitions")
        result,journal = composer.rewrite(original,row["edits"])
        need(result == current, "whole physical helper forward and position/global inverse")
        helper_facts.append(dict(name=row["name"],original=row["original"],current=row["derived"],
            edits=len(journal),complete_forward=True,complete_position_inverse=True,complete_global_inverse=True))
    sources = common.source_inventory()
    for path,fact in sources.items():
        inputs.read(ROOT / path,fact)
    complete = inputs.finish()
    pins = {str(Path(path).relative_to(ROOT)): {key:fact[key] for key in ("bytes","sha256")}
            for path,fact in complete.items()}
    return dict(schema="heptatorch.public-leaf-canonical-handle.paired-source-preflight.v1",
        status="PASS_COMPLETE_PAIRED_SOURCE_PREFLIGHT",sources=sources,pins=pins,
        whole_file_inverses=inverses,whole_function_inverses=helper_facts,
        complete_source_constructor=source_proof,Python_syntax_compiled=True,
        native_executed=False,Torch_executed=False,runtime_qualified=False,public_qualification="HOLD")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh canonical source-preflight output")
    report = check()
    output.parent.mkdir(parents=True,exist_ok=True)
    snapshots = output.parent / "source-preflight-files"
    snapshots.mkdir(exist_ok=False)
    copies = {}
    for relative,fact in report["pins"].items():
        raw = common.Inputs().read(ROOT / relative,fact)
        name = fact["sha256"] + ".bin"
        target = snapshots / name
        if target.exists():
            need(target.read_bytes() == raw, "same entire duplicate source snapshot")
        else:
            target.write_bytes(raw)
            target.chmod(0o400)
        need(common.Inputs().read(target,fact) == raw, "complete source admission snapshot")
        copies[relative] = dict(**fact,snapshot="source-preflight-files/" + name)
    report["complete_pins"] = copies
    need(common.source_inventory() == report["sources"], "all complete producer sources unchanged")
    common.write_json(output,report)
    print(common.canonical(dict(status=report["status"],complete_pins=len(copies),
        source_sha256=report["complete_source_constructor"]["source_sha256"],
        runtime_qualified=False,public_qualification="HOLD")))


if __name__ == "__main__":
    main()
