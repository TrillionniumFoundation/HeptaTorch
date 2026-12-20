"""Integrate the exact one-body audit patch and separately reversible layout repair."""
from pathlib import Path
import ast,hashlib,json
HERE=Path(__file__).resolve().parent
OUT=Path("/tmp/HeptaTorch-scan3924-f64-audit-tail-H-v2/source")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
base={n:s.encode() for n,s in json.loads((HERE/"base-sources.json").read_bytes()).items()}
index=json.loads(base["source-index.json"])
for n,p in index["files"].items():assert pin(base[n])==p,n
before=base["check.py"].decode();current=before;edits=[]
def replace(a,b):
 global current
 assert current.count(a)==1,("counted exact source edit",a[:100],current.count(a))
 current=current.replace(a,b,1);edits.append(dict(before=a,after=b,count=1))
replace('"""Admit one complete F64 audit-tail change after rerunning the unchanged parent gate."""',
        '"""Admit the audit-tail change and one unchanged function move through every original gate."""')
old_derivation=current[current.index("def derive_unit("):current.index("def main():")]
new_derivation=r'''def verify_checker():
    parent = read(HERE / 'v1-check.py')
    candidate = read(HERE / 'check.py')
    proof = json.loads(read(HERE / 'check-inverse.json'))
    need(pin(parent) == proof['basis'] and pin(candidate) == proof['derived'], 'entire checker successor pins')
    raw = parent
    for edit in proof['edits']:
        old, new = edit['before'].encode(), edit['after'].encode()
        need(raw.count(old) == edit['count'] == 1, 'one whole checker forward edit')
        raw = raw.replace(old, new, 1)
    need(raw == candidate, 'entire new checker derivation')
    for edit in reversed(proof['edits']):
        old, new = edit['before'].encode(), edit['after'].encode()
        need(raw.count(new) == edit['count'] == 1, 'one whole checker inverse edit')
        raw = raw.replace(new, old, 1)
    need(raw == parent, 'entire unchanged v1 checker inverse')
    old_tree, new_tree = ast.parse(parent), ast.parse(candidate)
    unchanged = ('need', 'pin', 'encode', 'ident', 'read', 'save', 'module', 'closed', 'verify_patch', 'verify_builder')
    for name in unchanged:
        a = next(n for n in old_tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
        b = next(n for n in new_tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
        need(ast.dump(a, include_attributes=False) == ast.dump(b, include_attributes=False),
             'entire unchanged admission helper ' + name)
    return dict(basis=pin(parent), derived=pin(candidate), whole_original_inverse=True,
                unchanged_admission_helpers=list(unchanged))

def derive_layout(originals, before, after, full, D):
    read(HERE / 'layout.py', dict(bytes=18360, sha256='b113111d7535679185786b8f90bd690457fa21eaf145395dc23c78feff10971d'))
    L = module(HERE / 'layout.py', 'audit_tail_fixed_single_function_layout')
    derived, proof = L.derive(originals, before, after, full, D)
    need(list(derived) == list(originals) and len(derived) == 31, 'all original31 names and order')
    plan = read(HERE / 'layout-plan.json', dict(bytes=114319, sha256='797e41883dd99b33c9054185090db5613d145caf58808295eaccdeffff65faad'))
    need(encode(proof) == plan, 'entire independently repeated fixed layout plan')
    donor, target, moved = 'scan3920v1_20', 'scan3920v1_16', 'native_f32_glu_word'
    need(proof['source_unit'] == donor and proof['target_unit'] == target
         and proof['moved_function'] == moved and proof['insertion_index'] == 33
         and proof['external_calls'] == 31897, 'explicit single-function placement')
    old = {u: D.parse_source(raw, unit=True) for u, raw in originals.items()}
    new = {u: D.parse_source(raw, unit=True) for u, raw in derived.items()}
    moved_body = old[donor]['definitions'][moved]
    need(pin(moved_body) == dict(bytes=289, sha256='ff99217156f1926d96db9bd790c8ce14a3eab1caed7b11b7c0bc0671ad0ebf0b')
         and new[target]['definitions'][moved] == moved_body, 'whole moved body unchanged')
    def namespace(unit, name):
        return (unit if unit in ('rng03', 'owners') else 'core', name)
    new_bodies = {}
    for unit, parsed in new.items():
        for name, body in parsed['definitions'].items():
            key = namespace(unit, name)
            need(key not in new_bodies, 'unique complete new namespaced body')
            new_bodies[key] = body
    inverses, changed, imports = [], [], []
    for unit, original in originals.items():
        old_order, new_order = list(old[unit]['definitions']), list(new[unit]['definitions'])
        wanted = [n for n in old_order if not (unit == donor and n == moved)]
        if unit == target:
            wanted = wanted[:33] + [moved] + wanted[33:]
        need(new_order == wanted, 'only the declared function placement changed: ' + unit)
        for name in new_order:
            expected = after if name == NAME and unit not in ('rng03', 'owners') else (
                moved_body if unit == target and name == moved else old[unit]['definitions'][name])
            need(new[unit]['definitions'][name] == expected, 'whole original body preservation: ' + unit + '::' + name)
        old_suffix = b''.join(old[unit]['definitions'].values())
        need(original.endswith(old_suffix), 'entire old definition suffix')
        prefix = original[:-len(old_suffix)]
        inverse = prefix + b''.join(before if name == NAME and unit not in ('rng03', 'owners')
                                   else new_bodies[namespace(unit, name)] for name in old_order)
        need(inverse == original, 'independent entire unit inverse: ' + unit)
        if derived[unit] != original:
            changed.append(unit)
        else:
            need(old_order == new_order, 'unchanged unit order and bytes')
        added = sorted(set(new[unit]['imports']) - set(old[unit]['imports']))
        removed = sorted(set(old[unit]['imports']) - set(new[unit]['imports']))
        if added:
            imports.append(unit)
        inverses.append(dict(name=unit, before=pin(original), after=pin(derived[unit]),
                             function_order_unchanged=old_order == new_order,
                             whole_original_unit_inverse=True,
                             added_actual_imports=added, removed_actual_imports=removed))
    need(changed == ['scan3920v1_16', 'scan3920v1_20'], 'only the two declared units change')
    need(new[donor]['definitions'][NAME] == after and NAME not in new[target]['definitions'],
         'audit remains in its original module')
    return derived, proof, changed, imports, inverses

'''
replace(old_derivation,new_derivation)
replace("    lock = closed(args.source_lock_sha256)\n    builder_proof = verify_builder()",
        "    lock = closed(args.source_lock_sha256)\n    checker_proof = verify_checker()\n    builder_proof = verify_builder()")
