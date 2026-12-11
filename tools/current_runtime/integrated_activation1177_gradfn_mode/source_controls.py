#!/usr/bin/env python3
"""Complete-source and semantic controls for explicit grad_fn observation.
These controls interpret actual HIA. They do not confer compiler or native credit.
"""
import copy,importlib.util,json,lzma,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def rejected(fn):
 try:fn()
 except (ValueError,AssertionError,KeyError,TypeError,IndexError,SyntaxError) as e:
  return dict(type=type(e).__name__,message=str(e))
 return None
def save(path,value):
 with Path(path).open("x") as f:json.dump(value,f,sort_keys=True,indent=2);f.write("\n")
def variants(p,candidate):
 bodies=p.bodies(candidate);getter=bodies["inspect_command"]
 yield "getter/removed",candidate.replace(getter,b"",1),True,None
 yield "getter/duplicate",candidate+getter,True,None
 sites=[
 ("mode/no-real-refresh","inspect_command",b'call(rs,rh) {"function":"to_view_public"}',b'call(rs,rh) {"function":"public_node"}',False,"both"),
 ("mode/metadata-implicitly-refreshes","inspect_command",b'compare.eq(cm,c_one)',b'compare.le(cm,c_one)',False,"both"),
 ("mode/wrong-opcode","inspect_command",b'gm_thirteen:u64 = const() {"value":13}',b'gm_thirteen:u64 = const() {"value":12}',False,"both"),
 ("mode/inverted-opcode","inspect_command",b'compare.eq(gm_opcode,gm_thirteen)',b'compare.ne(gm_opcode,gm_thirteen)',False,"both"),
 ("mode/wrong-argument-word","inspect_command",b'm_sixteen:u64 = const() {"value":16}',b'm_sixteen:u64 = const() {"value":24}',False,"both"),
 ("mode/reversed-invalid-domain","inspect_command",b'compare.gt(m_mode,m_one)',b'compare.lt(m_mode,m_one)',False,"history"),
 ("mode/wrong-refusal-status","inspect_command",b'i_bad_mode:u64 = const() {"value":4}',b'i_bad_mode:u64 = const() {"value":7}',False,"history"),
 ("mode/invalid-handle-priority","inspect_command",b'call(gs,g_handle) {"function":"public_node"}',b'call(gs,g_handle) {"function":"resolve_handle"}',False,"history"),
 ("mode/prefix-handle-corrupted","inspect_command",b'g_handle:u64 = call(gs,g_raw) {"function":"resolve_handle"}',b'g_handle:u64 = int.add.wrap(g_raw,g_raw)',False,"history"),
 ("mode/accepts-entire-u64-domain","inspect_command",b'm_one:u64 = const() {"value":1}',b'm_one:u64 = const() {"value":18446744073709551615}',False,"history"),
 ("mode/rejects-explicit-getter","inspect_command",b'compare.gt(m_mode,m_one)',b'compare.ge(m_mode,m_one)',False,"both"),
 ("getter/call-arity","inspect_command",b'call(rs,rh) {"function":"to_view_public"}',b'call(rs) {"function":"to_view_public"}',True,None),
 ("getter/unknown-function","inspect_command",b'"function":"to_view_public"',b'"function":"missing_explicit_getter"',True,None),
 ("getter/free-entry-value","inspect_command",b'call(rs,rh) {"function":"to_view_public"}',b'call(v2,rh) {"function":"to_view_public"}',True,None),
 ("history/reversed-epoch","to_view_refresh",b'v136:bool = compare.eq(v135,v132)',b'v136:bool = compare.ne(v135,v132)',False,"history"),
 ("history/wrong-graph","to_view_refresh",b'v228:u64 = const() {"value":44}',b'v228:u64 = const() {"value":16}',False,"history"),
 ("history/self-edge","to_view_refresh",b'call(v220,v221,v228,v223,v229)',b'call(v220,v221,v228,v221,v229)',False,"history"),
 ("history/stale-epoch","to_view_refresh",b'call(v240,v250,v246)',b'call(v240,v250,v249)',False,"history"),
 ("history/rebind-current","history_rebind_captured_edges",b'call(v311,v321,v313)',b'call(v311,v321,v312)',False,"history"),
 ("history/bump-Version","to_view_refresh",b'"function":"tversion"',b'"function":"bump_version"',False,"history")]
 for label,name,before,after,parse,semantic in sites:
  body=bodies[name];p.need(body.count(before)==1,"one actual semantic site: "+label)
  yield label,candidate.replace(body,body.replace(before,after,1),1),parse,semantic
