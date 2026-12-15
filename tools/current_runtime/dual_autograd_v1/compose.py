#!/usr/bin/env python3
"""Join two fixed HIA AD engines with three exact inherited-body aliases."""
import argparse, hashlib, importlib.util, json, re, stat
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
COMMON_SHA = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
DONOR_SHA = "0056e0583ec9ab91bf9eed9d016abb2fbeee5d3df357bbf34bc4668655f4015f"
PARENTS = {
    "ba5b32843df5d62b846b7f34de3d43f311bfa5511561d4ba0dea222b543d50ae": 2102,
    "b73ee91d5ca1c5a4ad96b64f0967b2ac86eed3659998c2ba7d67b76c7b44ce54": 2096,
}
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)
CALL = re.compile(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"')
PARENT_CHANGES = {
    "command", "tensor_row_release", "private_tensor", "gradient_shape_matches",
    "scalar_previous_dtype_audit", "rankn_descriptor_valid", "u1542_rankn_adview_base_valid",
    "u1542_rankn_adview_descriptor_valid", "u1542_rankn_adview_public_state_valid",
}
DONOR_CHANGES = {
    "command", "tensor_row_release", "gradient_binding", "gradient_reference_retain",
    "gradient_reference_release", "dtype_original_graph_node_release",
    "dtype_original_gradient_audit", "u1542_rankn_adview_base_valid",
    "u1542_rankn_adview_or_original_descriptor_valid",
}
ALIASES = {
    "tb220_previous_command": "command",
    "tb220_previous_base_valid": "u1542_rankn_adview_base_valid",
    "tb221_previous_tensor_row_release": "tensor_row_release",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "ordinary single-link input: " + str(path))
    raw = path.read_bytes()
    fields = lambda s: (s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    need(fields(before) == fields(path.lstat()) and len(raw) == before.st_size, "complete stable input")
    need(expected is None or sha(raw) == expected, "complete fixed input: " + str(path))
    return raw


def functions(raw):
    found = list(FUNCTION.finditer(raw))
    result = {m[1].decode():m[0] for m in found}
    need(len(found) == len(result) == len(re.findall(rb"^fn ",raw,re.M)), "unique complete declarations")
    position = len(HEADER) if raw.startswith(HEADER) else 0
    for match in found:
        need(match.start() == position, "no unparsed top-level bytes")
        position = match.end()
    need(position == len(raw), "complete HIA source extent")
    return result


def once(raw, before, after):
    need(before != after and raw.count(before) == 1, "one exact complete replacement")
    return raw.replace(before,after,1)


def rename(raw, old, new):
    before = ("fn " + old + "(").encode()
    need(raw.startswith(before), "rename only the complete declaration")
    return once(raw,before,("fn " + new + "(").encode())


def abi(raw):
    m = re.fullmatch(rb"fn \w+\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\(\w+\)",raw.splitlines()[0])
    need(m is not None, "complete callable ABI declaration")
    return dict(parameters=[p.split(b":")[1].decode() for p in m[1].split(b",") if p],
                results=m[2].decode(),effects=m[3].decode())


def direct(raw):
    return sorted({m[1].decode() for m in CALL.finditer(raw)})


def external(fs):
    return sorted({name for raw in fs.values() for name in direct(raw)} - set(fs))


def closure(fs, name):
    todo,seen,outside = [name],set(),set()
    while todo:
        current = todo.pop()
        if current in seen or current in outside:
            continue
        if current not in fs:
            outside.add(current)
            continue
        seen.add(current)
        todo.extend(direct(fs[current]))
    return dict(functions=sorted(seen),external=sorted(outside))


def load(path, name):
    spec = importlib.util.spec_from_file_location(name,path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compose(parent, source2019, donor):
    paths = [Path(p).resolve(strict=True) for p in (parent,source2019,donor)]
    raw_parent,raw_common,raw_donor = [read(p) for p in paths]
    parent_sha = sha(raw_parent)
    need(parent_sha in PARENTS and sha(raw_common) == COMMON_SHA and sha(raw_donor) == DONOR_SHA,
         "three complete fixed source identities")
    p,c,d = [functions(raw) for raw in (raw_parent,raw_common,raw_donor)]
    parent_count = PARENTS[parent_sha]
    need((len(p),len(c),len(d)) == (parent_count,2019,2071), "three exact source populations")
    need(list(p)[:2019] == list(d)[:2019] == list(c), "same entire ordered 2019 ancestry")
    parent_added,donor_added = set(p)-set(c),set(d)-set(c)
    need(len(donor_added) == 52 and len(parent_added) == parent_count-2019
         and not parent_added.intersection(donor_added), "exact disjoint authored additions")
    need({n for n in c if p[n] != c[n]} == PARENT_CHANGES, "exact nine parent shared changes")
    need({n for n in c if d[n] != c[n]} == DONOR_CHANGES, "exact nine donor shared changes")
    need(PARENT_CHANGES & DONOR_CHANGES == set(ALIASES.values()), "exact three shared conflicts")
    need(set(ALIASES) <= donor_added and external(p) == external(c) == external(d),
         "fixed aliases and identical complete external dependencies")
    for name in c:
        need(abi(p[name]) == abi(c[name]) == abi(d[name]), "unchanged common ABI: " + name)

    parent_prefix = HEADER + b"".join(p[n] for n in c)
    donor_prefix = HEADER + b"".join(d[n] for n in c)
    need(raw_parent.startswith(parent_prefix) and raw_donor.startswith(donor_prefix),
         "complete common-prefix source normal forms")
    parent_tail,donor_tail = raw_parent[len(parent_prefix):],raw_donor[len(donor_prefix):]
    need(set(functions(parent_tail)) == parent_added and set(functions(donor_tail)) == donor_added,
         "complete original append regions including every source byte")
    imported_tail,aliases = donor_tail,{}
    for alias,original in ALIASES.items():
        need(abi(d[alias]) == abi(p[original]), "exact inherited alias ABI: " + alias)
        replacement = rename(p[original],original,alias)
        need(rename(replacement,alias,original) == p[original], "whole inherited alias inverse")
        imported_tail = once(imported_tail,d[alias],replacement)
        aliases[alias] = replacement

    candidate_prefix = raw_parent
    for name in sorted(DONOR_CHANGES):
        candidate_prefix = once(candidate_prefix,p[name],d[name])
    candidate = candidate_prefix + imported_tail
    after = functions(candidate)
    need(len(after) == parent_count+52 and set(after) == set(p)|donor_added,
         "complete dual-engine source population")
    need({n for n in p if after[n] != p[n]} == DONOR_CHANGES, "every other parent body unchanged")
    need(all(after[n] == d[n] for n in donor_added-set(ALIASES)), "all 49 non-alias donor additions unchanged")
    need(all(after[n] == p[n] for n in parent_added), "every original parent AD/layout helper unchanged")
    need(after["private_tensor"] == p["private_tensor"] and
         after["gradient_shape_matches"] == p["gradient_shape_matches"],
         "parent private-gradient and shape policy remain intact")

    parent_inverse = candidate[:-len(imported_tail)]
    for name in sorted(DONOR_CHANGES):
        parent_inverse = once(parent_inverse,d[name],p[name])
    need(parent_inverse == raw_parent, "complete byte-for-byte parent source inverse")
    candidate_common = HEADER + b"".join(after[n] for n in c)
    need(candidate == candidate_common+parent_tail+imported_tail,
         "candidate complete common-prefix and both append-region normal forms")
    donor_inverse = candidate_common+imported_tail
    for name in sorted(PARENT_CHANGES-DONOR_CHANGES):
        donor_inverse = once(donor_inverse,p[name],d[name])
    for alias in ALIASES:
        donor_inverse = once(donor_inverse,aliases[alias],d[alias])
    need(donor_inverse == raw_donor, "complete byte-for-byte donor source inverse")
    need(external(after) == external(c), "no new unresolved or external dependency")

    checker_path = ROOT/"tools/current_runtime/typed_backward_ieee_v1/compose.py"
    checker_raw = read(checker_path)
    checker = load(checker_path,"fixed_ieee_ssa_for_dual_autograd")
    for name in sorted(DONOR_CHANGES|donor_added):
        checker.check_ssa(name,after[name])
    abi_dependencies = {}
    for family,source,names in (("parent",p,parent_added),("donor",d,donor_added)):
        dependencies = {callee for name in names for callee in direct(source[name]) if callee in after}
        for name in dependencies:
            need(abi(source[name]) == abi(after[name]), "retained caller/callee ABI: " + family + "/" + name)
        abi_dependencies[family] = {name:dict(abi=abi(after[name]),original=identity(source[name]),
            current=identity(after[name]),body_unchanged=source[name] == after[name]) for name in sorted(dependencies)}
    entries = [n for n in p if n.startswith(("typed_autograd217_","tad218_")) and
               n.endswith(("backward","command","create_add"))]
    entries += ["tb220_backward","tb221_backward","tb221_graph_node_release_ordered",
                "private_tensor","gradient_binding","gradient_reference_release","tensor_row_release"]
    closures = {name:dict(body=identity(after[name]),direct=direct(after[name]),
                 complete_transitive=closure(after,name)) for name in sorted(set(entries))}
    retained_numerical = sorted(n for n in p if n.startswith(("typed_autograd217_","tad218_","tvjp216_"))
                                and "previous" not in n)
    donor_numerical = sorted(donor_added-set(ALIASES))
    need(all(after[n] == p[n] for n in retained_numerical) and
         all(after[n] == d[n] for n in donor_numerical), "both entire numerical engine bodies unchanged")
    inputs = {str(path):identity(raw) for path,raw in zip(paths,(raw_parent,raw_common,raw_donor))}
    inputs[str(checker_path)] = identity(checker_raw)
    inputs[str(HERE/"compose.py")] = identity(read(HERE/"compose.py"))
    for path,pin in inputs.items():
        need(identity(read(path,pin["sha256"])) == pin, "complete source custody before and after")
    report = dict(schema="heptatorch.dual-autograd.source.v1",
        status="PASS_COMPLETE_PARENT_AND_DONOR_SOURCE_INVERSES",functions=len(after),
        source=identity(candidate),source_sha256=sha(candidate),parent=identity(raw_parent),
        parent_functions=parent_count,donor=identity(raw_donor),donor_functions=2071,
        common=identity(raw_common),complete_parent_inverse=True,complete_donor_inverse=True,
        parent_inverse=identity(parent_inverse),donor_inverse=identity(donor_inverse),
        parent_unchanged_functions=parent_count-len(DONOR_CHANGES),
        parent_replaced_functions=sorted(DONOR_CHANGES),donor_added_functions=sorted(donor_added),
        donor_unchanged_added_functions=sorted(donor_added-set(ALIASES)),
        inherited_body_aliases={alias:dict(parent_function=name,parent=identity(p[name]),
            original_donor_alias=identity(d[alias]),current=identity(aliases[alias]),
            declaration_rename_only=True,full_inverse=True,abi=abi(aliases[alias])) for alias,name in ALIASES.items()},
        abi_dependencies=abi_dependencies,entry_and_shared_closures=closures,
        inherited_numerical_bodies_unchanged=retained_numerical,donor_numerical_bodies_unchanged=donor_numerical,
        parent_private_tensor_and_gradient_shape_policy_preserved=True,
        all_common_2019_ABIs_identical=True,new_external_dependencies=[],inputs=inputs,
        source_only=True,native_executed=False,original_regressions_executed=False,
        actual_Torch_executed=False,full_pytorch_rewrite_complete=False)
    return candidate,report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent","source2019","donor","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    source,report = compose(args.parent,args.source2019,args.donor)
    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"aggregate.hepta").write_bytes(source)
    (args.output/"source-admission.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    need(read(args.output/"aggregate.hepta") == source, "complete written source readback")
    print(json.dumps({k:report[k] for k in ("status","functions","source","complete_parent_inverse","complete_donor_inverse")},sort_keys=True))


if __name__ == "__main__":
    main()
