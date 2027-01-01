#!/usr/bin/env python3
"""Complete, reversible isolated low-precision SGD source preparation."""
import argparse, hashlib, json, os, re, resource, signal, time, types
from pathlib import Path

RUNTIME = "source82/tools/current_runtime/source/runtime.hepta"
UNIT = "source82/tools/current_runtime/source/units/scan3920v1_24.hepta"
EXPECTED = (15737580, "9f61ade1f6edbd4fac6da38f5afd55889e5717d413ba7c8b16be10642077604d")
GENERATOR = (46412, "6b294e3aff77e069972de2b9fa2eb65b9d944c90c2bd9d2452b0724d3ff022de")
PATTERN = re.compile(r"^fn (\w+)\([^\n]*\) -> [^\n]* entry\([^\n]*\)\n.*?^end\n", re.M | re.S)


def need(value, message):
    if not value:
        raise AssertionError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(), git_blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def bodies(raw):
    matches = list(PATTERN.finditer(raw.decode()))
    result = {m[1]: m[0] for m in matches}
    need(len(result) == len(matches), "no duplicate functions")
    return result


def main():
    ap = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("package", "generator", "vm", "ssa_checker", "output"):
        ap.add_argument("--" + key, type=Path, required=True)
    a = ap.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (10, 10))
    resource.setrlimit(resource.RLIMIT_AS, (268435456, 268435456))
    signal.alarm(15)
    os.nice(max(0, 19 - os.nice(0)))
    start, cpu = time.monotonic(), time.process_time()
    a.output.mkdir(parents=True, exist_ok=False)
    rb, ub = (a.package / RUNTIME).read_bytes(), (a.package / UNIT).read_bytes()
    need((len(rb), pin(rb)["sha256"]) == EXPECTED, "exact complete 9f61 runtime parent")
    generator, vm, checker = a.generator.read_bytes(), a.vm.read_bytes(), a.ssa_checker.read_bytes()
    need((len(generator), pin(generator)["sha256"]) == GENERATOR, "whole predeclared generator")
    need(pin(vm)["git_blob_sha"] == "be8f6ebdd2f7eed5d037abc773f4ba2374912f0e", "unchanged whole original VM parser")
    need(pin(checker)["git_blob_sha"] == "ce6219c615937c0374b6b6ed2032adde3db1c10f", "whole source-owned SSA checker")
    G, V, S = (types.ModuleType(n) for n in ("lowp_generator", "fixed_original_parser", "fixed_source_checker"))
    for module, path, text in ((G, a.generator, generator), (V, a.vm, vm), (S, a.ssa_checker, checker)):
        module.__file__ = str(path)
        exec(compile(text, str(path), "exec"), module.__dict__)
    original = bodies(rb)
    need(len(original) == 4525, "complete 4525 parent population")
    changed, added = G.generate(original)
    old_unit = bodies(ub)
    need(set(changed) <= old_unit.keys() and not set(added) & original.keys(), "unit24-only owned edits, globally fresh helpers")
    parsed = {}
    for name, body in {**changed, **added}.items():
        parsed[name] = S.check_ssa(V, body)
        f = parsed[name]
        need(f["params"] == f["blocks"][f["entry"]]["params"], "exact function header and entry names/types/order")
        seen, pending = set(), [f["entry"]]
        while pending:
            label = pending.pop()
            if label in seen:
                continue
            seen.add(label)
            terminal = f["blocks"][label]["code"][-1]
            if terminal[0] == "jump":
                pending.append(terminal[1])
            elif terminal[0] == "branch":
                pending.extend((terminal[2], terminal[4]))
        need(seen == set(f["blocks"]), "every candidate block reachable from the actual entry")
    available = {**original, **changed, **added}
    signatures = {}
    for name, body in available.items():
        h = V.HEAD.fullmatch(body.splitlines()[0])
        need(h is not None, "complete HIA header")
        signatures[name] = ([x.split(":")[1] for x in V.args(h[2])], V.args(h[3]))
    for name, body in changed.items():
        old = V.HEAD.fullmatch(original[name].splitlines()[0])
        need(signatures[name] == ([x.split(":")[1] for x in V.args(old[2])], V.args(old[3])), "all old parameter/return ABI types and order preserved")
    callsites = []
    for name, f in parsed.items():
        for label, block in f["blocks"].items():
            scope = dict(block["params"])
            for index, inst in enumerate(block["code"]):
                if inst[0] != "op":
                    continue
                if inst[2] == "call":
                    callee = inst[4]["function"]
                    need(callee in signatures, "whole aggregate provider for every new direct call")
                    need(([scope[n] for n in inst[3]], [t for n, t in inst[1]]) == signatures[callee], "complete direct-call argument/result types")
                    callsites.append(dict(function=name, block=label, instruction=index, callee=callee, whole_provider=pin(available[callee].encode())))
                for n, t in inst[1]:
                    scope[n] = t
    candidate = rb.decode()
    edits = []
    for name, after in changed.items():
        before = original[name]
        need(candidate.count(before) == 1, "unique whole-body edit")
        offset = candidate.index(before)
        candidate = candidate[:offset] + after + candidate[offset + len(before):]
        edits.append(dict(name=name, offset=offset, before=before, after=after))
    addition = "".join(added.values())
    need(candidate.endswith("\nend\n") and addition.startswith("fn "), "strict no-extra-LF append boundary")
    edits.append(dict(name="all_new_lowprecision_functions", offset=len(candidate), before="", after=addition))
    candidate += addition
    inverse = candidate
    for edit in reversed(edits):
        offset = edit["offset"]
        need(inverse[offset:offset + len(edit["after"])] == edit["after"], "exact whole inverse span")
        inverse = inverse[:offset] + edit["before"] + inverse[offset + len(edit["after"]):]
    need(inverse == rb.decode(), "entire original runtime reverse reconstruction")
    candidates = bodies(candidate.encode())
    need(set(candidates) == set(original) | set(added), "complete function population retained")
    for name, body in original.items():
        need(candidates[name] == changed.get(name, body), "every retained full body verified")

    unit = ub.decode()
    for name, after in changed.items():
        need(unit.count(original[name]) == 1, "unique whole owning-unit body")
        unit = unit.replace(original[name], after)
    old_exports = unit.splitlines(keepends=True)[1]
    need(old_exports.startswith("exports(") and old_exports.endswith(")\n"), "whole original exports line")
    new_exports = old_exports[:-2] + "," + ",".join(added) + ")\n"
    unit = unit.replace(old_exports, new_exports, 1)
    declared = set(re.findall(r"^fn (\w+)\(", unit, re.M)) | set(added)
    direct = set()
    for body in [*changed.values(), *added.values()]:
        direct.update(re.findall(r'"function":"(\w+)"', body))
    imports = []
    for name in sorted(direct - declared):
        imports.append(available[name].splitlines()[0].rsplit(" entry(", 1)[0] + " external()\n")
    position = unit.index("\n", unit.index("exports(")) + 1
    unit = unit[:position] + "".join(imports) + unit[position:] + addition
    unit_inverse = unit.removesuffix(addition)
    for declaration in imports:
        need(unit_inverse.count(declaration) == 1, "unique new whole import")
        unit_inverse = unit_inverse.replace(declaration, "", 1)
    unit_inverse = unit_inverse.replace(new_exports, old_exports, 1)
    for name, after in changed.items():
        unit_inverse = unit_inverse.replace(after, original[name])
    need(unit_inverse == ub.decode(), "whole unit/export/import inverse")
    need(len(re.findall(r"^fn ", unit, re.M)) <= 256, "original total unit signatures cap")
    relation = dict(schema="heptatorch.public61130.lowprecision.version5.complete-source.v1", parent_runtime=pin(rb), new_runtime=pin(candidate.encode()), parent_unit=pin(ub), new_unit=pin(unit.encode()), generator=pin(generator), complete_runtime_edits=edits, new_imports=imports, before_exports=old_exports, after_exports=new_exports, changed_functions=list(changed), added_functions=list(added), complete_direct_calls=callsites, full_runtime_inverse=True, full_unit_inverse=True, old_function_ABI_types_unchanged=True, other_old_bodies_unchanged=len(original)-len(changed), old_public_wire_versions_preserved=[1,2,3,4], new_public_wire_version=5, new_dtype_codes=[5,6], source_VM_executed=False, native_executed=False, Torch_executed=False, full_SOURCE_admission=False, universal_Owner_qualification=False, new_declaration_qualification=False)
    outputs = {"runtime.hepta":candidate.encode(), "unit24.hepta":unit.encode(), "COMPLETE_SOURCE_RELATION.json":enc(relation), "CHANGED_AND_ADDED_FUNCTIONS.json":enc(dict(changed=changed, added=added)), "BEFORE_FUNCTIONS.json":enc({name:original[name] for name in changed})}
    written = {}
    for name, raw in outputs.items():
        p = a.output / name
        with p.open("xb") as stream:
            stream.write(raw); stream.flush(); os.fsync(stream.fileno())
        need(p.read_bytes() == raw, "complete output readback")
        written[name] = pin(raw)
    need((a.package/RUNTIME).read_bytes() == rb and (a.package/UNIT).read_bytes() == ub and a.generator.read_bytes() == generator and a.vm.read_bytes() == vm and a.ssa_checker.read_bytes() == checker, "whole original inputs unchanged")
    report = dict(status="PASS_ISOLATED_LOWP_VERSION5_SOURCE_AND_COMPLETE_INVERSES", files=written, functions=len(candidates), changed=len(changed), added=len(added), unit_signatures=len(re.findall(r"^fn ", unit, re.M)), unit_definitions=len(old_unit)+len(added), maximum_parameters=max(len(block["params"]) for f in parsed.values() for block in f["blocks"].values()), all64_source_gate_executed=False, source_VM_executed=False, native_executed=False, Torch_executed=False, CPU_seconds=time.process_time()-cpu, wall_seconds=time.monotonic()-start, limits=dict(CPU=10,wall=15,AS=268435456,nice=19))
    need(report["CPU_seconds"] <= 10 and report["wall_seconds"] <= 15, "original source budget")
    raw = enc(report)
    (a.output/"REPORT.json").write_bytes(raw)
    print(json.dumps(dict(status=report["status"],report=pin(raw),runtime=written["runtime.hepta"],unit=written["unit24.hepta"],functions=report["functions"],changed=report["changed"],added=report["added"],maximum_parameters=report["maximum_parameters"],CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"])),flush=True)


if __name__ == "__main__":
    main()
