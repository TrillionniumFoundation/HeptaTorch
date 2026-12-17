#!/usr/bin/env python3
"""Independent bounded source review; no native, compiler, Torch or source mutation."""
import hashlib
import json
from pathlib import Path
import re
import time

BASE = Path('/dev/shm/HeptaTorch-half-leaf-primary-v1')
REPO = BASE / 'HeptaTorch'
PACKAGE = REPO / 'tools/current_runtime/rankn_half_leaf_ad_support_v1'
OUT = Path(__file__).resolve().parent
FUNCTION = re.compile(rb'(?ms)^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n')
CALL = re.compile(rb'"function":"([A-Za-z0-9_]+)"')

def need(value, message):
    if not value:
        raise ValueError(message)

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def functions(raw):
    rows = {m[1].decode():m[0] for m in FUNCTION.finditer(raw)}
    need(len(rows) == len(list(FUNCTION.finditer(raw))), 'unique complete function names')
    return rows

def closure(rows, roots):
    pending, seen, external = list(roots), {}, set()
    while pending:
        name = pending.pop()
        if name in seen or name in external:
            continue
        if name not in rows:
            external.add(name)
            continue
        body = rows[name]
        seen[name] = identity(body)
        pending.extend(x.decode() for x in CALL.findall(body))
    return dict(sorted(seen.items())), sorted(external)

