"""Construct exact smallint original64 machine inputs from genuine original65 records.

The factory checks fixed metadata and durable process records. Machine-frame,
stack, compiler, linker and native execution remain separate. All outputs are
returned as complete bytes; this module creates no files or child processes.
"""
import ast,copy,hashlib,json,re,types,zlib
from pathlib import Path
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
CONTROL=H+'/r54-smallint-machine-readback-controls-v1'
OUTPUT=H+'/r54-smallint-machine-readback-actual-v1'
COLD=H+'/r54-smallint-classify-supervised65-actual-v1'
COLD_CONTROL=H+'/r54-smallint-classify-supervised65-controls-v1'
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in('bytes','sha256')}
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,'duplicate JSON key');d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def exact_row(r,path=None):
 need(type(r)is dict and set(r)=={'path','bytes','sha256'}and type(r['path'])is str
      and Path(r['path']).is_absolute()and '..'not in Path(r['path']).parts
      and type(r['bytes'])is int and r['bytes']>=0 and type(r['sha256'])is str
      and re.fullmatch('[0-9a-f]{64}',r['sha256'])is not None,'exact whole artifact row')
 if path is not None:need(r['path']==path,'one fixed artifact path')
 return r
def replacement(raw,a,b,label):
 need(type(a)is bytes and type(b)is bytes and a and a!=b and raw.count(a)==1,'unique whole source edit '+label)
 offset=raw.index(a);out=raw[:offset]+b+raw[offset+len(a):]
 return out,dict(label=label,offset=offset,before_utf8=a.decode(),after_utf8=b.decode(),input=pin(raw),output=pin(out))
def source_inverse(before,after,edits,schema):
 v=before
 for e in edits:
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset']
  need(pin(v)==e['input']and v[at:at+len(a)]==a,'whole forward input')
  v=v[:at]+b+v[at+len(a):];need(pin(v)==e['output'],'whole forward output')
 need(v==after,'entire forward source')
 for e in reversed(edits):
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset']
  need(pin(v)==e['output']and v[at:at+len(b)]==b,'whole reverse input')
  v=v[:at]+a+v[at+len(b):];need(pin(v)==e['input'],'whole reverse output')
 need(v==before,'every original source byte')
 return dict(schema=schema,before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),edits=edits,whole_forward_and_reverse=True)
def replay_adaptation(original,candidate,change):
 need(change['before']==pin(original)and change['after']==pin(candidate),'complete machine adaptation endpoints')
 v=original
 for e in change['replacements']:
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();need(v.count(a)==1,'unique full machine forward');v=v.replace(a,b,1)
 need(v==candidate,'all machine bytes forward')
 for e in reversed(change['replacements']):
  a,b=e['before_utf8'].encode(),e['after_utf8'].encode();need(v.count(b)==1,'unique full machine reverse');v=v.replace(b,a,1)
 need(v==original,'all original machine bytes recovered')
 for r in change['preserved_blocks']:
  a,b=r['start_utf8'].encode(),r['end_utf8'].encode()
  need(original.count(a)==original.count(b)==candidate.count(a)==candidate.count(b)==1,'unique machine computation boundaries')
  x=original[original.index(a):original.index(b)];y=candidate[candidate.index(a):candidate.index(b)]
  need(x==y and pin(x)==r['identity'],'unchanged complete original machine algorithm')
 need(len(change['preserved_blocks'])==4,'four complete original machine algorithms')

