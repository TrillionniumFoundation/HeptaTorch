#!/usr/bin/env python3
"""Explicit workspace execution of original76 with independently measured resources.

The complete previous temporary-directory supervisor is retained and inverted.
This wrapper changes filesystem accounting, selected paths and resource policy;
the frozen original76 numerical, reference and captured-Owner programs do not
change. Planning never starts native code, and execution never waits for space.
"""
import argparse
import difflib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE / "resource_tmp_v1.py"
ORIGINAL_SHA = "374ea2d47fd62bfa1674d0e7c3a8419306803b37189ca667513b2f3079eb3f0e"
UTILITY = HERE.with_name("triangle_integrated_original35_v1") / "admission.py"
UTILITY_SHA = "cd89a6cc3625baddc53eea95365870910641fedfec2a8430feb84cc7bdbd573a"
FROZEN = {
    "README.md": "00ab569735910b233066866fc9e44ec22f257fabc220fdd122c534f608234797",
    "binding.py": "15961f75d80bb1f0f63372e3f08514ce473aa8661b54d45c40d4f7e4349cd61f",
    "check.py": "413bee884e5abacd84cdf8de3ef44f702ff8109c27057c412909d68b13c00315",
    "derive.py": "5b9d27958edcfaec7cc337d28fd06fc03c00611c28c8c2e3cf760c0abe16779e",
    "entry.py": "4a07429d8b924a6298877d3542a92954290582696b3f739fdcaf6841615f8920",
    "run.py": "57cd720bbd1c4f390ff41362c32acc1f4095d2a6d68dacc08ac7c88b749a5958",
    "source-proof.json": "5193bcc9427a106de7c6bd6add045800f7cb8012aaa8b5e2ca3dafa3c013be5f",
}
_spec = importlib.util.spec_from_file_location("original76_workspace_resource_inverse_utility", UTILITY)
utility = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(utility)
utility.read(UTILITY, UTILITY_SHA)


