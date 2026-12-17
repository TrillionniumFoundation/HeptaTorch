"""Whole-file reversible admission/capture changes; original assertions stay exact."""
import ast
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import binding as b


def derive(name, replay=False):
    b.need(name in ("qualify", "native") and (not replay or name == "native"), "finite whole-source derivation")
    path = b.OLD / (name + ".py")
    raw = b.original(str(path.relative_to(b.ROOT)))
    edits = []
    def edit(before, after, reason):
        edits.append((before.encode(), after.encode(), 1, reason))
    if name == "qualify":
        edit("profile=module(profile_path,'logical_current_profile')",
             "profile=EXACT_CONTEXT", "full actual2699/2678/2671 admission replaces old800 build boundary")
        edit("script=Path(__file__).with_name('native.py');inputs.bind(script)",
             "script=EXACT_NATIVE_PATH;inputs.bind(script)\n        for path in EXACT_CONTEXT.paths():inputs.bind(path)",
             "new wrapper and every actual producer are whole-file inputs")
        edit("'--build-directory',str(build),'--reference',str(reference),'--output',str(out/'native')]",
             "'--build-directory',str(build),'--reference',str(reference),'--output',str(out/'native'),\n"
             "                 '--context',str(EXACT_CONTEXT.path)]",
             "explicit immutable current-image binding reaches original native child")
        allowed = {"main"}
    else:
        edit("LINKER_SHA='761a941fd7a2d53eb9b45869fcfc20e970640e9dd11d60f7c61a89812b61d74e'",
             "LINKER_SHA=EXACT_CONTEXT.linker_sha256",
             "actual cold linker already fully admitted by unchanged three-build artifact predicates")
        edit("    return wire\n", "    return EXACT_CAPTURE.wrap_wire(wire)\n",
             "add every complete observed Owner without altering original native checks")
        edit("    inputs={str(p):sha(p.read_bytes()) for p in paths}",
             "    paths += EXACT_CONTEXT.paths()\n    inputs={str(p):sha(p.read_bytes()) for p in paths}",
             "capture all new execution and admission source files")
        edit("        build=json.loads((builddir/'build.json').read_bytes())",
             "        EXACT_CONTEXT.admit_build(builddir, lambda path, expected=None: EXACT_CAPTURE.bind(path, expected))\n"
             "        build=json.loads((builddir/'build.json').read_bytes())",
             "whole current source/build admission before the unchanged original cold-build checks")
        edit("        limit=virtual+page(before['length']+16)+page(5056+16)+65536",
             "        limit=virtual+page(before['length']+16)+page(5056+16)+65536\n"
             "        EXACT_CAPTURE.allocation_start(n.s,prior,virtual,limit)",
             "retain actual resource inputs; original limit arithmetic, syscalls and retry are unchanged")
        if replay:
            edit("pages=int(Path('/proc/%d/statm'%n.s.pid).read_text().split()[0])",
                 "pages=EXACT_CAPTURE.pages(n.s)",
                 "read the recorded actual page count during pure replay; no process or limit syscall")
        allowed = {"load_wire", "allocation_control", "main"}
    body, proof = b.u.edited(raw, edits, allowed_functions=allowed)
    old_nodes = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(raw).body
                 if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    new_nodes = {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(body).body
                 if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    b.need(all(new_nodes[n] == old_nodes[n] for n in old_nodes if n not in allowed),
           "every complete unlisted class/function remains unchanged")
    if name == "native":
        b.need(old_nodes["Native"] == new_nodes["Native"]
               and old_nodes["execute_case"] == new_nodes["execute_case"]
               and old_nodes["controls"] == new_nodes["controls"]
               and old_nodes["expected_status"] == new_nodes["expected_status"],
               "whole original observation, numerical, error, packet and rollback predicates")
    proof.update(schema="heptatorch.common2699.logical147.complete-source-inverse.v1",
        original_path=str(path), original_case_and_reference_bytes_unchanged=True,
        all_original_numeric_owner_error_rollback_oom_predicates_preserved=True,
        resource_execution_mode="recorded_observations" if replay else "original_actual_syscalls",
        resource_syscalls_executed_by_derivation=False,
        pure_replay=replay, native_execution_by_derivation=False,
        old_numerical_qualification_transferred=False)
    return body, proof


def load_native(context, capture, *, replay=False):
    old = b.original("tests/logical_reductions/cases.py")
    b.module(old, b.OLD / "cases.py", "cases")
    body, proof = derive("native", replay=replay)
    result = b.module(body, b.OLD / "native.py", "logical147_original_native_replay" if replay else "logical147_original_native",
                      dict(EXACT_CONTEXT=context, EXACT_CAPTURE=capture))
    result.resource = capture.resource(result.resource)
    return result, proof

