from pathlib import Path
import ast,hashlib,json
W=Path(__file__).resolve().parent
R=W/'repository'
OLD=R/'tests/f64_retained_optimizer_v3'
BASE=R/'tests/f64_retained_optimizer_v2'
SHARED=R/'tests/current3168_native_v1'
NEW=R/'tests/f64_retained_optimizer_union3168_v1'
NEW.mkdir(exist_ok=False)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def apply(raw,edits,label):
 text=raw.decode()
 for a,b,n in edits:
  assert text.count(a)==n and b not in text,(label,a,text.count(a),n)
  text=text.replace(a,b)
 inverse=text
 for a,b,n in reversed(edits):
  assert inverse.count(b)==n;inverse=inverse.replace(b,a)
 assert inverse.encode()==raw
 return text,dict(original=pin(raw),effective=pin(text.encode()),whole_original_source_inverse=True,label=label,edits=[dict(before=a,after=b,count=n) for a,b,n in edits])
def literal_edits(raw):
 tree=ast.parse(raw)
 item=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='edits' for t in n.targets))
 expression=ast.get_source_segment(raw.decode(),item.value.args[0])
 return expression,json.loads(ast.literal_eval(expression))
old_binding=(OLD/'binding.py').read_bytes()
binding_literal,edits=literal_edits(old_binding)
changes={
 'Complete parameter-NaN cold admission':'Complete union3168 cold admission',
 'tests/current_sgd_parameter_nan_native_v1':'tests/current3168_native_v1',
 'heptatorch.retained96.parameter-nan.complete-native-source-lock.v1':'heptatorch.retained96.union3168.complete-native-source-lock.v1',
 'retained96_complete_parameter_nan_binding':'retained96_complete_union3168_binding',
 'whole seven-layer shared bodies, without edits':'whole fifteen-parent union bodies, without edits',
 'bytes=10303788':'bytes=10356583',
 'one entire actual parameter-NaN candidate':'one entire actual union3168 candidate',
 'same actual parameter-NaN image in complete shared admission':'same actual union3168 image in complete shared admission',
 'heptatorch.retained96.parameter-nan.complete-admission.v1':'heptatorch.retained96.union3168.complete-admission.v1',
 'all_seven_paired_build_inverses_preserved=True':'all_complete_union_paired_build_inverses_preserved=True',
}
new=[]
for a,b,n in edits:
 for x,y in changes.items():b=b.replace(x,y)
 new.append((a,b,n))
old_effective,_=apply((BASE/'binding.py').read_bytes(),edits,'previous entire consumer')
effective,consumer_proof=apply((BASE/'binding.py').read_bytes(),new,'entire original consumer with complete union admission')
outer_edits=[('derive_path=ROOT_BEFORE/"tests/current_sgd_parameter_nan_native_v1/derive.py"','derive_path=ROOT_BEFORE/"tests/current3168_native_v1/derive.py"',1),(binding_literal,repr(json.dumps(new)),1),(repr(pin(old_effective.encode())),repr(pin(effective.encode())),1)]
outer_source,binding_proof=apply(old_binding,outer_edits,'entire frozen v3 binding wrapper')
def wrap(name,original,edits,source,binding=False):
 head='''"""Whole previous retained96 source; explicit union3168 admission only."""
import json,hashlib
from pathlib import Path
_UNION_HERE=Path(__file__).resolve().parent
_UNION_ROOT=_UNION_HERE.parents[1]
_UNION_ORIGINAL=_UNION_ROOT/%r
_union_derive_path=_UNION_ROOT/"tests/current3168_native_v1/derive.py"
_union_derive={}
_union_derive_raw=_union_derive_path.read_bytes()
if dict(bytes=len(_union_derive_raw),sha256=hashlib.sha256(_union_derive_raw).hexdigest())!=%r:raise ValueError("complete shared strict source derivation")
exec(compile(_union_derive_raw,str(_union_derive_path),"exec",dont_inherit=True,optimize=0),_union_derive)
_union_raw=_UNION_ORIGINAL.read_bytes()
_union_derive["need"](_union_derive["pin"](_union_raw)==%r,"entire frozen parameter-NaN consumer wrapper")
_union_text,_union_proof=_union_derive["apply"](_union_raw,json.loads(%r),"whole retained96 union3168 %s")
_union_derive["need"](_union_derive["pin"](_union_text.encode())==%r and _UNION_ORIGINAL.read_bytes()==_union_raw,"entire previous source inverse")
'''%(str((OLD/name).relative_to(R)),pin((SHARED/'derive.py').read_bytes()),pin(original),json.dumps(edits),name,pin(source.encode()))
 if binding:return head+'''exec(compile(_union_text,str(_UNION_ORIGINAL)+":complete-union3168","exec",dont_inherit=True,optimize=0),globals())
BINDING_DERIVATION["complete_parameter_nan_consumer_wrapper_inverse"]=_union_proof
'''
 return head+'''_union_scope=dict(__name__="retained96_union3168_source_preflight",__file__=str(_UNION_HERE/"native_preflight.py"))
exec(compile(_union_text,str(_UNION_ORIGINAL)+":complete-union3168","exec",dont_inherit=True,optimize=0),_union_scope)
DERIVATION=dict(complete_previous_wrapper_inverse=_union_proof,complete_original_preflight=_union_scope["DERIVATION"])
main=_union_scope["main"]
if __name__=="__main__":main()
'''
(NEW/'binding.py').write_text(wrap('binding.py',old_binding,outer_edits,outer_source,True))
unchanged={}
for name in ('adapter.py','engine.py','run.py','gate_stage.py'):
 raw=(OLD/name).read_bytes();(NEW/name).write_bytes(raw);unchanged[name]=pin(raw)
