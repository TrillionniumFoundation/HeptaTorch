"""Prepare the complete source-only copy/version plus phase64 derivation.

No native build, model, H process, or repository mutation is performed here.
"""
from pathlib import Path
import ast,copy,hashlib,importlib.util,json,types

HERE=Path(__file__).resolve().parent
WORK=HERE.parent
OUT=Path('/tmp/heptatorch-copy-materialization-prepared-v2')
ROOT=WORK/'root-copy-phase64-reuse-v1'
ORIGINAL=WORK/'sgd-original3043-performance-audit-v1/integration/MATERIALIZE_SOURCE110.v2.py'
BASE_DERIVE=WORK/'r54-smallint-classify-v1/materialize_derive.py'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
SOURCE=H+'/r54-smallint-classify-source-v1'
TARGET=H+'/r54-smallint-copy-phase64-source-v2'
PREFIX='source82/tools/current_runtime/source/'
RUNTIME=PREFIX+'runtime.hepta'
MANIFEST=PREFIX+'manifest.json'
PHASE_UNIT=PREFIX+'units/hardswish_inplace_math_r46_v1.hepta'

def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():need(p.read_bytes()==b,'immutable prepared '+n)
 else:p.write_bytes(b)
 return pin(b)
def step(a,b):
 return dict(offset=0,before_utf8=a.decode(),after_utf8=b.decode(),whole_before=pin(a),whole_after=pin(b))
def replace(s,a,b,steps):
 need(s.count(a)==1,'unique generator edit '+a[:70]);at=s.index(a);v=s[:at]+b+s[at+len(a):]
 steps.append(dict(offset=at,before_utf8=a,after_utf8=b,whole_before=pin(s.encode()),whole_after=pin(v.encode())))
 return v