def derive():
    raw = utility.read(ORIGINAL, ORIGINAL_SHA)
    current, edits = raw, []

    def edit(before, after, reason, count=1):
        nonlocal current
        utility.need(current.count(before) == count and after not in current,
                     "one exact resource-only supervisor edit: " + reason)
        edits.append((before, after, count, reason))
        current = current.replace(before, after, count)

    edit(b"ROOT = Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch')",
         b"ROOT = SELECTED_REPOSITORY", "the explicitly selected immutable original76 repository")
    edit(b"APPLICATION = Path('/tmp/HeptaTorch-extensions2537-cli-build-v1')",
         b"APPLICATION = SELECTED_BUILD_DIRECTORY", "the existing selected complete2537 build")
    edit(b"HERE = Path(__file__).resolve().parent", b"HERE = SELECTED_CONTROL_DIRECTORY",
         "separate complete execution and supervisor records on the selected output filesystem")
    edit(b"TMP_FLOOR = 1_600_000_000", b"OUTPUT_FLOOR = 1_600_000_000",
         "measure the startup floor on the filesystem receiving original76 outputs")
    edit(b"GLOBAL_TMP_FLOOR = 700 * 1024 * 1024", b"GLOBAL_FREE_FLOOR = 700 * 1024 * 1024",
         "independent700MiB reserves on both workspace output and tmp filesystems")
    edit(b"MEMORY_FLOOR = 2_000_000_000", b"MEMORY_FLOOR = 3_000_000_000",
         "explicit3GB start headroom for the preserved1.31GB eager original input custody")
    old_resources = utility.function_span(raw, "resources")
    new_resources = old_resources.replace(
        b"fs = os.statvfs('/tmp')", b"fs = os.statvfs(SELECTED_OUTPUT_PARENT)\n    tmp_fs = os.statvfs('/tmp')", 1)
    new_resources = new_resources.replace(
        b"for root in Path('/tmp').glob('HeptaTorch-legacy2537-original76-*'):",
        b"roots = [*Path('/tmp').glob('HeptaTorch-legacy2537-original76-*'),\n"
        b"             *SELECTED_OUTPUT_PARENT.glob('legacy2537-original76-*')]\n"
        b"    for root in roots:", 1)
    new_resources = new_resources.replace(
        b"return dict(tmp_free_bytes=fs.f_bavail*fs.f_frsize, mem_available_bytes=available,",
        b"return dict(output_filesystem=str(SELECTED_OUTPUT_PARENT),\n"
        b"                output_free_bytes=fs.f_bavail*fs.f_frsize,\n"
        b"                tmp_free_bytes=tmp_fs.f_bavail*tmp_fs.f_frsize, mem_available_bytes=available,", 1)
    edit(old_resources, new_resources,
         "measure actual output space independently and count every owned new or retained planning artifact")
    old_guard = utility.function_span(raw, "guard")
    new_guard = old_guard.replace(
        b"if row['tmp_free_bytes'] < (TMP_FLOOR if initial else GLOBAL_TMP_FLOOR):\n"
        b"        return 'TMP_FREE_BELOW_1_6GB_BEFORE_START' if initial else 'GLOBAL_TMP_FREE_BELOW_700MIB'",
        b"if row['output_free_bytes'] < (OUTPUT_FLOOR if initial else GLOBAL_FREE_FLOOR):\n"
        b"        return 'OUTPUT_FREE_BELOW_1_6GB_BEFORE_START' if initial else 'OUTPUT_FREE_BELOW_700MIB'\n"
        b"    if row['tmp_free_bytes'] < GLOBAL_FREE_FLOOR:\n"
        b"        return 'INDEPENDENT_TMP_FREE_BELOW_700MIB'", 1)
    new_guard = new_guard.replace(b"MEMAVAILABLE_BELOW_2GB_BEFORE_START",
                                  b"MEMAVAILABLE_BELOW_3GB_BEFORE_START", 1)
    edit(old_guard, new_guard, "all startup and continuous original resource limits with separate filesystems")
    edit(b"output.parent != Path('/tmp') or not output.name.startswith('HeptaTorch-legacy2537-original76-')",
         b"output.parent != SELECTED_OUTPUT_PARENT or not output.name.startswith('legacy2537-original76-')",
         "only the fresh explicitly selected workspace output root")
    edit(b"Fresh owned /tmp output required", b"Fresh owned workspace output required",
         "the actual output-location diagnostic")
    edit(b"heptatorch.legacy2537.original76-resource-supervisor.v3",
         b"heptatorch.legacy2537.original76-workspace-resource-supervisor.v1",
         "a separate resource report without changing numerical result schemas")
    edit(b"required_tmp_free_bytes=TMP_FLOOR,global_minimum_tmp_free_bytes=GLOBAL_TMP_FLOOR,",
         b"required_output_free_bytes=OUTPUT_FLOOR,\n"
         b"                global_minimum_output_free_bytes=GLOBAL_FREE_FLOOR,\n"
         b"                independent_tmp_minimum_free_bytes=GLOBAL_FREE_FLOOR,",
         "record both actual filesystem guards")
    edit(b'output_accounting_prefix="HeptaTorch-legacy2537-original76-",',
         b'output_accounting_prefixes=["/tmp/HeptaTorch-legacy2537-original76-*",\n'
         b'                    str(SELECTED_OUTPUT_PARENT / "legacy2537-original76-*")],\n'
         b'                complete_resource_wrapper_binding=RESOURCE_WRAPPER_BINDING,',
         "bind this complete resource-only derivation and both cumulative output populations")
    edit(b"minima=dict(tmp_free_bytes=before['tmp_free_bytes'],mem_available_bytes=before['mem_available_bytes'])",
         b"minima=dict(output_free_bytes=before['output_free_bytes'],\n"
         b"                tmp_free_bytes=before['tmp_free_bytes'],mem_available_bytes=before['mem_available_bytes'])",
         "retain measured output-space, independenttmp and memory minima")
    body, proof = utility.edited(raw, edits, allowed_functions={"resources", "guard", "main"})
    utility.need(body == current, "complete resource body is exactly the declared changes")
    proof.update(schema="heptatorch.original76.workspace-resource-whole-inverse.v1",
        original_path=str(ORIGINAL), complete_original_supervisor_recovered=True,
        original76_numerical_reference_owner_and_pure_predicates_modified=False,
        original76_child_argv_group_and_result_predicates_modified=False,
        original_eager_byte_custody_and_full_native_input_copies_retained=True,
        maximum_cumulative_output_bytes=512 * (1 << 20), early_stop_bytes=480 * (1 << 20),
        startup_output_free_bytes=1600000000, minimum_tmp_free_bytes=700 * (1 << 20),
        minimum_running_output_free_bytes=700 * (1 << 20), startup_memavailable_bytes=3000000000,
        runtime_memavailable_floor_bytes=512 * (1 << 20), automatic_wait_or_start=False)
    return body, proof


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("repository", "build-report", "output", "control-directory"):
        parser.add_argument("--" + name, type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plan", action="store_true")
    mode.add_argument("--execute", action="store_true")
    args = parser.parse_args()
    utility.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 "isolated unoptimized resource control without site or bytecode writes")
    repository = args.repository.resolve(strict=True)
    build_report = args.build_report.resolve(strict=True)
    output, control = args.output.absolute(), args.control_directory.absolute()
    parent = output.parent.resolve(strict=True)
    utility.need(output == parent / output.name and control == parent / control.name
                 and output != control and not output.exists()
                 and output.name.startswith("legacy2537-original76-")
                 and control.name.startswith("legacy2537-original76-")
                 and parent != Path("/tmp")
                 and not output.is_relative_to(repository)
                 and not output.is_relative_to(build_report.parent),
                 "distinct fresh workspace result and control roots outside immutable source/build inputs")
    utility.need(repository / "tests/rankn_extensions_legacy_v3" == HERE,
                 "execute the reviewed actual repository, not a different package")
    frozen = {name: utility.identity(utility.read(HERE / name, pin)) for name, pin in FROZEN.items()}
    body, proof = derive()
    control.mkdir(parents=True, exist_ok=True)
    artifacts = {
        "resource-derived.py": body,
        "resource-inverse.json": (json.dumps(proof, indent=2, sort_keys=True) + "\n").encode(),
        "resource.diff": "".join(difflib.unified_diff(
            utility.read(ORIGINAL, ORIGINAL_SHA).decode().splitlines(keepends=True),
            body.decode().splitlines(keepends=True), fromfile="complete-previous-tmp-supervisor.py",
            tofile="complete-workspace-supervisor.py")).encode(),
    }
    for name, raw in artifacts.items():
        path = control / name
        if path.exists():
            utility.need(path.read_bytes() == raw, "existing resource derivation remains byte-identical")
        else:
            with path.open("xb") as stream:
                stream.write(raw)
    wrapper_binding = dict(source=utility.identity(utility.read(Path(__file__).resolve())),
                           original=utility.identity(utility.read(ORIGINAL, ORIGINAL_SHA)),
                           derived=utility.identity(body), frozen_original76_files=frozen,
                           complete_inverse=proof)
    scope = dict(__name__="original76_explicit_workspace_resource_supervisor",
                 __file__=str(Path(__file__).resolve()), SELECTED_REPOSITORY=repository,
                 SELECTED_BUILD_DIRECTORY=build_report.parent,
                 SELECTED_CONTROL_DIRECTORY=control, SELECTED_OUTPUT_PARENT=parent,
                 RESOURCE_WRAPPER_BINDING=wrapper_binding)
    exec(compile(body, str(control / "resource-derived.py"), "exec", dont_inherit=True, optimize=0), scope)
    current = scope["resources"]()
    violation = scope["guard"](current, initial=True)
    plan = dict(schema="heptatorch.original76.workspace-resource-plan.v1",
                status="PLAN_ONLY_NO_NATIVE_EXECUTION", output=str(output), control_directory=str(control),
                repository=str(repository), build_report=str(build_report), resources=current,
                start_resource_violation=violation, startup_resources_sufficient=violation is None,
                numerical_qualification_claimed=False, native_executed=False, Torch_executed=False,
                automatic_start=False, derivation=wrapper_binding,
                argv=[sys.executable, "-I", "-S", "-B", str(HERE / "run.py"),
                      "--repository", str(repository), "--original-repository", str(repository),
                      "--build-report", str(build_report), "--output", str(output)])
    if args.plan:
        path = control / "plan.json"
        with path.open("xb") as stream:
            stream.write((json.dumps(plan, indent=2, sort_keys=True) + "\n").encode())
        print(json.dumps({key: plan[key] for key in ("status", "output", "control_directory",
                                                    "resources", "start_resource_violation")}))
        return 0
    sys.argv = [str(Path(__file__).resolve()), "--suite", "original76", "--output", str(output)]
    return scope["main"]()


if __name__ == "__main__":
    raise SystemExit(main())