replace("    new_manifest['name'] = old_manifest['name'] + '_f64_audit_tail_v1'",
        "    new_manifest['name'] = 'scan3924_audit_tail_single_function_relocation_v1'")
start=current.index("    changed_units, imported_units, unit_inverses = [], [], []\n")
end=current.index("    expected['partition/manifest.json'] = encode(new_manifest)\n",start)
old_loop=current[start:end]
new_loop="""    originals = {row['name']: read(OLD_PARTITION / row['path'], row['sha256'])
                 for row in old_manifest['units']}
    relocated, layout_proof, changed_units, imported_units, unit_inverses = derive_layout(
        originals, before, after, full, D)
    for row in new_manifest['units']:
        derived = relocated[row['name']]
        row['sha256'] = pin(derived)['sha256']
        expected['partition/' + row['path']] = derived
    need(len(new_manifest['units']) == 31, 'original31 population')
"""
replace(old_loop,new_loop)
replace("    expected['partition/manifest.json'] = encode(new_manifest)\n",
        "    expected['partition/manifest.json'] = encode(new_manifest)\n"
        "    need(pin(expected['partition/manifest.json']) == dict(bytes=5578, sha256='bbe08b35bb66c1f6700bbe245d42a2201723bba48b48ef1d4bc4efddb8f90b30'),\n"
        "         'complete independently derived fixed31 manifest')\n")
replace("                  paired_builder_whole_inverse=builder_proof,\n",
        "                  paired_builder_whole_inverse=builder_proof, checker_whole_inverse=checker_proof,\n"
        "                  single_function_layout=layout_proof, original31_function_relocation_count=1,\n")
replace("                  original_partition_placement_preserved=True, original_math_and_new78_functions_unchanged=True,\n",
        "                  original_partition_placement_preserved=False,\n"
        "                  all_other_function_positions_order_and_bytes_preserved=True,\n"
        "                  moved_function='native_f32_glu_word', moved_function_body_unchanged=True,\n"
        "                  original_math_and_new78_functions_unchanged=True,\n")
after=current.encode()
reverse=after
for e in reversed(edits):
 a,b=e["before"].encode(),e["after"].encode()
 assert reverse.count(b)==1
 reverse=reverse.replace(b,a,1)
assert reverse==base["check.py"]
ast.parse(after)
layout=(Path("/run/heptatorch-scan3924-audit-relocation-v1/package-v2")/"relocate.py").read_bytes()
assert pin(layout)==dict(bytes=18360,sha256="b113111d7535679185786b8f90bd690457fa21eaf145395dc23c78feff10971d")
plan=Path("/run/heptatorch-scan3924-audit-relocation-v1/actual-source-v2/plan.json").read_bytes()
assert pin(plan)==dict(bytes=114319,sha256="797e41883dd99b33c9054185090db5613d145caf58808295eaccdeffff65faad")
files={n:b for n,b in base.items() if n!="source-index.json"}
files.update({"check.py":after,"layout.py":layout,"v1-check.py":base["check.py"],"layout-plan.json":plan,
              "check-inverse.json":encode(dict(schema="heptatorch.scan3924.audit-tail-layout-checker-inverse.v1",
                   basis=pin(base["check.py"]),derived=pin(after),edits=edits,whole_inverse_verified=True,
                   only_HIA_body_change="f64_dtype_audit",only_unchanged_HIA_body_relocated="native_f32_glu_word"))})
files["source-index.json"]=encode(dict(schema=index["schema"],files={n:pin(b) for n,b in files.items()}))
assert not OUT.exists();OUT.mkdir(parents=True)
for n,b in files.items():
 p=OUT/n
 with p.open("xb") as stream:stream.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
transport=dict(schema="heptatorch.scan3924.audit-tail-layout-source-transport.v1",root=str(OUT.parent),
               files={n:b.decode() for n,b in files.items()},source_index=pin(files["source-index.json"]))
with (HERE/"source-transport.json").open("xb") as stream:stream.write(encode(transport))
report=dict(status="PASS_EXACT_SOURCE_PACKAGE_AND_WHOLE_V1_CHECKER_INVERSE",source_root=str(OUT),
            files={n:pin(b) for n,b in files.items()},whole_checker_inverse=True,original_paired_builder_unchanged=True,
            original_namespace_controls=4,original_native_limits=14,compiler_executed=False,native_executed=False)
with (HERE/"integration-source.json").open("xb") as stream:stream.write(encode(report))
print(json.dumps(dict(status=report["status"],files=len(files),source_index=transport["source_index"],checker=pin(after),edits=len(edits)),sort_keys=True),flush=True)