def main():
 OUT.mkdir(exist_ok=True)
 spec=importlib.util.spec_from_file_location('copy_original_reconstruction',HERE/'BUILD_COPY_ENTRY.py')
 C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
 before,_=C.load_baseline()
 first=json.loads((HERE/'COMPLETE110_RELATION.json').read_bytes())
 second=json.loads((ROOT/'COMPLETE110_RELATION.json').read_bytes())
 need(first['all110_before']=={n:pin(b)for n,b in before.items()} and first['all110_after']==second['all110_before'],'complete two source relations join')
 after={n:(Path('/tmp/heptatorch-numeric-copy-phase64-v1/candidate')/n).read_bytes()for n in before}
 need({n:pin(b)for n,b in after.items()}==second['all110_after'],'entire combined110 output')
 changes=sorted(n for n in before if before[n]!=after[n]);need(len(changes)==6,'exact six changed members')
 phase=json.loads((ROOT/'RUNTIME_WHOLE_EDIT.json').read_bytes())['edits'][0]
 edits=copy.deepcopy(first['whole_file_edits'])+copy.deepcopy(first['client_edits'])
 edits.append(dict(path=RUNTIME,offset=phase['offset'],before_utf8=phase['before_utf8'],after_utf8=phase['after_utf8'],whole_before=phase['input'],whole_after=phase['output']))
 edits.append(dict(path=PHASE_UNIT,**step(before[PHASE_UNIT],after[PHASE_UNIT])))
 functions={}
 for name in ['rankn_to_copy_command','hardswish_inplace_phase64_r46_v1']:
  functions[name]=dict(before_utf8=C.function(before[RUNTIME],name)[1].decode(),after_utf8=C.function(after[RUNTIME],name)[1].decode())
 patch=dict(schema='heptatorch.r54.copy-entry-phase64.source-patch.v1',functions=functions,whole_file_edits=edits,
   all110_before={n:pin(b)for n,b in before.items()},all110_after={n:pin(b)for n,b in after.items()},
   manifest_before_utf8=before[MANIFEST].decode(),manifest_after_utf8=after[MANIFEST].decode(),
   changed_files={n:dict(before=pin(before[n]),after=pin(after[n]))for n in changes},
   independent_copy_relation=pin((HERE/'COMPLETE110_RELATION.json').read_bytes()),
   independent_phase64_relation=pin((ROOT/'COMPLETE110_RELATION.json').read_bytes()),
   qualification=dict(source_only=True,native=None,original65=None,reference=None,full_contract=False))
 patch_raw=enc(patch);put('PATCH_WITH_WHOLE_INVERSES.json',patch_raw)
 old_index=json.loads((HERE/'SOURCE_INDEX.json').read_bytes())
 q=dict(schema='r54.copy-entry-phase64.complete110-materialization-request.v1',parent=H,output=TARGET,staging=TARGET+'.staging',
   source_index=dict(path=SOURCE+'/SOURCE_INDEX.json',**pin((HERE/'SOURCE_INDEX.json').read_bytes())),
   origin_index=dict(path=SOURCE+'/ORIGIN_SOURCE_INDEX.json',**pin((HERE/'ORIGIN_SOURCE_INDEX.json').read_bytes())),
   member_map=dict(path=SOURCE+'/MEMBER_PATH_MAP.json',**pin((HERE/'MEMBER_PATH_MAP.json').read_bytes())),
   composition_index=dict(path=SOURCE+'/COMPOSITION_INDEX.json',**pin((HERE/'COMPOSITION_INDEX.json').read_bytes())),
   index_keys=sorted(old_index),limits=old_index['limits'],counts={k:old_index[k]for k in ('functions','blocks','instructions','unit_count','external_calls')},
   after_counts={k:second['new_summary'][k]for k in ('functions','blocks','instructions')},after_external_calls=26477,builder=pin(before['source82/tools/current_runtime/build.py']),patch=pin(patch_raw))
 packet=dict(request=q,patch_utf8=patch_raw.decode());packet_raw=enc(packet)
 need(len(packet_raw)<1048576,'unchanged one-MiB complete packet cap')
 derive=BASE_DERIVE.read_text();derive_steps=[]
 def change(a,b):
  nonlocal derive
  derive=replace(derive,a,b,derive_steps)
 change('heptatorch.r54.smallint-classify.source-patch.v1','heptatorch.r54.copy-entry-phase64.source-patch.v1')
 change('{"rankn_typed_classify_common_tensor","rankn_typed_classify_layout"}and len(patch["whole_file_edits"])==4','{"rankn_to_copy_command","hardswish_inplace_phase64_r46_v1"}and len(patch["whole_file_edits"])==6')
 change('old_raw=take(q["source_index"]);origin_raw=take(q["origin_index"]);map_raw=take(q["member_map"])','old_raw=take(q["source_index"]);origin_raw=take(q["origin_index"]);map_raw=take(q["member_map"]);composition_raw=take(q["composition_index"])')
 change('mapping["original_source_index"]==q["source_index"]and mapping["original_origin_index"]==q["origin_index"]','mapping["source_index"]==q["source_index"]and mapping["origin_index"]==q["origin_index"]')
 change('r["desktop"]==r["original"]==old[r["group"]][r["name"]]and r["original_put_fsync_and_full_readback"]is True and r["whole_utf8_roundtrip"]is True','r["after"]==old[r["group"]][r["name"]]')
 change('modified=dict(inputs);whole_steps=[]','composition=parse(composition_raw)\n need(composition["schema"]=="heptatorch.integrated-compat.source110.r53.v1"and composition["status"]=="PASS_INTEGRATED_SOURCE_ONLY"and composition["actual_source"]is True and composition["unit_count"]==64 and composition["limits"]==q["limits"]and composition["files"]=={n:pin(b)for n,b in inputs.items()}and composition["source_relation"]==old["composition"],"entire actual composition and complete110 input relationship")\n modified=dict(inputs);whole_steps=[]')
 change('and len(changed)==4,"only runtime/manifest/two units change"','and len(changed)==6,"only runtime/manifest/two units/two clients change"')
 old_abi='  need(bn==an and b["signatures"]==a["signatures"]and b["exports"]==a["exports"],"whole unchanged unit ABI/imports/ordered exports")\n  signatures.append(dict(name=bn,signatures=len(a["signatures"]),exports=len(a["exports"]),all_signatures_equal=True,ordered_exports_equal=True))'
 new_abi='  need(bn["name"]==an["name"]and bn["path"]==an["path"]and b["exports"]==a["exports"],"same original64 unit identity and ordered exports")\n  added=set(a["signatures"])-set(b["signatures"]);removed=set(b["signatures"])-set(a["signatures"])\n  need(not removed and all(a["signatures"][n]==v for n,v in b["signatures"].items()),"every original ABI preserved")\n  need(added==({"native_parameterized_leaky_phase"}if bn["name"]=="hardswish_inplace_math_r46_v1"else set()),"one exact phase64 provider import only")\n  signatures.append(dict(name=bn["name"],before_signatures=len(b["signatures"]),after_signatures=len(a["signatures"]),exports=len(a["exports"]),all_original_signatures_equal=True,ordered_exports_equal=True,added_imports=sorted(added)))'
 change(old_abi,new_abi)
 change('need(before_parsed["definitions"]["rankn_mixed_compare_admit"]==after_parsed["definitions"]["rankn_mixed_compare_admit"],"shared mixed comparison helper unchanged")','need(before_parsed["definitions"]["rankn_mixed_compare_admit"]==after_parsed["definitions"]["rankn_mixed_compare_admit"],"shared mixed comparison helper unchanged")\n for n in ("rankn_to_copy_tensor","cast_public_to_copy_r48_v1","rankn_minmax_command","rankn_index_select_admit","native_parameterized_leaky_phase"):\n  need(before_parsed["definitions"][n]==after_parsed["definitions"][n],"unchanged complete shared algorithm "+n)\n need(before_parsed["definitions"]["hardswish_inplace_phase64_r46_v1"].replace(b"fn hardswish_inplace_phase64_r46_v1(",b"fn native_parameterized_leaky_phase(",1)==before_parsed["definitions"]["native_parameterized_leaky_phase"],"entire original phase64 body equals same-signature provider")')
 change(' files={};out=q["output"];now={g:{}for g,d,c in GROUPS};relations=[];asts=[]',' before_external_calls=sum(sum(t.decode("ascii")in u["imports"]for body in u["definitions"].values()for t in builder.CALL.findall(body))for _,_,u in before_units)\n after_external_calls=sum(sum(t.decode("ascii")in u["imports"]for body in u["definitions"].values()for t in builder.CALL.findall(body))for _,_,u in after_units)\n need(before_external_calls==old["external_calls"]==26480 and after_external_calls==q["after_external_calls"]==26477,"complete64 imported call occurrences counted from every original/current body")\n del before_units,after_units,before_parsed,after_parsed,restored\n files={};out=q["output"];now={g:{}for g,d,c in GROUPS};relations=[];asts=[]')
 change('external_calls=old["external_calls"]','external_calls=after_external_calls')
 change('current_summary=after_summary,complete64_signature_relations=signatures','current_summary=after_summary,complete64_external_call_occurrences=dict(before=before_external_calls,after=after_external_calls),complete64_signature_relations=signatures')
 # Parsed copies are released only after every complete source check. Both
 # complete input/output byte dictionaries and every later reread remain.
 # Schema labels only: full population and all gates above remain explicit.
 for a,b in [('r54.smallint-classify.','r54.copy-entry-phase64.'),('all106_unchanged=True','all104_unchanged=True'),('unchanged_members=106','unchanged_members=104'),('changed_members=4','changed_members=6')]:
  need(a in derive,'declared schema/count edit');old=derive;derive=derive.replace(a,b);derive_steps.append(step(old.encode(),derive.encode()))
 put('DERIVE.py',derive.encode());put('DERIVE_FROM_SMALLINT_WHOLE_INVERSE.json',enc(dict(before=dict(**pin(BASE_DERIVE.read_bytes()),whole_utf8=BASE_DERIVE.read_text()),after=dict(**pin(derive.encode()),whole_utf8=derive),edits=derive_steps)))
 prepare_controller(derive,q,packet_raw,before,after)

