"""Compose original FE99 with explicit current NG source domains.

Four complete bodies in a labelled proof projection use their predecessor.
Their actual current domains are separately proved. This projection is never
a native source, build report, owner snapshot or numerical observation.
"""
from pathlib import Path
import hashlib,json,sys,types
HERE=Path(__file__).resolve().parent
def need(ok,message):
 if not ok:raise ValueError('NG complete original FE: '+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def module(p,raw,name):
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m;exec(compile(raw,str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
def prove_bodies(source,canonical,support,owner,tombstone,names,*,repository,bind=None):
 read=bind or(lambda p:Path(p).read_bytes());repository=Path(repository);fe=repository/'tools/current_runtime/retained800_owner_source_domains_v1';seen={}
 def full(path,digest=None):
  path=Path(path);b=read(path);need(digest is None or sha(b)==digest,'complete source input '+str(path));need(str(path)not in seen or seen[str(path)]==b,'source input stable');seen[str(path)]=b;return b
 prior=module(fe/'current_fe_domains.py',full(fe/'current_fe_domains.py','703ddf3459fb9dcf93fa6d6d602d9b3ed47959feadd950f19abff13e6d9b2de6'),'NG_previous_complete_FE_entry')
 S=module(fe/'basis-fe97/source_domains.py',full(fe/'basis-fe97/source_domains.py','6951c70777373d16718cbc0628d09e998abed79a567506fe03edebad2dc6aa72'),'NG_original_full_FE_package')
 raw,guard_inverse,P,G,E=S.package(full)
 release=module(HERE/'fe_release_ng.py',full(HERE/'fe_release_ng.py'),'NG_current_FE_release')
 capacity=module(HERE/'fe_capacity_ng.py',full(HERE/'fe_capacity_ng.py'),'NG_current_FE_capacity')
 previous=full(HERE/'basis/previous-runtime.hepta',release.PREVIOUS)
 need(sha(source)==release.SOURCE and sha(canonical)==release.CANONICAL,'whole current and canonical sources')
 A,O,C=S.functions(source),S.functions(previous),S.functions(canonical)
 need((len(A),len(O),len(C))==(3747,3632,800),'complete three source populations')
 predecessor=prior.prove_bodies(previous,canonical,support,owner,tombstone,names,bind=full)
 requested=S.selected_names(owner,tombstone);need(sorted(set(names))==requested and len(requested)==99,'original entire99 population')
 selected=set(requested)-S.LEAVES;delta=('dtype_original_graph_node_release','gradient_unbind','storage_capacity','tensor_row_release')
 need(sorted(n for n in selected if A[n]!=O[n])==list(delta),'exact four selected NG changes')
 changed=sorted(n for n in selected if A[n]!=C[n]);need(changed==sorted(S.CHANGED+['gradient_unbind','storage_capacity']),'current eleven versus canonical800 changes')
 linked=S.functions(support);need(len(linked)==18,'complete original rounding unit')
 def closure(bodies):
  todo=list(requested);done=set()
  while todo:
   n=todo.pop()
   if n in done:continue
   need(n in bodies or n in S.LEAVES,'every transitive callee physically present '+n);done.add(n);todo.extend(S.calls(bodies[n]if n in bodies else linked[n]))
  return done
 old_closure,new_closure=closure(O),closure(A)
 need(len(old_closure)==459 and len(new_closure)==495 and old_closure<=new_closure,'entire495 current closure, all459 original callees retained')
 for sub in predecessor['actual_pure_subtrees_without_descriptor_constructors'].values():
  for n in sub:
   if n in O:need(A[n]==O[n],'whole original pure no-constructor subtree '+n)
 projection=dict(A);inverses={}
 for n in delta:
  projection[n]=O[n];inverses[n]=S.whole_edits(O[n],A[n])
 capture=dict(actual={n:dict(body=b.decode(),bytes=len(b),sha256=sha(b),calls=S.calls(b))for n,b in projection.items()},fe_names=requested,fe_contract=owner,tombstone_contract=tombstone)
 E.configure(capture,C,G,P);rest=E.run_all()
 controls=module(fe/'basis-fe97/corruption_controls.py',raw['corruption_controls.py'],'NG_original_complete18_FE_controls')
 negatives=controls.run(capture,C,P.load_guard,P,raw['engine.py'])
 need(negatives['count']==18 and negatives['all_rejected'],'all18 original controls on labelled source projection')
 general=full(repository/'tests/tensor_to_frozen35_accounting/owner672_general.py',release.GENERAL)
 release_proof=release.prove(source,previous,canonical,G,E,owner,tombstone,general)
 original_predicate=full(HERE/'basis/fe-owner-predicate.py','6723a7991039ae474409dbb7e482e2490af9a4d9e71117d7e5eff776fd7ed54c')
 capacity_proof=capacity.prove(A,O,G,original_predicate)
 for p,b in seen.items():need(read(Path(p))==b,'complete helper inputs unchanged after proof')
 return dict(schema='heptatorch.original35.NG.complete-composed-FE99-source.v1',status='PASS_COMPLETE_CURRENT_FE99_SOURCE_GATE_ONLY',
  actual_source=dict(bytes=len(source),sha256=sha(source)),actual_functions=3747,canonical_functions=800,selected_functions=99,aggregate_functions=97,linked_support_functions=2,
  changed_body_count=11,changed_selected_functions={n:dict(bytes=len(A[n]),sha256=sha(A[n]))for n in changed},
  actual_complete_selected_closure={n:dict(bytes=len(A[n]if n in A else linked[n]),sha256=sha(A[n]if n in A else linked[n]),calls=S.calls(A[n]if n in A else linked[n]))for n in sorted(new_closure)},
  preceding_source_subproof=predecessor,explicit_four_body_source_projection=dict(functions=list(delta),whole_body_inverses=inverses,original_engine_unchanged=True,rest_of_current_source_unchanged=True,production_source_modified=False),
  remaining_original_engine_proof=rest,all18_original_controls=negatives,current_release_and_unbind=release_proof,current_no_growth_capacity=capacity_proof,
  original_full84_descriptor_and_three_constructor_contract_unchanged=True,original_bounds=dict(max_steps=4096,max_depth=128,maximum_leaves=64,maximum_attempts=255),
  original_guard_derivation=guard_inverse,source_inputs={p:dict(bytes=len(b),sha256=sha(b))for p,b in sorted(seen.items())},
  current_actual_bodies_passed_to_original_engine=False,explicit_compositional_source_projection=True,native_execution_performed=False,Torch_executed=False,original_numeric_predicates_still_required=True,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
