#!/usr/bin/env python3
"""Add bounded empty-view and aliased-seed live Half/BF16 VJP, opcode214."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
SOURCE_SHA = "c00b1e6aeb95f23463a9130e66ee00711cd5d1d408ab3e85ce80b07214fa6ecc"
PARENT_SHA = "c6c9880b122da65632044173336de67908994b665be27f54fa2862b37c6f2da9"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'("function"\s*:\s*")([A-Za-z_][A-Za-z0-9_]*)(")')
PREFIX = "typed_vjp214_"
FALLBACK = "typed_vjp_empty_alias_previous_command"
NAMES = ("admit", "tensor", "command", "emit_response")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary complete source")
    raw = path.read_bytes()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size, "stable entire source")
    return raw


def functions(raw):
    found = list(FUNCTION.finditer(raw))
    result = {m[1].decode(): m[0] for m in found}
    need(len(found) == len(result) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique functions")
    return result


def once(raw, old, new):
    need(old != new and raw.count(old) == 1, "exact single source transformation")
    return raw.replace(old, new, 1)


def rename(body, old, new):
    return once(body, ("fn " + old + "(").encode(), ("fn " + new + "(").encode())


def source(parent_path):
    parent = read(parent_path)
    need(sha(parent) == PARENT_SHA, "entire exact common1988 parent")
    original = functions(parent)
    need(len(original) == 1988, "complete parent function count")
    keys = {name: "u1555_rankn_typed_view_vjp_" + name for name in NAMES}
    targets = {keys[name]: PREFIX + name for name in NAMES}
    need(not (set(targets.values()) | {FALLBACK}) & set(original), "disjoint new symbols")
    def call_name(name):
        for candidate in ("u1555_" + name, "u1542_" + name, "u1524_" + name, name):
            if candidate in original:
                return candidate
        raise ValueError("No inherited helper: " + name)
    def C(name):
        return '{"function":"' + call_name(name) + '"}'
    def remap(body):
        return CALL.sub(lambda m: m[1] + targets.get(m[2].decode(), m[2].decode()).encode() + m[3], body)
    bodies = {name: remap(rename(original[keys[name]], keys[name], PREFIX + name)).decode()
              for name in NAMES}

    # Keep every original descriptor, live AD, base relation, dtype/rank and base
    # size check. Only the independent-Storage/Version and nonempty-view clauses
    # are replaced, followed by explicit empty/nonempty geometry admission.
    old = bodies["admit"]
    marker = '  av76:u64 = const() {"value":0}\n'
    need(old.count(marker) == 1, "original nonempty-view cut")
    prefix = old[:old.index(marker)]
    segment_start = "  av94:bool = bool.and(av41,av46)\n"
    segment_end = "  av104:bool = bool.and(av103,av77)\n"
    need(old.count(segment_start) == old.count(segment_end) == 1, "original shared admission conjunction")
    retained = old[old.index(segment_start):old.index(segment_end)]
    bodies["admit"] = prefix + """  av78:bool = compare.le(av31,av28)
  av79:bool = compare.eq(av34,av31)
""" + retained + """  av104:bool = bool.and(av103,av78)
  av105:bool = bool.and(av104,av79)
  branch av105 shared(av19,av20,av21,av22,av28,av31) bad(av19)
block shared(sb:mutbuf,sv:u64,sbase:u64,ss:u64,bcount:u64,vcount:u64)
  available:u64 = call(sb,sbase) """ + C("rankn_typed_view_vjp_available") + """
  fits:bool = compare.ge(available,bcount)
  shape:u64 = call(sb,sv,ss) """ + C("rankn_typed_view_vjp_same_shape") + """
  one:u64 = const() {"value":1}
  shape_ok:bool = compare.eq(shape,one)
  canonical:u64 = call(sb,sbase) """ + C("rankn_typed_view_vjp_base_contiguous") + """
  canonical_ok:bool = compare.eq(canonical,one)
  first_ok:bool = bool.and(fits,shape_ok)
  all_ok:bool = bool.and(first_ok,canonical_ok)
  branch all_ok domain(sb,sv,sbase,ss,vcount) bad(sb)
block domain(db:mutbuf,dv:u64,dbase:u64,ds:u64,dcount:u64)
  zero_count:u64 = const() {"value":0}
  empty:bool = compare.eq(dcount,zero_count)
  branch empty good() nonempty(db,dv,dbase,ds)
block nonempty(nb:mutbuf,nv:u64,nbase:u64,ns:u64)
  seed_available:u64 = call(nb,ns) """ + C("rankn_typed_view_vjp_available") + """
  zero_span:u64 = const() {"value":0}
  seed_ok:bool = compare.gt(seed_available,zero_span)
  span:u64 = call(nb,nbase,nv) """ + C("rankn_typed_view_vjp_view_span") + """
  span_ok:bool = compare.gt(span,zero_span)
  proof:u64 = call(nb,nv) """ + C("rankn_typed_view_vjp_nonoverlap") + """
  positive:u64 = const() {"value":1}
  proof_ok:bool = compare.eq(proof,positive)
  bounds_ok:bool = bool.and(seed_ok,span_ok)
  geometry_ok:bool = bool.and(bounds_ok,proof_ok)
  branch geometry_ok good() bad(nb)