def observer_controls(p,output):
 a=load(HERE/"observer_adapter.py","gradfn_control_observer_adapter")
 m=json.loads(p.read(HERE/"observer-inputs.json"));files={}
 for path,row in m["fixture_inputs"].items():
  raw=p.read(Path(path),row["sha256"]);p.need(len(raw)==row["bytes"],"whole original observer/reference input");files[path]=raw
 originals={k:files[v] for k,v in m["original_roles"].items()}
 paths,proof=a.prepare(originals,output/"derived-readers");rows=[]
 for role in a.PINS:
  original=originals[role];derived=paths[role].read_bytes();entry=proof["readers"][role]
  support=proof["readers"]["support"]["derived_sha256"]
  p.need(a.verify_generated(role,original,derived,entry,support),"positive complete reader re-admission")
  candidates=[
   ("changed-original",original+b"\n",derived,entry),
   ("changed-derived",original,derived+b"\n",entry),
   ("changed-proof",original,derived,dict(entry,assertions_or_expectations_modified=True))]
  if a.AFTER in derived:candidates.append(("removed-explicit-mode",original,derived.replace(a.AFTER,a.BEFORE,1),entry))
  if b"assert " in derived:candidates.append(("changed-comparison",original,derived.replace(b"assert ",b"assert False and ",1),entry))
  for label,old,new,e in candidates:
   refusal=rejected(lambda:a.verify_generated(role,old,new,e,support))
   p.need(refusal is not None,"production reader admission rejects "+role+"/"+label)
   rows.append(dict(role=role,label=label,original_sha256=p.sha(old),derived_sha256=p.sha(new),refusal=refusal))
 # This exercises the actual post-legacy-admission adapter on all original files.
 frozen=Path(m["original_frozen"]);configuration=json.loads(files[str(frozen/"configuration.json")])
 dependencies={k:Path(v) for k,v in m["dependency_paths"].items()}
 bind_reads={}
 def bind(path,pin=None):
  path=Path(path);raw=p.read(path,pin);bind_reads[str(path)]=dict(bytes=len(raw),sha256=p.sha(raw));return raw
 applied=output/"apply";applied.mkdir();observer=object()
 cfg,target,deps,same_observer=a.apply(configuration,frozen,dependencies,observer,applied,bind)
 p.need(same_observer is observer and set(deps)==set(dependencies),"all original dependencies and actual observer retained")
 restored_cfg=copy.deepcopy(cfg);restored_cfg["fixed_dependencies"]["replay_direct_view14.py"]=configuration["fixed_dependencies"]["replay_direct_view14.py"]
 p.need(restored_cfg==configuration,"configuration changed only the complete support identity")
 p.need(cfg["expected_cases"]==76 and [s["cases"] for s in cfg["suites"]]==[26,32,14,4],"all original counts and order retained")
 proof2=json.loads((applied/"explicit-gradfn-observers/derivation.json").read_bytes())
 p.need(proof2==proof,"the executable adapter uses exactly the independently derived readers")
 changed={a.PINS[k][0]:k for k in a.PINS if k!="support"}
 for path in sorted(frozen.iterdir()):
  old=files[str(path)];new=(target/path.name).read_bytes()
  if path.name in changed:
   role=changed[path.name];p.need(a.verify_generated(role,old,new,proof["readers"][role],proof["readers"]["support"]["derived_sha256"]),"whole executable reader inverse")
  elif path.name not in ("configuration.json","source-manifest.json"):p.need(new==old,"all unchanged frozen payload bytes")
 p.need((target/"original-source-manifest.json").read_bytes()==files[str(frozen/"source-manifest.json")],"entire admitted original manifest retained")
 for path,row in m["fixture_inputs"].items():p.need(p.read(Path(path),row["sha256"])==files[path],"all original observer and complete reference files unchanged")
 result=dict(status="PASS_OBSERVER_API_MAPPING_SOURCE_ONLY",readers=5,negative_controls=len(rows),rows=rows,
  derivation=proof,all_76_cases_and_expectations_unchanged=True,original_reference_files={k:m["fixture_inputs"][v] for k,v in m["reference_observations"].items()},
  actual_apply_output=str(applied),actual_apply_input_bindings=bind_reads,native_executed=False,Torch_executed=False)
 save(output/"observer-controls.json",result);return result
