#!/usr/bin/env python3
"""Materialize the exact reviewed route contract; no runtime source is modified."""
import hashlib,json,re
from pathlib import Path
OUT=Path(__file__).resolve().parent/'repository/tools/current_runtime/scalartype_u64_routes_v1'
AUDIT=Path('/tmp/heptatorch-root-empty48-primary-v1/recovery/joint3324-complete-parent-diff.json')
OLD=Path('/workspace/scratch/d5c0a953b5f8/typed-inplace-integration-v1/half-gradient-version-source-v1/aggregate.hepta')
CLOSURE=Path('/tmp/HeptaTorch-training-rankn3271-shared-source-v1/repository/tests/training_rankn3271_binary96_v2/complete-closure-pins.json')
BASIS=Path('/tmp/heptatorch-root-empty48-primary-v1/repository/tools/current_runtime/unified_isfinite_logical_not_v1/routes_original.py')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
raws={str(p):p.read_bytes() for p in (AUDIT,OLD,CLOSURE,BASIS)}
assert pin(raws[str(OLD)])==dict(bytes=9757295,sha256='48078592e676b9673b46dbb5f773282c3fd9733ff055933245b3ddfda840f462')
assert pin(raws[str(BASIS)])==dict(bytes=8062,sha256='3f20cad1c9c0f25241ffafeb3920d29443cc2cf13efd9745e9f33be27fcdba12')
a=json.loads(raws[str(AUDIT)]);c=json.loads(raws[str(CLOSURE)])
old={m[1].decode():m[0] for m in re.finditer(rb'(?m)^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',raws[str(OLD)])}
bodies=dict(old);bodies.update({n:b.encode() for n,b in a['high_additions'].items()})
seen=set()
def walk(n):
 if n in seen:return
 assert n in bodies,n
 seen.add(n)
 for k in re.findall(rb'"function":"([^"]+)"',bodies[n]):walk(k.decode())
walk('scalartype3294_command')
assert len(seen)==20
inherited={n:pin(bodies[n]) for n in seen if n not in a['high_additions']}
assert len(inherited)==7
assert all(c['rankn3227'][n]==v for n,v in inherited.items())
assert all(n not in a['high_changed'] and n not in a['high_additions'] for n in inherited)
wrapper=a['complete_selected_bodies']['command']['high'].encode()
alias=bodies['scalartype3294_previous_command']
normalized=alias.replace(b'fn scalartype3294_previous_command(',b'fn command(',1)
assert normalized==old['command']==a['complete_selected_bodies']['command']['common'].encode()
assert pin(wrapper)==dict(bytes=909,sha256='cf9a9d7fa7a19c030b958a5a0790c58be61efb1f958101153a927504d2af2ce9')
contract=dict(schema='heptatorch.scalartype.u64.routes.contract.v1',
 original_routes=pin(raws[str(BASIS)]),
 public_wrapper=dict(**pin(wrapper),body=wrapper.decode()),
 previous_alias=dict(**pin(alias),body=alias.decode()),
 normalized_original_command=dict(**pin(normalized),body=normalized.decode()),
 selected_handler='scalartype3294_command',previous_handler='scalartype3294_previous_command',
 selected_opcodes=[61100,61101],
 complete_scalar_closure={n:dict(**pin(bodies[n]),body=bodies[n].decode()) for n in sorted(seen)},
 source_evidence=dict(complete_high_parent=a['parents']['high'],complete_common_parent=a['parents']['common'],
 parent_diff=pin(raws[str(AUDIT)]),actual_common_closure=pin(raws[str(CLOSURE)]),
 independently_recovered_old_source=pin(raws[str(OLD)]),
 inherited_seven_complete_bodies_match_actual_common=inherited,
 high_parent_diff_preserves_all_seven=True),
 native_executed=False,Torch_executed=False)
OUT.mkdir(parents=True,exist_ok=False)
(OUT/'basis-routes-original.py').write_bytes(raws[str(BASIS)])
(OUT/'contract.json').write_text(json.dumps(contract,sort_keys=True,indent=2)+'\n')
# This is a checker fixture, not a claim that old2990 became qualified high3324.
fixture=dict(old);fixture.update({n:bodies[n] for n in seen});fixture['command']=wrapper;fixture['scalartype3294_previous_command']=alias
(OUT/'fixture-route-source.hepta').write_bytes(b'\n'.join(fixture[n] for n in sorted(fixture) if 'command' in n or 'dispatch' in n or n in seen))
assert all(p.read_bytes()==raws[str(p)] for p in (AUDIT,OLD,CLOSURE,BASIS))
print(json.dumps(dict(status='PASS_COMPLETE_ROUTE_CONTRACT_PREPARATION',output=str(OUT),contract=pin((OUT/'contract.json').read_bytes()),closure=len(seen),inherited=len(inherited),all_original_inputs_unchanged=True),sort_keys=True))
