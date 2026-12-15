#!/usr/bin/env python3
"""Add an actual F32 rank-2..4 autograd triangle node to exact captured2305."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SUPPORT = HERE.parent / "rankn_triangle_v1/compose.py"
SUPPORT_SHA = "db4c729d9cfd9056f189e9a136797ad77358d73c611b6246c5fa27f8acbe0325"
PARENT_SHA = "9a2cee7868fa343d04dfdccde0afa72ddfad2bf6d2984d1d35f589031ea45572"
PARENT_BYTES = 7184627
PARENT_FUNCTIONS = 2305
OPCODE = GRAPH_CODE = 60011
NAMES = tuple("triangle60011_" + name for name in
              ("tensor", "backward", "context_valid", "command", "emit_response"))
WRAPPED = ("command", "partial_apply_node", "gradient_direct", "partial_check_node")
PRESERVE = "scalar_previous_incoming_mark_preserve_targets"


def support():
    raw = SUPPORT.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SUPPORT_SHA:
        raise ValueError("exact complete frozen HIA composition checker")
    spec = importlib.util.spec_from_file_location("triangle_ad_compose_support", SUPPORT)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def dispatcher(name):
    if name == "command":
        return b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  triangle_opcode:u64 = const() {"value":60011}
  selected:bool = compare.eq(opcode,triangle_opcode)
  branch selected triangle(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block triangle(tr_r:readbuf,tr_o:mutbuf,tr_s:mutbuf,tr_rec:u64,tr_at:u64,tr_floor:u64)
  result:u64 = call(tr_r,tr_o,tr_s,tr_rec,tr_at,tr_floor) {"function":"triangle60011_command"}
  ret(result)
block previous(pr_r:readbuf,pr_o:mutbuf,pr_s:mutbuf,pr_rec:u64,pr_at:u64,pr_floor:u64)
  inherited:u64 = call(pr_r,pr_o,pr_s,pr_rec,pr_at,pr_floor) {"function":"triangle60011_previous_command"}
  ret(inherited)
end
'''
    params = "s:mutbuf,node:u64" + (",parent:u64" if name == "gradient_direct" else "")
    args = "s,node" + (",parent" if name == "gradient_direct" else "")
    selected_params = "se:mutbuf,ne:u64" + (",pe:u64" if name == "gradient_direct" else "")
    fallback_params = "sp:mutbuf,np:u64" + (",pp:u64" if name == "gradient_direct" else "")
    fallback_args = "sp,np" + (",pp" if name == "gradient_direct" else "")
    execute = {
        "partial_apply_node": '  result:u64 = call(se,ne) {"function":"triangle60011_backward"}\n  ret(result)',
        "gradient_direct": '  result:u64 = const() {"value":1}\n  ret(result)',
        "partial_check_node": '''  original:u64 = call(se,ne) {"function":"triangle60011_previous_partial_check_node"}
  zero:u64 = const() {"value":0}
  checked:bool = compare.ne(original,zero)
  branch checked metadata(se,ne) failed()
block metadata(ms:mutbuf,mn:u64)
  admitted:u64 = call(ms,mn) {"function":"triangle60011_context_valid"}
  one:u64 = const() {"value":1}
  valid:bool = compare.eq(admitted,one)
  branch valid success() corrupt(ms)
block success()
  success_value:u64 = const() {"value":1}
  ret(success_value)
block corrupt(cs:mutbuf)
  code:u64 = const() {"value":9}
  refused:u64 = call(cs,code) {"function":"terror"}
  ret(refused)
block failed()
  failure_value:u64 = const() {"value":0}
  ret(failure_value)''',
    }[name]
    return (f'''fn {name}({params}) -> (u64) effects(read,write,trap) entry(start)
block start({params})
  p:u64 = call(s,node) {{"function":"dptr"}}
  field:u64 = const() {{"value":40}}
  at:u64 = int.add.wrap(p,field)
  operation:u64 = call(s,at) {{"function":"getw"}}
  triangle:u64 = const() {{"value":60011}}
  selected:bool = compare.eq(operation,triangle)
  branch selected execute({args}) previous({args})
block execute({selected_params})
{execute}
block previous({fallback_params})
  previous_result:u64 = call({fallback_args}) {{"function":"triangle60011_previous_{name}"}}
  ret(previous_result)
end
''').encode()


def compose(parent):
    h = support()
    inputs = {}

    def capture(path):
        path = Path(path).resolve(strict=True)
        raw = h.read(path)
        inputs[str(path)] = {"bytes": len(raw), "sha256": h.sha(raw)}
        return raw

    capture(SUPPORT)
    raw = capture(parent)
    h.need(len(raw) == PARENT_BYTES and h.sha(raw) == PARENT_SHA, "exact whole qualified 2305 parent")
    before = h.functions(raw)
    h.need(len(before) == PARENT_FUNCTIONS, "complete parent function census")
    # Neither the wire opcode nor the graph code may already appear anywhere.
    h.need(not re.search(rb'"value"\s*:\s*60011\b', raw), "unassigned complete-parent opcode and graph code")
    kernels = capture(HERE / "kernels.hepta")
    authored = h.functions(kernels)
    h.need(tuple(authored) == NAMES and b"".join(authored.values()) == kernels, "whole authored HIA inventory")
    aliases = {}
    replacements = {}
    for name in WRAPPED:
        alias = "triangle60011_previous_" + name
        h.need(alias not in before, "fresh whole fallback function")
        aliases[alias] = h.once(before[name], ("fn " + name + "(").encode(), ("fn " + alias + "(").encode())
        replacements[name] = dispatcher(name)
        h.need(h.once(aliases[alias], ("fn " + alias + "(").encode(), ("fn " + name + "(").encode()) == before[name],
               "whole fallback declaration inverse: " + name)

    old = b"  v63:bool = bool.or(negative_preserve_previous,negative_preserve_selected)\n"
    new = b'''  triangle_preserve_graph:u64 = const() {"value":60011}
  triangle_preserve_selected:bool = compare.eq(v61,triangle_preserve_graph)
  triangle_preserve_previous:bool = bool.or(negative_preserve_previous,negative_preserve_selected)
  v63:bool = bool.or(triangle_preserve_previous,triangle_preserve_selected)
'''
    replacements[PRESERVE] = h.once(before[PRESERVE], old, new)
    h.need(h.once(replacements[PRESERVE], new, old) == before[PRESERVE], "whole first-contribution preserve inverse")
    ownership_name = "expm1_previous_incoming_describe"
    ownership_old = b"  sign_frac_owned:bool = bool.or(admitted_owned,new_unary_contribution)\n"
    ownership_new = b'''  triangle_owned_graph:u64 = const() {"value":60011}
  triangle_owned:bool = compare.eq(v311,triangle_owned_graph)
  triangle_owned_previous:bool = bool.or(admitted_owned,new_unary_contribution)
  sign_frac_owned:bool = bool.or(triangle_owned_previous,triangle_owned)
'''
    replacements[ownership_name] = h.once(before[ownership_name], ownership_old, ownership_new)
    h.need(h.once(replacements[ownership_name], ownership_new, ownership_old) == before[ownership_name],
           "whole owned-contribution classification inverse")
    source = raw
    for name, body in replacements.items():
        source = h.once(source, before[name], body)
    suffix = kernels + b"".join(aliases.values())
    source += suffix
    after = h.functions(source)
    h.need(set(after) == set(before) | set(authored) | set(aliases), "exact additive successor inventory")
    h.need(len(after) == 2314, "complete 2314-function successor")
    h.need([name for name in before if before[name] != after[name]] ==
           [name for name in before if name in replacements], "only enumerated graph integration functions changed")
    h.need(all(after[name] == before[name] for name in before if name not in replacements),
           "all remaining inherited functions byte-identical")
    inverse = source[:-len(suffix)]
    for name in reversed(tuple(replacements)):
        inverse = h.once(inverse, replacements[name], before[name])
    h.need(inverse == raw, "complete parent source inverse")
    h.need(h.external(after) == h.external(before), "no added external native dependency")
    for name, body in {**authored, **aliases, **replacements}.items():
        h.check_function(name, body)
        h.need(all(match[1].decode() in after for match in h.CALL.finditer(body)), "all direct calls resolve: " + name)
    h.need(authored["triangle60011_emit_response"] ==
           before["rankn_triangle60010_emit_response"].replace(b"rankn_triangle60010_", b"triangle60011_")
           .replace(b'{"value":60010}', b'{"value":60011}'), "whole inherited response encoding")
    command = before["rankn_triangle60010_command"].replace(b"rankn_triangle60010_", b"triangle60011_")
    command = command.replace(b"rankn_repeat226_lookup", b"public_node")
    publication = b'  result_handle:u64 = call(te_s,result_node,te_startnode) {"function":"rankn_created_result"}\n'
    command = h.once(command, publication, b'  published:u64 = call(te_s,result_node) {"function":"publish_tensor"}\n' + publication)
    h.need(command == authored["triangle60011_command"], "whole inherited header plus explicit generic Tensor publication")
    h.need(all(after[name] == before[name] for name in before if name.startswith("rankn_triangle60010_")),
           "entire frozen 60010 forward feature unchanged")
    capture(__file__)
    for path, expected in inputs.items():
        now = h.read(path)
        h.need(expected == {"bytes": len(now), "sha256": h.sha(now)}, "whole compose inputs unchanged")
    report = {
        "schema": "heptatorch.triangle-autograd.source.v1", "status": "PASS_COMPLETE_SOURCE_INVERSE",
        "parent": {"bytes": len(raw), "sha256": h.sha(raw)}, "source": {"bytes": len(source), "sha256": h.sha(source)},
        "functions": len(after), "complete_parent_inverse": True,
        "modified_functions": list(replacements), "added_functions": list(authored) + list(aliases),
        "whole_function_changes": {name: {"before_sha256": h.sha(before[name]), "after_sha256": h.sha(after[name])}
                                   for name in replacements},
        "all_other_parent_functions_byte_identical": True, "frozen60010_complete_feature_unchanged": True,
        "new_external_dependencies": [], "inputs": inputs,
        "opcode": OPCODE, "graph_code": GRAPH_CODE,
        "admission": {"dtype": "float32", "rank_min": 2, "rank_max": 4, "higher_order_graph": False},
        "backward": {"existing_graph_dispatch": True, "saved_input_value": False, "saved_output_value": False,
                     "existing_graph_release": True, "first_contribution_bits_preserved": True,
                     "diagonal": "full signed int64"},
        "native_compiled": False, "native_executed": False, "torch_executed": False,
        "full_pytorch_rewrite_complete": False,
    }
    return source, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    source, report = compose(args.parent)
    (output / "aggregate.hepta").write_bytes(source)
    (output / "source-admission.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "functions", "parent", "source", "modified_functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
