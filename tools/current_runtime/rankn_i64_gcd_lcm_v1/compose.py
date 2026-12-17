#!/usr/bin/env python3
"""Append native I64 gcd/lcm to the complete fixed common2711 runtime."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT_SOURCE = "d4f5fc7d5729fd8928d3ebf955eae970a51a0ebc7a8037ac1ddc8792ff47ed53"
OPCODE = 60040
ARITHMETIC_SHA256 = "0479bd57af3a531391ef1d53d1134d86399d1152e8e7d78377122d8b0afe5f93"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
DERIVED = ("emit_response", "command", "tensor", "fill")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "regular source: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    ident = lambda x: (x.st_dev, x.st_ino, x.st_size, x.st_mtime_ns, x.st_ctime_ns, x.st_mode)
    need(ident(before) == ident(after) and len(raw) == before.st_size, "stable complete read")
    need(expected is None or sha(raw) == expected, "complete source identity: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique function inventory")
    return result


def compose(parent_path, expected_parent_sha256=PARENT_SOURCE):
    need(expected_parent_sha256 == PARENT_SOURCE, "fixed common2711 parent required")
    parent = read(parent_path, PARENT_SOURCE)
    old = functions(parent)
    need(len(old) == 2711, "complete common2711 population")
    need(not any(b'{"value":60040}' in body for name, body in old.items() if "command" in name),
         "opcode 60040 is unused by every parent command")
    need(not any("gcd_lcm" in name for name in old), "extension absent from complete parent")
    inputs = {}
    tails = []
    for suffix in DERIVED:
        name = "rankn_i64_gcd_lcm_" + suffix
        path = HERE / (name + ".hepta")
        raw = read(path)
        expected = old["rankn_i64_bitwise_" + suffix].replace(b"rankn_i64_bitwise_", b"rankn_i64_gcd_lcm_")
        if suffix == "emit_response":
            expected = expected.replace(b'{"value":158}', b'{"value":60040}')
        elif suffix == "command":
            before = b'ac_three:u64 = const() {"value":3}'
            need(expected.count(before) == 1, "sole two-action admission change")
            expected = expected.replace(before, b'ac_three:u64 = const() {"value":2}')
        need(raw == expected and list(functions(raw)) == [name], "inherited full tensor/Owner predicate: " + name)
        inputs[path.name] = dict(bytes=len(raw), sha256=sha(raw))
        tails.append(raw)
    arithmetic = read(HERE / "arithmetic.hepta", ARITHMETIC_SHA256)
    arithmetic_names = ("rankn_i64_gcd_lcm_magnitude", "rankn_i64_gcd_lcm_gcd", "rankn_i64_gcd_lcm_combine")
    need(tuple(functions(arithmetic)) == arithmetic_names, "three complete arithmetic functions")
    inputs["arithmetic.hepta"] = dict(bytes=len(arithmetic), sha256=sha(arithmetic))
    tails.append(arithmetic)
    previous_name = "rankn_i64_gcd_lcm_previous_command"
    previous = old["command"].replace(b"fn command(", ("fn " + previous_name + "(").encode(), 1)
    dispatcher = b'''fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  extension_opcode:u64 = const() {"value":60040}
  selected:bool = compare.eq(opcode,extension_opcode)
  branch selected extension(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block extension(er:readbuf,eo:mutbuf,es:mutbuf,erec:u64,eat:u64,efloor:u64)
  result:u64 = call(er,eo,es,erec,eat,efloor) {"function":"rankn_i64_gcd_lcm_command"}
  ret(result)
block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)
  prior:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"rankn_i64_gcd_lcm_previous_command"}
  ret(prior)
end
'''
    tail = previous + b"".join(tails)
    need(parent.count(old["command"]) == 1, "single complete dispatcher")
    candidate = parent.replace(old["command"], dispatcher, 1) + tail
    current = functions(candidate)
    need(len(current) == 2719, "complete 2719 function inventory")
    need([name for name in old if old[name] != current[name]] == ["command"], "all 2710 non-dispatcher functions preserved")
    need(current[previous_name].replace(("fn " + previous_name + "(").encode(), b"fn command(", 1) == old["command"],
         "entire original dispatcher preserved as alias")
    need(candidate[:-len(tail)].replace(dispatcher, old["command"], 1) == parent, "complete byte inverse to fixed parent")
    for name, raw in current.items():
        if name not in old:
            definitions = re.findall(rb"^  ([A-Za-z_][A-Za-z0-9_]*):[A-Za-z0-9_]+ =", raw, re.M)
            need(len(definitions) == len(set(definitions)), "unique SSA definitions: " + name)
    need(read(parent_path, PARENT_SOURCE) == parent, "parent unchanged after composition")
    for name, identity in inputs.items():
        read(HERE / name, identity["sha256"])
    report = dict(schema="heptatorch.rankn-i64-gcd-lcm.source.v1", status="PASS_COMPLETE_SOURCE_INVERSE",
                  parent_sha256=PARENT_SOURCE, parent_functions=2711, source_sha256=sha(candidate),
                  source_bytes=len(candidate), functions=2719, unchanged_parent_functions=2710,
                  complete_parent_inverse=True, complete_old_dispatcher_preserved=True,
                  opcode=OPCODE, protocol_version=1, actions={"1":"gcd", "2":"lcm"},
                  source_inputs=inputs, changed_parent_functions=["command"],
                  added_functions=sorted(set(current)-set(old)), input_dtype=2, output_dtype=2,
                  native_executed=False, full_pytorch_rewrite_complete=False)
    return candidate, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    source, report = compose(args.parent)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "aggregate.hepta").write_bytes(source)
    (args.output / "source-admission.json").write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
