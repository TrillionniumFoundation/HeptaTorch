#!/usr/bin/env python3
"""Bind real Integral01 build files without executing or admitting a Tensor.

This creates only an actual file binding. replay_integral24 performs the entire
separate build/source/objects/process/EOF admission before any native child.
"""
import argparse
import json
from pathlib import Path
import sys
import traceback

from admit_reference24 import file_bytes, require
from replay_integral24 import admit_integral_package, unchanged_inputs, write_json

def main():
    require(not sys.flags.optimize, "assertions-enabled")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--parent-native-package", type=Path, required=True)
    parser.add_argument("--package-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root, candidate, output = Path(__file__).resolve().parent, args.candidate.resolve(), args.output.resolve()
    require(all(not output.is_relative_to(p) for p in
                (root, candidate, args.parent_native_package.resolve())), "independent-binding-output")
    output.mkdir(parents=True, exist_ok=False)
    inputs, code = {}, 1
    result = {"schema":"heptatorch.sum-integral.native24-file-binding-receipt.v1",
        "status":"FAIL", "native_executed":False, "Torch_executed":False,
        "compiler_executed":False, "full_build_admission_executed":False,
        "runtime_qualified":False, "schema_closure":False, "full_project_status":"HOLD"}
    try:
        admit_integral_package(root,args.package_sha256,args.parent_native_package.resolve(),inputs)
        template = json.loads(inputs[str((root/"actual-build-binding-template.json").resolve())]["raw"])
        require(template["status"]=="PENDING", "immutable-original-placeholder")
        binding = dict(template)
        products = {"build_report":"build.json", "runtime":"runtime.hepta",
                    "binary":"tensor-sum-integral-session"}
        product_bytes = {}
        for key,name in products.items():
            raw,record = file_bytes(candidate/name, inputs=inputs)
            wanted = template[key]
            require(record["mode"]==wanted["mode"] and
                    (wanted["sha256"] is None or record["sha256"]==wanted["sha256"]) and
                    (wanted["bytes"] is None or record["bytes"]==wanted["bytes"]),
                    "actual-product-agrees-with-fixed-partial-pin", key=key)
            binding[key] = record
            product_bytes[key] = raw
        fixed_bytes = {}
        for key,pin in binding.items():
            if key in products or not isinstance(pin,dict) or "path" not in pin:
                continue
            raw,record = file_bytes(pin["path"],pin["sha256"],inputs)
            require(record==pin,"entire-fixed-original-input-pin",key=key)
            fixed_bytes[key] = raw
        build = json.loads(product_bytes["build_report"])
        manifest = json.loads(fixed_bytes["emission_manifest"])
        require(build["schema"]==template["profile"]["build_schema"] and
                build["source_revision"]=="01" and build["status"]=="PASS_NATIVE_BUILD_ONLY" and
                build["source_sha256"]==binding["runtime"]["sha256"] and
                build["native_sha256"]==binding["binary"]["sha256"] and
                build["native_bytes"]==binding["binary"]["bytes"] and
                build["emission_manifest_sha256"]==binding["emission_manifest"]["sha256"] and
                build["all_inputs_unchanged"] is True and build["objects_reused"] is False and
                build["result_executable_executed"] is False, "actual-build-file-consistency")
        require(product_bytes["binary"].startswith(b"\x7fELF") and
                binding["binary"]["sha256"] != template["parent_binary"]["sha256"],
                "actual-new-integral-image")
        require(build["functions"]==699 and build["blocks"]==9300 and build["instructions"]==33297 and
                build["units_compiled"]==len(build["units"])==14 and len(build["processes"])==15,
                "actual699-14-products")
        for output_name,manifest_name in (
                ("source_package_admission","source_package"),
                ("integral_transition_admission","integral_transition"),
                ("emission_auxiliary_admission","emission_auxiliary_admission"),
                ("emission_inventory_admission","emission_inventory_admission")):
            require(build[output_name]==manifest[manifest_name],"original-four-admission-objects",name=output_name)
        binding["status"]="ACTUAL_BUILD_BOUND"
        path=output/"actual-build-binding.json"
        write_json(path,binding)
        raw,record=file_bytes(path,inputs=inputs)
        result.update(status="PASS_ACTUAL_FILES_BOUND_ONLY",binding=record,
            source_sha256=binding["runtime"]["sha256"],native_sha256=binding["binary"]["sha256"],
            build_sha256=binding["build_report"]["sha256"],functions=699,units=14,
            complete_build_admission_required_before_native=True)
        code=0
    except BaseException as failure:
        result["error"]={"type":type(failure).__name__,"message":str(failure),
                         "traceback":traceback.format_exc()}
    finally:
        errors=unchanged_inputs(inputs)
        result["checked_inputs"]={name:entry["record"] for name,entry in inputs.items()}
        result["input_recheck_errors"]=errors
        result["all_inputs_unchanged"]=not errors
        if errors:
            result["status"],code="FAIL",1
        write_json(output/"report.json",result)
    return code

if __name__=="__main__":
    raise SystemExit(main())
