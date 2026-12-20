#!/usr/bin/env python3
"""Compile all new sources and bind exact current native interfaces without execution."""
import argparse
import ast
import importlib.util
from pathlib import Path
import re
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def helper():
    path = HERE / "common.py"
    spec = importlib.util.spec_from_file_location("public_tensor_source_support", path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def check(args):
    c = helper()
    c.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "source checks run in isolated unoptimized CPython")
    contract, inputs = c.sources()
    frontend = args.dtype_frontend.resolve(strict=True)
    native = args.native_producer.resolve(strict=True)
    compiled = []
    for name, expected in contract["production_files"].items():
        raw, fact = c.whole(ROOT / name, expected)
        if name.endswith(".py"):
            ast.parse(raw, filename=str(ROOT / name))
            compile(raw, str(ROOT / name), "exec", dont_inherit=True, optimize=0)
            compiled.append(name)
        elif name.endswith(".json"):
            c.decode(raw)
    original = []
    for name, expected in contract["complete_original_dtype_files"].items():
        raw, fact = c.whole(frontend / name, expected)
        inputs[str(frontend / name)] = fact
        original.append(fact)
    abi = c.decode(c.whole(ROOT / "tools/public_tensor_main3908_frontend_v1/current-ABI.json")[0])
    c.need(abi["source"] == contract["source"] and abi["Owner"] == contract["Owner"],
           "selected complete native interface identity")
    modules = {}
    for item in abi["complete_module_origins"]:
        raw, fact = c.whole(native / item["path"], {key: item[key] for key in ("bytes", "sha256")})
        modules[item["path"]] = raw
        inputs[fact["path"]] = fact
    selected = []
    for item in abi["complete_selected_functions"]:
        raw = modules[item["module"]]
        body = item["body"].encode("ascii")
        c.need(raw[item["offset"]:item["offset"] + len(body)] == body
               and c.identity(body) == {key: item[key] for key in ("bytes", "sha256")}
               and body.startswith(("fn " + item["name"] + "(").encode())
               and body.endswith(b"end\n"), "complete current source body/offset/identity: " + item["name"])
        calls = list(dict.fromkeys(re.findall(rb'\{"function":"([A-Za-z0-9_]+)"\}', body)))
        c.need([value.decode("ascii") for value in calls] == item["callees"],
               "complete selected direct-call sequence")
        selected.append(dict(name=item["name"], identity=c.identity(body), module=item["module"],
                             direct_callees=item["callees"]))
    owner = abi["complete_support_module"].encode("ascii")
    c.need(c.identity(owner) == contract["Owner"]
           and owner in modules.values()
           and len(re.findall(rb"^fn [^\n]+ external\(\)\n", owner, re.M)) == 21,
           "the complete unchanged 21-import current Owner")
    c.need(b"fn step(s0:readbuf,o0:mutbuf,st0:buffer,e0:readbuf) -> (buffer,u32)" in owner
           and b"fn close(state:buffer) -> ()" in owner
           and b"owner.drop(state)" in owner, "actual four-argument Owner ABI and final owner.drop")
    package = ROOT / "tools/public_tensor_main3908_frontend_v1/package"
    for name, expected in contract["installed_package"].items():
        c.whole(package / name, expected)
    spec = c.decode(c.whole(package / "heptatorch/profiles/tensor_f32_main3908_v1.json")[0])
    c.need(spec["source"] == contract["source"] and spec["native"] == contract["native"]
           and spec["Owner"] == contract["Owner"] and len(spec["helper_sources"]) == 9
           and set(spec["helper_sources"]) == {"current", "catalog", "client", "protocol", "journal",
               "relocation_reader", "relocation_common", "native_contract", "source_plan"}
           and spec["helper_sources"]["journal"]["identity"] == contract["request_journal"]["source"],
           "fixed public CLI and all complete relocation reader dependencies")
    public_root = package / "heptatorch"
    cli_item = spec["helper_sources"]["current"]
    cli = c.module(public_root / cli_item["path"],
        "public_tensor3908_bundled_current_cli", cli_item["identity"])
    catalogue = cli.catalog()
    selected_profile = catalogue["profiles"]["main3908"]
    c.need(selected_profile["source"] == contract["source"]
           and selected_profile["native"] == contract["native"]
           and selected_profile["functions"] == 3908
           and selected_profile["units"] == 64
           and selected_profile["relocation_expectation"] == dict(
               all_source_calls=43583, external_calls=32732, strict_limit=32768),
           "bundled original public3908 catalogue and exact relocation scope")
    reader_item = spec["helper_sources"]["relocation_reader"]
    reader = c.module(public_root / reader_item["path"],
        "public_tensor3908_bundled_relocation_reader", reader_item["identity"])
    c.need(reader.common.SOURCE == contract["source"]
           and reader.GLOBAL_LIMIT == 32768
           and reader.EXPECTED_ALL_CALLS == 43583
           and reader.EXPECTED_EXTERNAL_CALLS == 32732,
           "complete relocation reader resolves its exact bundled common module")
    native_contract = c.decode(c.whole(
        public_root / spec["helper_sources"]["native_contract"]["path"],
        spec["helper_sources"]["native_contract"]["identity"])[0])
    source_plan = c.decode(c.whole(
        public_root / spec["helper_sources"]["source_plan"]["path"],
        spec["helper_sources"]["source_plan"]["identity"])[0])
    c.need(native_contract["candidate"] == contract["source"]
           and native_contract["repository_inputs"][native_contract["source_plan_path"]]
               == spec["helper_sources"]["source_plan"]["identity"]
           and source_plan["source"] == contract["source"]
           and source_plan["units_planned"] == 64
           and source_plan["predicted_external_call_sites"] == 32732
           and source_plan["total_call_sites"] == 43583,
           "complete bundled native contract and source plan agree")
    api = c.whole(package / "heptatorch/tensors.py")[0]
    tree = ast.parse(api)
    imports = [alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names]
    c.need(not any(name.split(".")[0] in ("numpy", "torch") for name in imports),
           "production uses no substitute numerical package")
    c.need(b"current.verify_completed(SimpleNamespace(profile=selected, output=build," in api
           and b'repository=_HERE / "_tensor_sources")' in api
           and b'self._proof["actual_ELF_relocation_rows_per_cold"] == 32732' in api
           and b"self._wire.Session(self._executable" in api
           and b"self._session.finish()" in api
           and b"_values.load_dtype(dtype_runtime" in api
           and b"(13, value._handle, 0)" in api
           and b"(2, 1, left._handle, right._handle)" in api
           and b"(41, handle)" in api and b"(39, value._handle, start, amount)" in api,
           "complete actual runtime/dtype/command/close interfaces")
    functions = {node.name: node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    c.need(set(("Tensor", "Runtime", "tensor", "NativeError")) <= set(functions),
           "normal package public objects")
    fixture = c.decode(c.whole(HERE / "fixtures.json")[0])
    c.need(len(fixture["cases"]) == 8 and len(fixture["host_rejections"]) == 11
           and fixture["refusal"]["expected_status"] == 2
           and fixture["cases"][-1]["shape"] == [131073],
           "finite fixture includes ranks, empty tensors and the original read chunk boundary")
    c.recheck(inputs)
    result = dict(schema="heptatorch.public.tensor-source-admission.v1",
        status="PASS_PUBLIC_TENSOR_SOURCE_AND_CURRENT_NATIVE_ABI_ONLY",
        complete_compiled_python=compiled, complete_original_dtype_files=original,
        complete_current_selected_interfaces=selected, complete_inputs=inputs,
        source=contract["source"], native=contract["native"], Owner=contract["Owner"],
        complete_current_native_closure_reproved_here=False,
        Python_source_compiled_only=True, HIA_executed=False, native_executed=False,
        public_Tensor_API_executed=False, full_frontend_qualified=False,
        canonical_default_changed=False, global_coverage_counts_changed=False)
    c.dump(args.output, result)
    print(result["status"], flush=True)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("dtype-frontend", "native-producer", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    try:
        return check(args)
    except BaseException:
        helper().dump(args.output, dict(status="FAIL_PUBLIC_TENSOR_SOURCE_ADMISSION",
            traceback=traceback.format_exc(), native_executed=False, public_Tensor_API_executed=False))
        raise


if __name__ == "__main__":
    main()