block good()
  accepted:u64 = const() {"value":1}
  ret(accepted)
block bad(av138:mutbuf)
  av139:u64 = const() {"value":2}
  av140:u64 = call(av138,av139) """ + C("terror") + """
  ret(av140)
end
"""
    # Output construction already zeroes the complete independent base-shaped
    # buffer. Empty views must skip offset arithmetic and seed memory reads.
    old = '  branch av18 fill(av7,av8,av9,av10,av11) zero()\n'
    new = '  branch av18 inspect(av7,av8,av9,av10,av11) zero()\n'
    need(bodies["tensor"].count(old) == 1, "one output-success branch")
    bodies["tensor"] = bodies["tensor"].replace(old,new,1)
    marker = "block fill(av19:mutbuf,av20:u64,av21:u64,av22:u64,av23:u64)\n"
    inspect = """block inspect(ib:mutbuf,iv:u64,ibase:u64,iseed:u64,iout:u64)
  descriptor:u64 = call(ib,iv) """ + C("dptr") + """
  count_offset:u64 = const() {"value":8}
  count_address:u64 = int.add.wrap(descriptor,count_offset)
  count:u64 = call(ib,count_address) """ + C("getw") + """
  empty_count:u64 = const() {"value":0}
  is_empty:bool = compare.eq(count,empty_count)
  branch is_empty ok0(ib,iout) fill(ib,iv,ibase,iseed,iout)
"""
    need(bodies["tensor"].count(marker) == 1, "one original fill block")
    bodies["tensor"] = bodies["tensor"].replace(marker,inspect+marker,1)
    bodies["emit_response"] = once(bodies["emit_response"].encode(),b'{"value":212}',b'{"value":214}').decode()
    dispatch = """fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  target:u64 = const() {"value":214}
  selected:bool = compare.eq(opcode,target)
  branch selected operation(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block operation(vr:readbuf,vo:mutbuf,vs:mutbuf,vrec:u64,vat:u64,vfloor:u64)
  result:u64 = call(vr,vo,vs,vrec,vat,vfloor) {"function":"typed_vjp214_command"}
  ret(result)
block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)
  prior:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"typed_vjp_empty_alias_previous_command"}
  ret(prior)
end
""".encode()
    added = {PREFIX+name: bodies[name].encode() for name in NAMES}
    added[FALLBACK] = rename(original["command"],"command",FALLBACK)
    tail = b"".join(added.values())
    candidate = once(parent,original["command"],dispatch)+tail
    current = functions(candidate)
    need(len(current) == 1993 and set(current) == set(original)|set(added), "exact 1993 functions")
    need([name for name in original if original[name] != current[name]] == ["command"],
         "all1987 complete inherited bodies unchanged")
    need(once(candidate[:-len(tail)],dispatch,original["command"]) == parent, "entire1988 byte inverse")
    def external(rows):
        return {m[2].decode() for body in rows.values() for m in CALL.finditer(body)} - set(rows)
    need(external(current) == external(original), "no new external runtime dependency")
    for name,body in dict(added,command=dispatch).items():
        need(list(functions(body)) == [name], "one complete new HIA function")
    checked = dict(added,command=dispatch)
    need({p.name for p in (HERE/"after").iterdir()} == {name+".hepta" for name in checked},
         "all and only six explicit new HIA bodies")
    for name,body in checked.items():
        need(read(HERE/"after"/(name+".hepta")) == body, "entire explicit HIA body matches declared derivation")
    need(sha(candidate) == SOURCE_SHA, "exact fully authored1993 source")
    manifest = dict(schema="heptatorch.typed-vjp214.source.v1",status="PASS_SOURCE_ONLY",
        parent_sha256=PARENT_SHA,parent_functions=1988,source_sha256=sha(candidate),
        source_bytes=len(candidate),functions=1993,unchanged_parent_functions=1987,
        changed_parent_functions=["command"],complete_parent_inverse=True,
        added_functions={name:identity(body) for name,body in added.items()},
        parent_templates={name:identity(original[key]) for name,key in keys.items()},
        opcode=214,old_opcode212_unchanged=True,inputs_temporarily_mutated=False,
        numerical_algorithms_in_host=False,native_built=False,native_qualified=False,
        full_pytorch_rewrite_complete=False)
    return candidate,manifest,dict(added,command=dispatch)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    candidate,manifest,after=source(args.parent)
    output=args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    (output/"aggregate.hepta").write_bytes(candidate)
    (output/"source-admission.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    (output/"after").mkdir()
    for name,body in after.items():
        (output/"after"/(name+".hepta")).write_bytes(body)
    print(json.dumps(manifest,sort_keys=True))


if __name__=="__main__":
    main()