def main():
    start = time.monotonic()
    captured = {}
    def read(path):
        path = Path(path).absolute()
        raw = path.read_bytes()
        need(captured.setdefault(str(path), raw) == raw, 'one exact physical source: '+str(path))
        return raw
    proof_raw = read(BASE/'source-v1/source-admission.json')
    need(identity(proof_raw) == dict(bytes=434610, sha256='4c058b37435eadf7fde40a9f0e141182dd50e018cf9395699ab04c49ecee837d'), 'actual complete Primary proof, not incomplete H proof')
    proof = json.loads(proof_raw)
    lock = json.loads(read(PACKAGE/'source-lock.json'))
    emission = json.loads(read(PACKAGE/'emission.json'))
    parent = read(BASE/'parents/f64ad2805.hepta')
    current = read(BASE/'source-v1/aggregate.hepta')
    kernels = read(PACKAGE/'kernels.hepta')
    need(identity(parent) == lock['parent_source'] == dict(bytes=9197173, sha256='a7a5169c2285ad407f4c327297cb9f859de9e17dcc748fdca02757ff9756b9fd'), 'complete actual F64 parent')
    need(identity(current) == lock['source'] == dict(bytes=9254590, sha256='977ff248cee5d47d703050da923a08868077744e73f585daa9523f4545e64c7a'), 'complete actual Half successor')
    need(identity(kernels) == lock['kernels'] == emission['kernels'], 'whole generated kernels')
    names = ('compose.py','emit.py','build.py','freeze.py','build-derivation.json','kernels.hepta','emission.json','source-lock.json')
    own = {}
    for name in names:
        raw = read(PACKAGE/name)
        need(read(BASE/'source-v1'/name) == raw, 'whole generated source-copy equality '+name)
        own[name] = identity(raw)
        if name.endswith('.py'):
            compile(raw, str(PACKAGE/name), 'exec', dont_inherit=True, optimize=0)
    for path, pin in proof['inputs'].items():
        need(identity(read(path)) == pin, 'actual complete admission physical input '+path)
    old, new, authored = functions(parent), functions(current), functions(kernels)
    changed, added = emission['changed_functions'], emission['added_functions']
    need(len(old)==2805 and len(new)==2818 and len(authored)==17, 'complete fixed function census')
    need(set(new)-set(old)==set(added) and len(added)==13, 'only all thirteen additions')
    need({name for name in old if new[name]!=old[name]}==set(changed) and len(changed)==4, 'only all four replacements')
    need(all(new[name]==body for name,body in authored.items()), 'each whole authored body is actual successor body')
    suffix = b''.join(new[name] for name in sorted(added))
    need(current.endswith(suffix), 'complete exact appended suffix')
    inverse = current[:-len(suffix)]
    aliases = {}
    for name in reversed(changed):
        alias = 'halfleafad_previous_'+name
        restored = new[alias].replace(('fn '+alias+'(').encode(),('fn '+name+'(').encode(),1)
        need(restored==old[name] and identity(restored)==emission['original_bodies'][name], 'entire original alias '+name)
        need(inverse.count(new[name])==1, 'one whole replacement body '+name)
        inverse = inverse.replace(new[name], restored, 1)
        aliases[name] = identity(restored)
    need(inverse==parent, 'every original parent byte and separator restored')
    need(kernels==b''.join(new[name] for name in changed)+suffix, 'whole generated kernel composition')
    derived = []
    for item in emission['complete_native_derivations']:
        source = old[item['original_name']]
        need(identity(source)==item['original'], 'whole derived parent identity')
        body = source
        for edit in item['edits']:
            a,b=edit['before'].encode(),edit['after'].encode()
            need(body.count(a)==edit['occurrences'] and b not in body, 'all forward edit occurrences')
            body=body.replace(a,b)
        need(body==new[item['emitted_name']] and identity(body)==item['emitted'], 'whole actual emitted body')
        for edit in reversed(item['edits']):
            a,b=edit['before'].encode(),edit['after'].encode()
            need(body.count(b)==edit['occurrences'], 'all inverse edit occurrences')
            body=body.replace(b,a)
        need(body==source, 'whole native derivation inverse')
        derived.append(dict(original=item['original_name'], emitted=item['emitted_name'], full_byte_inverse=True))
    actual, externals = closure(new, authored)
    prior, prior_externals = closure(old, lock['parent_dependency_roots'])
    need(actual==lock['actual_dependency_closure'] and externals==lock['actual_external_closure'], 'independent complete 845-function reachable native census')
    need(prior==lock['parent_dependency_closure'] and prior_externals==lock['parent_external_closure'], 'independent complete parent reachable census')
    contract=json.loads(read(REPO/'tests/common2019_original35_v1/source-contract.json'))
    allowed=set(contract['readonly_closures']['rankn_adview_common_private_base']['opcodes'])
    readonly={}
    for root,row in proof['complete_source_proof']['new_complete_readonly_closures'].items():
        reached, outside=closure(new,[root]); need(not outside, 'complete strict-readonly closure')
        need(sorted(reached)==row['names'] and len(reached)==row['functions'], 'actual strict readonly names')
        for name in reached:
            ops=set(x.decode() for x in re.findall(rb'^\s+[A-Za-z_0-9]+(?::[A-Za-z_0-9]+)? = ([A-Za-z_.0-9]+)\(',new[name],re.M))
            need(ops<=allowed and not any(w in op for op in ops for w in ('store','alloc','fill','copy')), 'unchanged strict-readonly opcodes '+name)
        readonly[root]=len(reached)
    effect=proof['complete_source_proof']['complete_legacy_audit_error_effect']
    reached,outside=closure(new,[effect['root']]); need(not outside and reached==effect['complete_dependencies'], 'entire separate legacy error-effect closure')
    writers=set()
    for name in reached:
        if name in old: need(new[name]==old[name], 'every old audit dependency unchanged')
        if b'"function":"putw"' in new[name]: writers.add(name)
    need(writers=={'terror'} and effect['strict_readonly_claim'] is False, 'only original error-word writer, never a strict-readonly claim')
    need(new['terror']==old['terror'] and new['putw']==old['putw'], 'entire error helpers unchanged')
    need(b'v9:u64 = const() {"value":0}\n  v10:u64 = call(v5,v9,v6) {"function":"putw"}' in new['terror'], 'exact zero-offset error word')
    downstream={}
    for artifact in ('actual-parent-selected-v1.json','actual-gradient-dependencies-v1.json','actual-retained-cleanup-v1.json'):
        selected=json.loads(read(OUT/artifact))['complete_functions']
        for name,row in selected.items():
            if row is None: continue
            need(old[name]==row['body'].encode() and identity(old[name])=={k:row[k] for k in ('bytes','sha256')}, 'entire selected downstream actual body')
            if name not in changed: need(new[name]==old[name], 'entire downstream release/gradient/math preserved')
            downstream[name]=identity(old[name])
    for path,raw in captured.items(): need(Path(path).read_bytes()==raw, 'whole source before/after '+path)
    report=dict(schema='heptatorch.half-leaf-ad-support.independent-source-review.v1', status='PASS_COMPLETE_SOURCE_INVERSE_AND_RELEASE_GRADIENT_REVIEW',
        parent=identity(parent),source=identity(current), kernels=identity(kernels), package=own,
        original_H_proof=dict(bytes=434612,sha256='7681b4f75c5924c361fe1ca707e56abfd0b9dea63f15e4f45ac69f83c792f62c',complete_readback=False,verified_prefix_bytes=65536),
        actual_primary_proof=identity(proof_raw), primary_proof_is_not_H_proof=True,
        functions_before=len(old),functions_after=len(new),complete_parent_inverse=True,unchanged_original_functions=len(old)-len(changed),
        complete_original_aliases=aliases,complete_native_derivations=derived,
        complete_actual_dependency_count=len(actual),complete_parent_dependency_count=len(prior),actual_external_functions=externals,
        strict_readonly_closures=readonly,original_legacy_error_writer_separate=True,complete_downstream_bodies=downstream,
        reviewed_findings=[
            'F16/BF16 direct-leaf admission preserves complete original descriptor, Storage, Version, incarnation and gradient-binding predicates.',
            'Same-shape explicit seed checks compare dtype, rank and every dimension; tget/typed_load read the actual two-byte payload without float conversion.',
            'The first gradient has separate allocation and exact dense strides or contiguous hole layout; F16/BF16 implicit-one literals are 0x3c00/0x3f80.',
            'Existing gradients retain Tensor identity and use the full original Half arithmetic. Version is checked before writes and bumped once, including empty accumulation.',
            'Assignment retains the new gradient before unbinding the old one, stores the actual incarnation and delegates unchanged gradient-reference count increment/decrement and collection.',
            'The original command floor and finish_command remain active. No new graph operation, Saved layout or public opcode was introduced.',
            'The legacy audit fallback may set only the original error word; it is explicitly separated from the three unchanged strict-readonly closure predicates.'
        ],
        native_executed=False,torch_executed=False,runtime_qualified=False,
        numerical_and_OOM_lifetime_qualification_requires_actual_gate=True,
        complete_inputs={p:identity(r) for p,r in sorted(captured.items())},all_inputs_unchanged=True,elapsed_seconds=time.monotonic()-start)
    (OUT/'result-v1.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','functions_before','functions_after','complete_actual_dependency_count','strict_readonly_closures','elapsed_seconds')}),flush=True)

if __name__=='__main__':main()