def metadata_inverse(before,after,schema):
 old,new=parse(before),parse(after);changes=[]
 def walk(a,b,path):
  if type(a)is dict and type(b)is dict:
   for k in sorted(set(a)|set(b)):
    if k not in a:changes.append(dict(path=path+[k],operation='add',after=b[k]))
    elif k not in b:changes.append(dict(path=path+[k],operation='remove',before=a[k]))
    else:walk(a[k],b[k],path+[k])
  elif a!=b or type(a)is not type(b):changes.append(dict(path=path,operation='replace',before=a,after=b))
 walk(old,new,[])
 def apply(value,edits,reverse=False):
  result=copy.deepcopy(value)
  for e in (reversed(edits)if reverse else edits):
   target=result
   for k in e['path'][:-1]:target=target[k]
   k=e['path'][-1];op=e['operation']
   if reverse:op={'add':'remove','remove':'add','replace':'replace'}[op]
   source,dest=('after','before')if reverse else('before','after')
   if op=='add':need(k not in target,'metadata add absence');target[k]=copy.deepcopy(e[dest])
   elif op=='remove':need(target[k]==e[source],'metadata remove source');del target[k]
   else:need(target[k]==e[source],'metadata replace source');target[k]=copy.deepcopy(e[dest])
  return result
 need(apply(old,changes)==new and apply(new,changes,True)==old,'complete metadata leaf forward and reverse')
 _,e=replacement(before,before,after,'entire metadata raw encoding endpoints')
 v=source_inverse(before,after,[e],schema);v['semantic_edits']=changes;v['complete_leaf_forward_and_reverse']=True
 return v

def make_readonly(original,controller,machine_request_row,machine_request,adaptation_count,actual_report=None,actual_proof=None):
 need((actual_report is None)==(actual_proof is None),'both actual machine endpoints or neither')
 frozen=dict(schema='r54.smallint-classify.readonly-original65-machine-binding.v1',
             controller=machine_request['readback_controller'],machine_request=machine_request_row,
             actual_report=actual_report,actual_proof=actual_proof,source_index=machine_request['source_index'],
             native=machine_request['native'],full_SOURCE_admission=None)
 prefix_end=controller.index(b'need(sys.flags.isolated and sys.flags.no_site')
 prefix=pin(controller[:prefix_end])
 ranges=[('whole physical110 and original verification modules',b'    I = parse(read(Q["source_index"]))\n',b'    observed = {"address_space_limit_bytes":'),
         ('whole original fresh65 state and actual H authority',b'    CR = parse(read(Q["cold_report"]))\n',b'    put("ORIGINAL_COLD_H_RECORD_RECHECK.json", encode(actual))\n'),
         ('whole source ABI, all64 machine and full stack/link/image proof',b'    source_root = Path(I["source82"]["tools/current_runtime/source/manifest.json"]["path"]).parent\n',b'    raw = encode(proof)\n')]
 spans=[]
 for name,a,b in ranges:
  need(controller.count(a)==controller.count(b)==1,'exact complete readonly span boundary')
  start,end=controller.index(a),controller.index(b);need(start<end,'ordered readonly span')
  spans.append(dict(name=name,start=start,end=end,**pin(controller[start:end])))
 current=original;steps=[]
 for key,value in [('FROZEN',frozen),('PREFIX',prefix),('SPANS',spans)]:
  lines=[line for line in current.splitlines(keepends=True)if line.startswith((key+'=parse(').encode())]
  need(len(lines)==1,'one complete readonly fixed constant '+key)
  after=(key+'=parse('+repr(json.dumps(value,separators=(',',':')))+')\n').encode()
  current,e=replacement(current,lines[0],after,'explicit current '+key);steps.append(e)
 current,e=replacement(current,b'len(adaptation["replacements"])==30',('len(adaptation["replacements"])=='+str(adaptation_count)).encode(),'complete current adaptation population');steps.append(e)
 current,e=replacement(current,b'r54.c8fd.readonly-original65-machine-fact.v1',b'r54.smallint-classify.readonly-original65-machine-fact.v1','explicit current readonly fact scope');steps.append(e)
 ast.parse(current)
 inv=source_inverse(original,current,steps,'r54.smallint-classify.readonly-machine.complete-adaptation.v1')
 return current,frozen,inv

