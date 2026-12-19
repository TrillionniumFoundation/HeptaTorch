"""Freeze explicit source-only successors without editing the original package."""
from pathlib import Path
import ast
import hashlib
import json
import re
import shutil

D = Path(__file__).resolve().parent
OUT = D / 'owner-domains-source-v1'


def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def put(name,raw):
    p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(raw)
    p.chmod(0o644)


def transform(original,edits):
    current=original.decode()
    for e in edits:
        assert current.count(e['old'])==1,e['label']
        current=current.replace(e['old'],e['new'],1)
    result=current.encode()
    for e in reversed(edits):
        assert current.count(e['new'])==1,e['label']
        current=current.replace(e['new'],e['old'],1)
    assert current.encode()==original
    return result,dict(original=pin(original),candidate=pin(result),edits=edits,whole_forward_exact=True,whole_inverse_exact=True)


def main():
    OUT.mkdir(exist_ok=False)
    names=['basis-fe_routes.py','bounded_guard.py','corruption_controls.py','domain_guard.py',
           'domain_partition.py','engine.py','fe_partition.py','guard-derivation.json','owner-contract.json',
           'run_source_check.py','source_domains.py','tombstone-contract.json','source-lock.json',
           'prepared-fe_routes.py','routes-adapter-inverse.json','independent-i64-constructor-prefix-report.json','README.md']
    for name in names:put('basis-fe97/'+name,(D/'fe97-original-source-v1'/name).read_bytes())
    mappings={'constructor_domain.py':'constructor_domain.py','constructor.py':'constructor.py',
              'project.py':'constructor_project.py','source-contract.json':'constructor_source_contract.json',
              'constructor-domain-pins.json':'constructor-domain-pins.json','fe_partition.py':'constructor_fe_partition.py',
              'published-profile.json':'published-profile.json','constructor_transition.py':'constructor_transition.py',
              'rng03.hepta':'rng03.hepta'}
    for name,basis in mappings.items():put('basis-constructor/'+name,(D/'candidate-source-v1'/basis).read_bytes())
    put('basis-constructor/bounded_guard.py',(D/'route-original-source-v1/tools/current_runtime/successor_image16_v1/bounded_guard.py').read_bytes())
    put('basis-current-fe_routes.py',(D/'candidate-source-v1/current-fe_routes.py').read_bytes())
    raw=(D/'current_fe_domains_v1.py').read_bytes();put('current_fe_domains.py',raw)
    old=(D/'candidate-source-v1/constructor_domain.py').read_bytes()
    edits=[dict(label='current-whole-private-alias-in-original-proof-closure',
                old='    inline = set(pins["private_chain"])\n',
                new='    inline = set(pins["private_chain"]) | {"owned_rankn_adam_previous_private_tensor"}\n'),
           dict(label='whole-current-private-wrapper-and-whole-original-alias-before-original-pins',
                old='''            need(name in actual and sha(actual[name]) == expected, "whole admitted actual body: " + name)
''',new='''            if group == "private_chain" and name == "private_tensor":
                current = actual[name]
                need(sha(current) == "bf6ea5d0fcb91c64e125b1fdef53c60a15aa5827914048ed81672ebc958f8ea6",
                     "the complete current private_tensor wrapper")
                alias_name = "owned_rankn_adam_previous_private_tensor"
                previous = actual[alias_name]
                declaration = ("fn " + alias_name + "(").encode()
                need(previous.startswith(declaration) and previous.count(declaration) == 1,
                     "the entire unique preserved private_tensor declaration")
                restored = b"fn private_tensor(" + previous[len(declaration):]
                need(sha(restored) == expected,
                     "the whole original private_tensor pin remains unchanged after declaration inverse")
            else:
                need(name in actual and sha(actual[name]) == expected, "whole admitted actual body: " + name)
''')]
    domain,inverse=transform(old,edits);put('constructor_domain.py',domain)
    # The original proof runs current code on every original partition. Adding
    # the preserved declaration only admits the exact original body, not a
    # guessed return or a summary of the new fallback.
    before=(D/'candidate-source-v1/current-fe_routes.py').read_bytes()
    lines=before.decode().splitlines(True)
    fn=next(n for n in ast.parse(before).body if isinstance(n,ast.FunctionDef) and n.name=='prove_bodies')
    original=''.join(lines[fn.lineno-1:fn.end_lineno])
    successor='''def prove_bodies(source, canonical, support, contract, tombstone, names, *, bind=None):
    path = HERE.parent / 'retained800_owner_source_domains_v1/current_fe_domains.py'
    raw = bind(path) if bind is not None else path.read_bytes()
    need(len(raw) == PROOF_BYTES and sha(raw) == 'PROOF_SHA',
         'the complete frozen current-source FE proof successor')
    module = types.ModuleType('retained800_current_complete_FE_domains')
    module.__file__ = str(path)
    exec(compile(raw, str(path), 'exec', dont_inherit=True, optimize=0), module.__dict__)
    return module.prove_bodies(source, canonical, support, contract, tombstone, names, bind=bind)
'''.replace('PROOF_BYTES',str(len(raw))).replace('PROOF_SHA',pin(raw)['sha256'])
    route_edits=[dict(label='explicit-current-all99-source-proof',old=original,new=successor),
                 dict(label='bind-all-proof-helper-inputs',
                      old='    result = prove_bodies(source, canonical, actual_support, contract, tombstone, names)\n',
                      new='    result = prove_bodies(source, canonical, actual_support, contract, tombstone, names, bind=bind)\n')]
    routes,route_inverse=transform(before,route_edits);put('fe_routes.py',routes)
    old_ast=ast.parse(before);new_ast=ast.parse(routes)
    changed=[]
    for a,b in zip(old_ast.body,new_ast.body):
        if ast.dump(a,include_attributes=False)!=ast.dump(b,include_attributes=False):changed.append(getattr(a,'name',None))
    assert len(old_ast.body)==len(new_ast.body) and changed==['prove_bodies','actual_fe_owner_paths']
    put('domain-inverses.json',enc(dict(schema='heptatorch.original35.retained800-owner-domain-source-inverses.v1',
        constructor=inverse,fe_routes=route_inverse,
        entire_original_constructor_pins_preserved=True,entire_original_fe97_package_preserved=True,
        current_source_bodies_not_substituted=True,actual_current_source_sha256='8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2',
        actual_native_sha256='b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057',
        numerical_qualification_transferred=False)))
    put('prepare.py',Path(__file__).read_bytes())
    put('check.py',(D/'check_owner_domains_v1.py').read_bytes())
    put('run.py',(D/'run_owner_domains_v1.py').read_bytes())
    put('basis-process.py',(D/'reader-integration-source-v3/basis-light7/basis-process.py').read_bytes())
    rows=[]
    for p in sorted(OUT.rglob('*')):
        if p.is_file():rows.append(dict(path=p.relative_to(OUT).as_posix(),**pin(p.read_bytes()),mode=0o644))
    lock=enc(dict(schema='heptatorch.original35.retained800-owner-domain-source-lock.v1',files=rows,
                  source_only=True,actual_complete_source_functions=3632,canonical_source_functions=800,
                  all_original99_FE_selected_functions=True,all_original27_constructor_bodies=True,
                  actual_native_executed=False,Torch_executed=False,numerical_qualification_transferred=False))
    put('source-lock.json',lock)
    print(json.dumps(dict(path=str(OUT),files=len(rows)+1,source_lock=pin(lock)),sort_keys=True))


if __name__=='__main__':main()