pre=(OLD/'native_preflight.py').read_bytes();literal,pe=literal_edits(pre)
pn=[(a,b.replace('heptatorch.retained96.parameter-nan.complete-source-check.v1','heptatorch.retained96.union3168.complete-source-check.v1'),n) for a,b,n in pe]
po,_=apply((BASE/'native_preflight.py').read_bytes(),pe,'complete previous preflight')
ps,_=apply((BASE/'native_preflight.py').read_bytes(),pn,'whole original preflight with explicit union schema')
px=[(literal,repr(json.dumps(pn)),1),(repr(pin(po.encode())),repr(pin(ps.encode())),1)]
pxs,pproof=apply(pre,px,'whole previous v3 source-preflight wrapper')
(NEW/'native_preflight.py').write_text(wrap('native_preflight.py',pre,px,pxs))
derivation=dict(schema='heptatorch.retained96.union3168.whole-source-derivations.v1',whole_previous_binding_wrapper=binding_proof,whole_original_consumer_binding=consumer_proof,whole_previous_preflight_wrapper=pproof,unchanged_previous_complete_files=unchanged,Model_lifetime_reference_population_and_all_protocol_predicates_unchanged=True,original_run_effective=dict(bytes=7278,sha256='07463afb4279269b353084744d90a6507548f941034f12b4838447a4fd05ae3e'),engine_effective=dict(bytes=13141,sha256='f66c58c674d4a7a356984f995423c3628a346f860f9fed6330438951bc5c368c'),all_original_resources_unchanged=True)
(NEW/'derivations.json').write_text(json.dumps(derivation,indent=2,sort_keys=True)+'\n')
(NEW/'README.md').write_text('''# Complete retained optimizer96 on union3168

This independent consumer executes every original96 case on the final union3168 image. The original Model, lifetime, reference reader, requests, raw replay, numerical comparisons, Owner tables, resource thresholds and release checks remain unchanged. The complete run, engine, adapter and resource wrapper are byte-identical to the frozen parameter-NaN successor. No earlier image qualification transfers.

The shared current3168_native_v1 module reads both original cold trees and all fifteen whole parent inputs. Every candidate path must equal the actual path recorded by the paired build. The physical reference remains the original tests/f64_retained_optimizer_v2 producer and its exact admitted output; this adapter neither renames nor recollects it.

The checked-in shared profile is pending. This draft also leaves the candidate ELF unset, so numerical execution is blocked until the complete actual shared readback supplies a separately frozen execution profile and true ELF identity. Source-only checks do not confer numerical qualification.

The original3150 88-pass/8-failure results, whole raw diagnostic and independent parameter-NaN repair execution remain separate. All96 native sessions and all original raw replay predicates must run on this same union ELF before qualification.
''')
spec=json.loads((OLD/'native-source-lock.json').read_bytes())
spec.update(schema='heptatorch.retained96.union3168.complete-native-source-lock.v1',candidate_source=dict(bytes=10356583,sha256='d3d3815178172ee96f92abf9bfb8eac4462a744469c4b09ba7c9c385dc2d4a09'),candidate_ELF=None,candidate_ELF_observed=False,candidate_basis_commit='a4832b3a60882b8a78d35a0e05def69e3217abd3',shared_immutable_commit='a4832b3a60882b8a78d35a0e05def69e3217abd3',shared_effective_binding=pin((W/'shared-effective/binding.py').read_bytes()),shared_effective_pair=pin((W/'shared-effective/paired_readback.py').read_bytes()))
for p in sorted(SHARED.iterdir()):
 if p.is_file():spec['shared_static_sources'][str(p.relative_to(R))]=pin(p.read_bytes())
for p in sorted(OLD.iterdir()):
 if p.is_file():spec['original_consumer_sources'][str(p.relative_to(R))]=pin(p.read_bytes())
spec['own_sources']={p.name:pin(p.read_bytes()) for p in sorted(NEW.iterdir()) if p.is_file()}
(NEW/'native-source-lock.json').write_text(json.dumps(spec,indent=2,sort_keys=True)+'\n')
for p in NEW.glob('*.py'):compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0)
summary=dict(status='PASS_WHOLE_SOURCE_GENERATION_ONLY',files={str(p.relative_to(R)):pin(p.read_bytes()) for p in sorted(NEW.iterdir()) if p.is_file()},complete_binding=pin(effective.encode()),complete_shared_binding=spec['shared_effective_binding'],complete_shared_pair=spec['shared_effective_pair'],actual_qualification=False,execution_profile_pending=True)
(W/'generation-report.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
print(json.dumps(summary))