def derive(read,request):
 need(type(request)is dict and request.get('schema')=='r54.smallint-classify.machine-binding-factory.request.v1','explicit smallint machine factory scope')
 need(request.get('ready')is True and type(request.get('actual_cold'))is dict,'genuine original65 must first bind this factory')
 need(set(request)=={'schema','ready','actual_cold','assets'}and request['assets']==FIXED_ASSETS,'all fixed factory inputs and no added authority')
 actual=request['actual_cold']
 need(set(actual)=={'job_id','report','build','product_readback','start','status','streams'}and type(actual['job_id'])is str and actual['job_id'],'exact actual original65 record population')
 watched={};ordered=[]
 def full(row):
  exact_row(row);raw=read(row);need(type(raw)is bytes and pin(raw)==ident(row),'full factory input '+row['path'])
  need(row['path']not in watched or watched[row['path']]==row,'one whole factory input identity')
  watched[row['path']]=dict(row);ordered.append(dict(input=row,result=pin(raw)));return raw
 assets={key:full(row)for key,row in FIXED_ASSETS.items()}
 cold_request=parse(assets['cold_request']);cold_launch=parse(assets['cold_launch'])
 need(cold_launch['stdin'].encode()==assets['cold_request'],'entire cold request in original launch')
 exact_row(actual['report'],COLD+'/REPORT.json');exact_row(actual['build'],COLD+'/cold/build.json');exact_row(actual['product_readback'],COLD+'/ORIGINAL65_PRODUCT_READBACK.json')
 report_raw=full(actual['report']);CR=parse(report_raw);J=parse(full(actual['build']))
 need(CR.get('status')=='PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD'and CR.get('error')is None,'successful actual original65 required')
 native=CR.get('native');exact_row(native,COLD+'/cold/heptatorch')
 need(0<native['bytes']<=cold_request['limits']['image_bytes']==16777216,'actual new native within unchanged16MiB')
 need(J['status']=='PASS_NATIVE_BUILD_ONLY'and J['all_inputs_unchanged']is True and J['objects_reused']is False
      and type(J['link_exit'])is int and J['link_exit']==0 and len(J['processes'])==65 and len(J['units'])==J['units_planned']==64
      and J['limits']==cold_request['limits']and len(J['inputs'])==70,'whole successful original build metadata')
 need(ident(native)==dict(bytes=J['native_bytes'],sha256=J['native_sha256'])
      and {key:J[key]for key in('functions','blocks','instructions')}=={key:cold_request['expected_source_counts'][key]for key in('functions','blocks','instructions')},'actual native and complete source population')
 files={};rows={}
 def add(name,raw):
  need(name not in files,'one create-only factory output');files[name]=raw;row=dict(path=CONTROL+'/'+name,**pin(raw));rows[name]=row;return row
 receipts={}
 for key in('start','status','streams'):
  raw=full(actual[key]);receipts[key]=add('SUPERVISED65_'+key.upper()+'.raw.json',raw)
 template=assets['controller_template']
 controller,native_edit=replacement(template,b'CURRENT_NATIVE = None\n',('CURRENT_NATIVE = '+repr(native)+'\n').encode(),'bind the genuine original65 native row')
 ast.parse(controller)
 adaptation=copy.deepcopy(parse(assets['adaptation_template']))
 need(len(adaptation['replacements'])==37,'complete reviewed unbound machine adaptation population')
 adaptation['after']=pin(controller);adaptation['replacements'].append({k:native_edit[k]for k in('before_utf8','after_utf8')})
 replay_adaptation(assets['legacy_controller'],controller,adaptation)
 direct=parse(assets['direct_template'])
 need(direct['before']['whole_utf8'].encode()==assets['previous_controller']and direct['after']['whole_utf8'].encode()==template,'whole current-target direct inverse endpoints')
 direct_steps=direct['edits']+[native_edit]
 direct_final=source_inverse(assets['previous_controller'],controller,direct_steps,'r54.smallint-classify.machine-reader.complete-target-adaptation.v1')
 controller_row=add('CURRENT_MACHINE_READBACK.py',controller)
 adaptation_row=add('MACHINE_ADAPTATION.json',enc(adaptation))
 add('WHOLE_TARGET_INVERSE.json',enc(direct_final))
 q=copy.deepcopy(parse(assets['previous_machine_request']))
 del q['source_relation_compaction']
 q.update(schema='r54.smallint-classify.h-original65-all64-diagnostic-machine-request.v1',ready=True,
          source_index=cold_request['source_index'],composition=cold_request['composition_index'],
          expected_source_counts=cold_request['expected_source_counts'],native=native,
          compiler=cold_request['compiler'],linker=cold_request['linker'],limits=cold_request['limits'],
          build=actual['build'],cold_report=actual['report'],cold_request=FIXED_ASSETS['cold_request'],product_readback=actual['product_readback'],
          original_readback_controller=FIXED_ASSETS['legacy_controller'],readback_controller=controller_row,controller_adaptation=adaptation_row,
          output=OUTPUT,cold_execution=dict(controller=cold_request['controller'],launch=FIXED_ASSETS['cold_launch'],job_id=actual['job_id'],**receipts))
 need(q['execution']==dict(cwd=H,environment=dict(LC_ALL='C',PATH=''),wall_limit_seconds=600),'original reader execution profile')
 need(q['full_SOURCE_admission']is None and q['numerical_qualification']is None,'no inherited SOURCE or numerical qualification')
 def read_with_outputs(row):
  if row['path'].startswith(CONTROL+'/')and row['path'][len(CONTROL)+1:]in files:
   name=row['path'][len(CONTROL)+1:];need(row==rows[name],'one derived complete artifact row');return files[name]
  return full(row)
 prefix=controller[:controller.index(b'need(sys.flags.isolated and sys.flags.no_site')]
 namespace={'__name__':'_smallint_machine_metadata_binding','__file__':controller_row['path']}
 exec(compile(prefix,controller_row['path'],'exec'),namespace)
 namespace['read']=read_with_outputs
 I=namespace['parse'](full(q['source_index']))
 M=namespace['module']('_smallint_original_builder_metadata',I['source82']['tools/current_runtime/build.py'],
      dict(bytes=18797,sha256='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'))
 start=prefix.index(b'def verify_h_cold(Q, CR, J, I, M):\n')
 stop=prefix.index(b'    adaptation = parse(read(request["controller_adaptation"]))\n',start)
 metadata_only=prefix[start:stop]+b'    return {"job_id": job_id, "complete_stdout": pin(complete_streams["stdout"]), "complete_stderr": pin(complete_streams["stderr"]), "all65_metadata_pairs": len(children)}\n'
 exec(compile(metadata_only,controller_row['path']+'#genuine65-metadata-only','exec'),namespace)
 metadata_fact=namespace['verify_h_cold'](q,CR,J,I,M)
 need(metadata_fact['all65_metadata_pairs']==65,'all65 actual metadata pairs checked')
 request_row=add('REQUEST.ready.json',enc(q))
 add('REQUEST_WHOLE_INVERSE.json',enc(metadata_inverse(assets['previous_machine_request'],files['REQUEST.ready.json'],'r54.smallint-classify.machine-request.complete-inverse.v1')))
 launch=copy.deepcopy(parse(assets['previous_machine_launch']))
 need(launch['timeout_seconds']==600 and launch['memory_max_bytes']==4294967296 and launch['nice']==19
      and launch['args'][:4]==['-I','-S','-B','-c']and launch['env']=={},'complete original machine launch resource profile')
 launch['args'][-1]=controller.decode();launch['stdin']=files['REQUEST.ready.json'].decode()
 launch['idempotency_key']='r54-smallint-classify-original64-machine-readback-v1'
 add('LAUNCH.ready.json',enc(launch))
 add('LAUNCH_WHOLE_INVERSE.json',enc(metadata_inverse(assets['previous_machine_launch'],files['LAUNCH.ready.json'],'r54.smallint-classify.machine-launch.complete-inverse.v1')))
 readonly,readonly_request,readonly_inverse=make_readonly(assets['previous_readonly'],controller,request_row,q,len(adaptation['replacements']))
 add('CURRENT_READONLY_MACHINE_BINDING.unbound.py',readonly)
 add('READONLY_REQUEST.unbound.json',enc(readonly_request))
 add('READONLY_WHOLE_INVERSE.unbound.json',enc(readonly_inverse))
 for row in list(watched.values()):full(row)
 fact=dict(schema='r54.smallint-classify.machine-binding-factory.fact.v1',status='PASS_GENUINE_ORIGINAL65_METADATA_BOUND_MACHINE_NOT_EXECUTED',
           actual_cold=actual,source_index=q['source_index'],native=native,full_actual_cold_report=pin(report_raw),
           actual65_metadata=metadata_fact,complete_legacy_to_current_machine_inverse=len(adaptation['replacements']),
           complete_current_target_inverse=len(direct_steps),readonly_whole_inverse=len(readonly_inverse['edits']),
           all_four_original_machine_blocks_unchanged=True,limits=q['limits'],source_counts=q['expected_source_counts'],
           machine_resource=dict(cpu_seconds=600,outer_timeout_seconds=600,memory_max_bytes=4294967296,nice=19),
           input_rows=list(watched.values()),ordered_complete_reads=ordered,outputs=rows,
           machine_executed=False,native_executed=False,compiler_executed=False,linker_executed=False,
           complete_machine_qualification=None,readonly_replay_qualification=None,full_SOURCE_admission=None,numerical_qualification=None)
 return files,fact

