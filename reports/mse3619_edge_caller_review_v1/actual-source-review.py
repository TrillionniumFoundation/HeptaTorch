from pathlib import Path
import hashlib,json,importlib.util
base=Path('/tmp/heptatorch-mse-gradient-hooks-v1/package')
source=Path('/tmp/heptatorch-mse-gradient-hooks-v1/actual-source-v1/aggregate.hepta')
out=Path('/tmp/heptatorch-mse3619-edge-caller-review-v1');out.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def mod(name):
 s=importlib.util.spec_from_file_location('mse_edges_'+name.replace('-','_'),base/name);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
raw=source.read_bytes();assert pin(raw)==dict(bytes=11677305,sha256='e2941f12d913f46fab22b872a1e0ff2c26e9d29a7cbe48828bfe820869f38195')
C=mod('basis-call-checker.py');S=mod('basis-source-checker.py');B=mod('basis-dense-builder.py');old=C.functions(raw.decode())
body=old['mse3608_backward'].encode();assert pin(body)==dict(bytes=3049,sha256='4d6823447dbff7d3547e66473615fae67bd7042133b9fb4f6f13fa448a30bfdc')
changes=[]
for before,after in [
 ('  m39:u64 = call(element_s,element_a,m25,m37) {"function":"gadd"}\n','  m39:u64 = call(element_s,element_a,m25,m37) {"function":"incoming_gadd_first"}\n'),
 ('  m40:u64 = call(element_s,element_b,m26,m38) {"function":"gadd"}\n','  m40:u64 = call(element_s,element_b,m26,m38) {"function":"incoming_gadd_second"}\n')]:
 assert body.count(before.encode())==1
 body=body.replace(before.encode(),after.encode(),1);changes.append(dict(before=before,after=after,count=1))
restored=body
for step in reversed(changes):
 assert restored.count(step['after'].encode())==1;restored=restored.replace(step['after'].encode(),step['before'].encode(),1)
assert restored==old['mse3608_backward'].encode()
new=dict(old);new['mse3608_backward']=body.decode();calls=C.check_calls(old,new);S.check_function('mse3608_backward',body)
candidate=raw.replace(old['mse3608_backward'].encode(),body,1);assert candidate.replace(body,restored,1)==raw
parsed=B.parse_source(candidate);assert len(parsed['definitions'])==3619 and all(parsed['definitions'][n]==v.encode() for n,v in old.items() if n!='mse3608_backward')
proof=dict(schema='heptatorch.mse-edge-caller.whole-inverse.v1',source=pin(raw),candidate=pin(candidate),original=pin(restored),derived=pin(body),function='mse3608_backward',edits=changes,whole_body_forward_inverse=True,whole_parent_inverse=True,functions=3619,other_functions_unchanged=3618,complete_call_ABI_and_DAG=calls,strict_parser=True,per_function_check=True,native=False,Torch=False)
(out/'basis-mse3608_backward.hepta').write_bytes(restored);(out/'mse3608_backward.hepta').write_bytes(body);(out/'whole-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
names=['gadd','incoming_gadd','incoming_gadd_first','incoming_gadd_second','gradient_prepare','gradient_finish','gradient_parent_count','gradient_parent_at','graph_parent_at','graph_edge_enabled','mse3608_bindex','bshape','gradient_direct','incoming_describe','incoming_obeys_contract','incoming_construct','toggle_previous_incoming_construct','incoming_address','incoming_adopt_gradient','gradient_accumulate','dview_input_maybe_overlap','is_dense']
deps=dict(source=pin(raw),functions={n:dict(pin(old[n].encode()),body=old[n]) for n in names})
(out/'complete-support-functions.json').write_text(json.dumps(deps,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:proof[k] for k in ['source','candidate','original','derived','whole_body_forward_inverse','whole_parent_inverse','functions','other_functions_unchanged']}))

