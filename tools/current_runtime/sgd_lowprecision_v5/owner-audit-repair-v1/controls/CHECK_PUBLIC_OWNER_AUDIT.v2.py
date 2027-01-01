#!/usr/bin/env python3
"""Exercise public147/202/92/53 with the original source VM and complete Owners."""
import argparse, gzip, hashlib, importlib.util, json, os, re, resource, signal, struct, sys, time, traceback
from pathlib import Path

OLD = (15737580, "9f61ade1f6edbd4fac6da38f5afd55889e5717d413ba7c8b16be10642077604d")
NEW = (15740871, "065447fb10aa6aaf24e1cba636c93f443adf361bf3c17dd0d5bc2da054f60b82")
PROFILE = (55484, "e20767b71dae8cb6d1110626e20e767b739b2a5a7c7849e0faf1832f60bdaa3e")
CASES = (9882, "336cafe7de2197d1eeaf5c922a9c65c116da813a868f65ad2513304b4e80f28e")
VM = (7092, "35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c")
MAGIC = 3978420459511174216
STEPS = 20000000


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), git_blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def physical(path):
    s = path.lstat()
    return {k: getattr(s, k) for k in ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid", "st_size", "st_mtime_ns", "st_ctime_ns")}


def read(path, expected):
    need(path.is_absolute() and path.is_file() and not path.is_symlink(), "absolute regular input")
    before = physical(path)
    raw = path.read_bytes()
    need(physical(path) == before and (len(raw), pin(raw)["sha256"]) == expected, "whole stable input " + str(path))
    return raw, dict(path=str(path), content=pin(raw), physical=before)


def bodies(raw):
    matches = list(re.finditer(rb"^fn (\w+)\([^\n]*\) -> [^\n]* entry\([^\n]*\)\n.*?^end\n", raw, re.M | re.S))
    result = {m[1].decode(): m[0].decode() for m in matches}
    need(len(matches) == len(result), "unique complete function definitions")
    return result


def forbid(event, args):
    if event in ("subprocess.Popen", "os.system", "os.exec", "os.posix_spawn") or event.startswith("socket."):
        raise PermissionError("source observer cannot spawn or access network")


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("parent", "package", "vm", "cases", "output"):
        ap.add_argument("--" + key, type=Path, required=True)
    ap.add_argument("--case", type=int, required=True)
    a = ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (90, 90))
    resource.setrlimit(resource.RLIMIT_AS, (2147483648, 2147483648))
    signal.alarm(120)
    os.nice(max(0, 19 - os.nice(0)))
    start, cpu = time.monotonic(), time.process_time()
    a.output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.public53.actual-public-construction-source-case.v1", status="FAIL", case=a.case, frames=[], files=[], source_constructed_Owner=True, actual_native_execution=False, actual_host_Owner_transaction=False, Torch_executed=False, universal_Owner_qualification=False, full_SOURCE_admission=False, new_declaration_qualification=False, aggregate_cgroup_qualification=False, host_callee_cuts=False, limits=dict(CPU=90, child_wall=120, outer_wall=150, AS=2147483648, VM_steps_per_instance=STEPS, nice=19))
    called = set()
    current = None

    def emit(name, raw, compressed=False):
        out = gzip.compress(raw, mtime=0) if compressed else raw
        if compressed:
            need(gzip.decompress(out) == raw, "complete gzip inverse")
        p = a.output / name
        with p.open("xb") as stream:
            stream.write(out)
            stream.flush()
            os.fsync(stream.fileno())
        need(p.read_bytes() == out, "complete output readback")
        row = dict(path=name, content=pin(out))
        if compressed:
            row["decoded"] = pin(raw)
        report["files"].append(row)
        return row

    def trace(machine, label, result=None, error=None):
        called.update(machine.calls)
        return dict(label=label, steps=machine.steps, calls=dict(machine.calls), blocks=[[n, block, count] for (n, block), count in sorted(machine.blocks.items())], stores=machine.stores, returns=machine.returns, result=result, exception=error, buffer_identity_scope="All four independent buffers captured before and after; original VM store trace does not attach buffer identity.")

    def frame(words, payload=b""):
        need(len(words) == 8, "complete64-byte command")
        return struct.pack("<12Q", MAGIC, 1, 96 + len(payload), 1, *words) + payload

    def invoke(source, state, request, label):
        nonlocal current
        current = state
        request, output, scratch = bytearray(request), bytearray(256), bytearray(5056)
        need(len({id(request), id(output), id(state), id(scratch)}) == 4, "four disjoint actual buffers")
        buffers = (request, output, state, scratch)
        before = [bytes(x) for x in buffers]
        machine = V.VM(source, maximum_steps=STEPS)
        result, error = None, None
        try:
            result = machine.run("entry", list(buffers))
        except Exception as exc:
            error = dict(type=type(exc).__name__, message=str(exc), hia_stack=getattr(exc, "hia_stack", None))
        after = [bytes(x) for x in buffers]
        for role, old, new in zip(("request", "response", "trial-owner", "scratch"), before, after):
            emit(label + "." + role + ".before.gz", old, True)
            emit(label + "." + role + ".after.gz", new, True)
        tr = trace(machine, label, result, error)
        row = dict(label=label, result=result, exception=error, words=list(struct.unpack_from("<10Q", output)), owner_status=struct.unpack_from("<Q", state)[0], before=[pin(x) for x in before], after=[pin(x) for x in after], steps=machine.steps, trace=emit(label + ".complete-trace.json.gz", enc(tr), True))
        report["frames"].append(row)
        print(json.dumps({k: row[k] for k in ("label", "result", "words", "owner_status", "steps")}), flush=True)
        need(error is None and before[0] == after[0] and before[3] == after[3], "unchanged input/scratch and complete original HIA call")
        return row

    def success(row, opcode):
        need(row["result"] == 64 and row["owner_status"] == 0 and row["words"][3] == row["words"][5] == 0 and row["words"][4] == opcode, "complete public success envelope")

    try:
        inputs = []
        profile_raw, binding = read(a.package / "PROFILE.json", PROFILE)
        inputs.append(binding)
        profile = json.loads(profile_raw)
        roles = dict(profile["files"])
        for key in ("builder", "stack_inspector"):
            need(profile[key]["path"] not in roles, "separate original source role")
            roles[profile[key]["path"]] = profile[key]
        need(len(roles) == 112 and {p.relative_to(a.package).as_posix() for p in a.package.rglob("*") if p.is_file()} == set(roles) | {"PROFILE.json"}, "all113 actual source files")
        for name, wanted in sorted(roles.items()):
            _, binding = read(a.package / name, (wanted["bytes"], wanted["sha256"]))
            inputs.append(binding)
        need(profile["source_counts"] == dict(functions=4526, blocks=44607, instructions=210415, units_planned=64), "exact independent audit source population")
        old_raw, binding = read(a.parent, OLD)
        inputs.append(binding)
        new_raw, binding = read(a.package / "source82/tools/current_runtime/source/runtime.hepta", NEW)
        old, new = bodies(old_raw), bodies(new_raw)
        need(len(old) == 4525 and set(new) == set(old) | {"r57_rankn_half_bound_leaf_audit_v1"}, "exact one added audit helper")
        need(all(new[name] == text for name, text in old.items() if name != "half_dtype_audit"), "all4524 other complete old bodies equal")
        unit = a.package / "source82/tools/current_runtime/source/units/rng03.hepta"
        providers = bodies(unit.read_bytes())
        external = {}
        for name in ("round_f16", "round_bf16"):
            need(name in providers and name not in old and name not in new, "exact missing original numeric provider")
            text = providers[name]
            need('"function":' not in text, "complete two original provider closures have no callees")
            old[name] = new[name] = text
            external[name] = text
        vm_raw, binding = read(a.vm, VM)
        inputs.append(binding)
        cases_raw, binding = read(a.cases, CASES)
        inputs.append(binding)
        spec = json.loads(cases_raw)["cases"][a.case]
        need(spec["case"] == a.case and spec["rank"] > 4 and spec["dtype"] in (5, 6), "fixed highrank Half/BFloat case")
        report.update(spec=spec, input_bindings_before=inputs, original_source=pin(old_raw), candidate_source=pin(new_raw), complete_external_providers=external)
        module = importlib.util.spec_from_file_location("fixed_original_VM", a.vm)
        V = importlib.util.module_from_spec(module)
        module.loader.exec_module(V)
        sys.addaudithook(forbid)
        emit("FIXED_ORIGINAL_VM.py", vm_raw)
        emit("EXACT_PREDECLARED_CASE.json", enc(spec))
        machine = V.VM(old, maximum_steps=STEPS)
        state = bytearray(139264 + machine.run("so_state_size", [64, 262144]))
        initial = bytes(state)
        need(machine.run("init_state", [state, 64, 262144]) == 1, "original complete Owner initialization")
        emit("initial.zero-owner.gz", initial, True)
        emit("initial.complete-owner.gz", bytes(state), True)
        emit("initial.complete-trace.json.gz", enc(trace(machine, "original initialization", 1)), True)
        handles = {}
        for role in ("parameter", "gradient"):
            words = [spec["dtype"], spec["rank"], 0, len(spec[role]["storage_bits"])] + spec["shape"] + spec[role]["strides"]
            geometry = struct.pack("<" + "Q" * len(words), *words)
            data = struct.pack("<" + "H" * len(spec[role]["storage_bits"]), *spec[role]["storage_bits"])
            request = frame([147, 1, 1, 96, len(geometry), 96 + len(geometry), len(data), 0], geometry + data)
            row = invoke(new, state, request, "public147-create-" + role)
            success(row, 147)
            need(row["words"][6] != 0, "real public handle")
            handles[role] = row["words"][6]
        row = invoke(new, state, frame([202, 1, 1, handles["parameter"], 0, 0, 0, 0]), "public202-enable-leaf")
        success(row, 202)
        need(row["words"][6] == handles["parameter"], "same actual leaf handle")
        row = invoke(new, state, frame([92, handles["parameter"], handles["gradient"], 0, 0, 0, 0, 0]), "public92-bind-gradient")
        success(row, 92)
        assigned = bytes(state)
        emit("publicly-constructed-and-assigned-owner.gz", assigned, True)
        old_state = bytearray(assigned)
        row = invoke(old, old_state, frame([53, 0, 0, 0, 0, 0, 0, 0]), "original-public53-refusal")
        need(row["result"] == 64 and row["owner_status"] == row["words"][3] == row["words"][5] == 9 and row["words"][6] == 0, "same original reachable public53 rejection")
        for label in ("candidate-public53", "candidate-public53-repeat"):
            row = invoke(new, state, frame([53, 0, 0, 0, 0, 0, 0, 0]), label)
            success(row, 53)
            need(row["words"][6] == 1 and bytes(state) == assigned, "complete successful audit and full assigned Owner preserved")
        need(len(report["frames"]) == 7, "all seven original public frames")
        need("rankn_create_from_wire" in called and "u1524_rankn_leaf_enable" in called and "rankn_half_gradient_operation_r54_v1" in called and "r57_rankn_half_bound_leaf_audit_v1" in called, "actual public routes and new audit helper reached")
        report["complete_actual_source_closure"] = emit("COMPLETE_ACTUAL_SOURCE_CLOSURE.json", enc({name: new.get(name, old.get(name)) for name in sorted(called)}))
        report["input_bindings_after"] = []
        for before in inputs:
            _, after = read(Path(before["path"]), (before["content"]["bytes"], before["content"]["sha256"]))
            need(after == before, "all fixed physical and byte identities after")
            report["input_bindings_after"].append(after)
        report["status"] = "PASS_PUBLIC147_202_92_53_AND_REPEAT_WITH_ORIGINAL_REFUSAL_ONLY"
    except BaseException as exc:
        report["failure"] = dict(type=type(exc).__name__, message=str(exc), hia_stack=getattr(exc, "hia_stack", None), traceback=traceback.format_exc())
        if current is not None:
            emit("failure.current-owner.gz", bytes(current), True)
    finally:
        report.update(CPU_seconds=time.process_time() - cpu, wall_seconds=time.monotonic() - start, actual_called_functions=sorted(called))
        if report["status"].startswith("PASS") and (report["CPU_seconds"] > 90 or report["wall_seconds"] > 120):
            report["semantic_status"] = report["status"]
            report["status"] = "FAIL_OBSERVED_ORIGINAL_RESOURCE_BOUND"
        raw = enc(report)
        (a.output / "REPORT.json").write_bytes(raw)
        print(json.dumps(dict(status=report["status"], case=a.case, frames=len(report["frames"]), CPU_seconds=report["CPU_seconds"], wall_seconds=report["wall_seconds"], failure=report.get("failure"), report=pin(raw))), flush=True)
    return 0 if report["status"].startswith("PASS") else 1


if __name__ == "__main__":
    raise SystemExit(main())