FIXED_ASSETS = parse('{"adaptation_template":{"bytes":175178,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-machine-readback-controls-v1/MACHINE_ADAPTATION.unbound.json","sha256":"72d6ca01018776cae13cb67bd73edd160a3d0619ebdb241bd149bad7a9663e87"},"cold_launch":{"bytes":6215,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-controls-v1/LAUNCH.ready.json","sha256":"1a995b00f2d4c9fe521a75a54465ea95943dc173c208fb8d81e1c7d1cb5bb02e"},"cold_request":{"bytes":5328,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-controls-v1/REQUEST.ready.json","sha256":"136aa4f9f1e96db8c81740fa5c1407c8ccbfe880e1b4955937d0d329ebdb190a"},"controller_template":{"bytes":44471,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-machine-readback-controls-v1/MACHINE_TEMPLATE.unbound.py","sha256":"0cc4beedb78eb3ddd6665d33ecc9fa6adc6b0ec100adef1512b46f5ba11d903c"},"direct_template":{"bytes":166479,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-machine-readback-controls-v1/WHOLE_TARGET_INVERSE.unbound.json","sha256":"0b3e7941f018de45ef99fe65503b268e90256131b33ed907f59852d28a2c4eef"},"legacy_controller":{"bytes":23945,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-machine-readback-controls-v1/ORIGINAL_MACHINE_READBACK.py","sha256":"cf6b0139ea8f580d8bb89c0cc4e7ff05f4c953ee9bd64fa7923ea81ae4dffc06"},"previous_controller":{"bytes":54055,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-machine-readback-controls-v1/PREVIOUS_CURRENT_MACHINE_READBACK.py","sha256":"bfceb4035d81ea981c6e611e22bea8d07fb12fbd9908d7e3dcf7b69ea0bb8cfc"},"previous_machine_launch":{"bytes":66905,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-machine-readback-controls-v1/PREVIOUS_MACHINE_LAUNCH.json","sha256":"274588de3ae084b545136485f94ae7cd8986dcf3a82bbed878dd72fae162455a"},"previous_machine_request":{"bytes":8628,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-machine-readback-controls-v1/PREVIOUS_MACHINE_REQUEST.json","sha256":"cae6bc6f8235e0f11c84ce353b54c599c404006330b196fc63daa409e523785a"},"previous_readonly":{"bytes":9719,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-machine-readback-controls-v1/PREVIOUS_READONLY_MACHINE_BINDING.py","sha256":"b769386bbe6dece26760f395e1d606bdc23f4c33dca1816c673d7233e4c0c9f4"}}')