def prepare_controller(derive,q,packet_raw,before,after):
 original=ORIGINAL.read_text();core=original[:original.index('def derive(read,packet):')]
 tail=original[original.index('class Reader:'):original.index('\nFROZEN=json.loads(')]
 tail=tail.replace('all113 inputs contain exact110 original members','all114 inputs contain exact110 original members')
 tail=tail.replace('source_members=110,changed_members=1,','source_members=110,changed_members=6,')
 tail=tail.replace('r54.matching-inspection.complete110-materialization-handoff.v1','r54.copy-entry-phase64.complete110-materialization-handoff.v1')
 template=core+derive+'\n'+tail
 ns=dict(__name__='_prepared_combined_materializer',__file__=str(OUT/'MATERIALIZE_SOURCE110.py'))
 exec(compile(template,'combined materializer template','exec'),ns);ns['FROZEN']=q
 old=json.loads((HERE/'SOURCE_INDEX.json').read_bytes());readmap={}
 for n in ['SOURCE_INDEX','ORIGIN_SOURCE_INDEX','MEMBER_PATH_MAP','COMPOSITION_INDEX']:
  readmap[SOURCE+'/'+n+'.json']=(HERE/(n+'.json')).read_bytes()
 for g,d,_ in ns['GROUPS']:
  for n,r in old[g].items():readmap[r['path']]=before[d+'/'+n]
 calls=[]
 def read(r):
  raw=readmap[r['path']];need(pin(raw)=={k:r[k]for k in ('bytes','sha256')},'local full source pin')
  calls.append(r);return raw
 files,proof=ns['derive'](read,json.loads(packet_raw))
 need(len(calls)==228 and len(proof['whole_input_rows'])==114,'two pure whole-read114 passes')
 need({n[10:]:pin(b)for n,b in files.items()if n.startswith('candidate/')}=={n:pin(b)for n,b in after.items()},'entire local produced candidate')
 expected={n:pin(b)for n,b in sorted(files.items())}
 const='\nFROZEN=json.loads('+repr(json.dumps(q,separators=(',',':')))+')\n'
 const+='PACKET_PIN='+repr(pin(packet_raw))+'\n'
 const+='EXPECTED_OUTPUTS=json.loads('+repr(json.dumps(expected,separators=(',',':')))+')\n'
 const+='if __name__=="__main__":main()\n'
 controller=(template+const).encode();ast.parse(controller);compile(controller,str(OUT/'MATERIALIZE_SOURCE110.py'),'exec')
 steps=[];cursor=original
 cursor=replace(cursor,original[original.index('def derive(read,packet):'):original.index('class Reader:')],derive+'\n',steps)
 old_tail=cursor[cursor.index('class Reader:'):cursor.index('\nFROZEN=json.loads(')]
 cursor=replace(cursor,old_tail,tail,steps)
 cursor=replace(cursor,cursor[cursor.index('\nFROZEN=json.loads('):],const,steps)
 need(cursor.encode()==controller,'entire controller reconstruction')
 restored=controller
 for e in reversed(steps):
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];need(pin(restored)==e['whole_after']and restored[at:at+len(b)]==b,'controller reverse exact step')
  restored=restored[:at]+a+restored[at+len(b):];need(pin(restored)==e['whole_before'],'controller reverse whole pin')
 need(restored==ORIGINAL.read_bytes(),'entire original39823 controller restored')
 before_tree=ast.parse(original);after_tree=ast.parse(controller)
 helpers=['need','pin','unique','parse','ordinary','fsync_dir','ident','whole','inverse','encoded','row','relative','metadata_inverse','Reader','write','publish','closed_tree']
 def source(raw,tree,name):
  n=next(n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name)
  return ''.join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
 helper_rows=[]
 for name in helpers:
  a=source(original,before_tree,name).encode();b=source(controller.decode(),after_tree,name).encode();need(a==b,'unchanged whole helper '+name);helper_rows.append(dict(name=name,**pin(a)))
 negatives=[]
 def refuse(name,p,readfn):
  try:ns['derive'](readfn,p)
  except (ValueError,KeyError,AssertionError) as e:negatives.append(dict(name=name,rejected=True,error_type=type(e).__name__,error=str(e)))
  else:raise AssertionError('negative accepted '+name)
 packet=json.loads(packet_raw)
 for name,edit in [('limit-change',lambda p:p['request']['limits'].__setitem__('image_bytes',16777217)),('missing-group-count',lambda p:p['request']['after_counts'].__setitem__('functions',4469)),('extra-packet-field',lambda p:p.__setitem__('unused',True)),('corrupt-patch',lambda p:p.__setitem__('patch_utf8',p['patch_utf8']+' '))]:
  p=copy.deepcopy(packet);edit(p);refuse(name,p,read)
 # Source corruption is tested against the actual pinned reader, including a
 # late client file, rather than granting synthetic outputs any qualification.
 for suffix in [RUNTIME,'source82/tools/current_runtime/source/units/scan3920v1_23.hepta','canonical-client14/heptatorch/_tensor.py']:
  target=SOURCE+'/candidate/'+suffix
  def badread(r,target=target):
   return readmap[r['path']]+(b' 'if r['path']==target else b'')
  refuse('whole-source-corruption:'+suffix,packet,badread)
 report=dict(status='PASS_LOCAL_COMPLETE110_SOURCE_PREPARATION_ONLY',input_rows=114,initial_and_final_pure_reads=228,
   output_members=len(files),source_members=110,changed_members=6,original_helpers=helper_rows,full_controller_inverse_steps=len(steps),
   original_limits=q['limits'],all64_original_gate=proof['original64_gate_executed'],before_counts=proof['before_counts'],after_counts=proof['after_counts'],
   whole114_source_bindings=proof['whole_input_rows'],local_negative_controls=negatives,whole_output_rows=expected,
   native_execution=False,H_execution=False,full_SOURCE_admission=None,native_image_bytes=None,machine_stack_qualification=None)
 old_launch_path=ORIGINAL.parent/'MATERIALIZATION_EXECUTION_ARGS.v2.json';old_launch_raw=old_launch_path.read_bytes();old_launch=json.loads(old_launch_raw);launch=copy.deepcopy(old_launch)
 launch.update(args=['-I','-S','-B','-c',controller.decode()],stdin=packet_raw.decode(),idempotency_key='r54-smallint-copy-phase64-source110-materialize-v2')
 need(set(launch)==set(old_launch)and {k for k in launch if launch[k]!=old_launch[k]}=={'args','stdin','idempotency_key'},'only whole code/stdin/key launch fields')
 need((launch['timeout_seconds'],launch['memory_max_bytes'],launch['nice'],launch['host'])==(35,268435456,19,'ai395'),'unchanged original materialization envelope')
 launch_raw=enc(launch);launch_inverse=ns['metadata_inverse'](old_launch_raw,launch_raw)
 for n,b in [('ORIGINAL_MATERIALIZE_SOURCE110.py',ORIGINAL.read_bytes()),('ORIGINAL_DERIVE.py',BASE_DERIVE.read_bytes()),
   ('MATERIALIZE_SOURCE110.py',controller),('REQUEST.json',enc(q)),('PACKET.json',packet_raw),('LOCAL_REPORT.json',enc(report)),
   ('EXPECTED_OUTPUTS.json',enc(expected)),('LOCAL_COMPLETE_PROOF.json',enc(proof)),
   ('CONTROLLER_WHOLE_INVERSE.json',enc(dict(before=dict(**pin(ORIGINAL.read_bytes()),whole_utf8=original),after=dict(**pin(controller),whole_utf8=controller.decode()),edits=steps))),
   ('ORIGINAL_MATERIALIZATION_LAUNCH.json',old_launch_raw),('MATERIALIZATION_LAUNCH.json',launch_raw),('MATERIALIZATION_LAUNCH_WHOLE_INVERSE.json',enc(launch_inverse))]:put(n,b)
 for n,b in files.items():
  if not n.startswith('candidate/'):put('expected/'+n,b)
 print(json.dumps(dict(controller=pin(controller),packet=pin(packet_raw),launch=pin(launch_raw),outputs=len(files),inputs=114,negative_controls=len(negatives),status=report['status']),sort_keys=True))

if __name__=='__main__':main()