def check(p,parent,candidate,output):
 output=Path(output);output.mkdir(parents=True,exist_ok=False)
 p.need(p.construct(parent)==candidate and p.recover_parent(candidate)==parent,"positive whole source inverse")
 parsed=p.generic_parse(candidate)
 history=load(HERE/"history_model.py","explicit_getter_controls_actual_history")
 case804=load(HERE/"case804_model.py","explicit_getter_controls_actual_case804")
 positive=history.check(p,candidate,output/"positive-history.json")
 original804=case804.check(p,candidate,output/"positive-case804.json")
 p.need(positive["original_physical_owner_cases"]==15 and positive["extra_route_and_error_controls"]==19,"all original15 and19 complete route/error controls")
 p.need(original804["original_frames"]==56 and original804["plain_metadata_frames"]==16,"complete original804 frame census")
 rows=[];seen=set()
 for index,(label,raw,parse,semantic) in enumerate(variants(p,candidate)):
  p.need(p.sha(raw) not in seen and raw!=candidate,"distinct complete corrupted source");seen.add(p.sha(raw))
  packed=lzma.compress(raw,format=lzma.FORMAT_XZ,preset=0);p.need(lzma.decompress(packed)==raw,"entire mutant retained")
  path=output/("%02d-mutant.xz"%index);path.write_bytes(packed)
  inverse=rejected(lambda:p.recover_parent(raw));projection=rejected(lambda:p.verify_parent(parent,raw))
  p.need(inverse is not None and projection is not None,"both complete production gates reject "+label)
  parser=rejected(lambda:p.generic_parse(raw)) if parse else None
  if parse:p.need(parser is not None,"original ABI/global SSA rejects "+label)
  modeled=rejected(lambda:history.check(p,raw)) if semantic else None
  if semantic:p.need(modeled is not None,"actual original15 HIA model rejects "+label)
  old804=rejected(lambda:case804.check(p,raw)) if semantic=="both" else None
  if semantic=="both":p.need(old804 is not None,"actual original804 HIA model rejects "+label)
  rows.append(dict(label=label,sha256=p.sha(raw),bytes=len(raw),archive=str(path),archive_sha256=p.sha(packed),
   inverse_refusal=inverse,projection_refusal=projection,ABI_or_SSA_refusal=parser,history_model_refusal=modeled,case804_model_refusal=old804))
 p.need(len(rows)==22,"all22 declared complete corrupted sources")
 adapter=observer_controls(p,output)
 result=dict(status="PASS_LOCAL_SOURCE_AND_OBSERVER_CONTROLS_ONLY",source_sha256=p.sha(candidate),functions=p.FUNCTIONS,
  corrupted_candidates=len(rows),production_refusals=2*len(rows),rows=rows,
  actual_history_model=positive,actual_case804_model=original804,observer_controls=adapter,
  native_executed=False,compiler_executed=False,Torch_executed=False,original76_native_pass_claimed=False,
  whole_packet_native_rollback_executed=False,complete_original800_source_admission_is_separate=True)
 save(output/"report.json",result);return result
