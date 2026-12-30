
# Preserve and execute the full logical_not, unified and numeric parent gates.
_copy112_parent_verify_inputs=verify_inputs

def verify_actual_copy112_preparation(S,proof,actual_rows):
 # This original whole-report/read-sequence check has the same 115/345/121 population.
 return verify_actual_logical_not_preparation(S,proof,actual_rows)

def copy112_tool_json(raw):
 v=parse(raw)
 if 'content'in v:
  need(not v.get('isError',False),'successful original copy112 MCP evidence')
  texts=[x['text']for x in v['content']if x['type']=='text'];need(len(texts)==1,'one original structured copy112 MCP result');return parse(texts[0])
 return v

def copy112_stream_bytes(r):
 b=bytes.fromhex(r['bytes_hex']);need(r['offset']==0 and r['eof']is True and r['next_offset']==r['size']==len(b)and r['text'].encode()==b,'whole copy112 stream and EOF');return b

def verify_copy112_execution(read,q,report,code,packet):
 e=q['source_preparation_execution'];need(set(e)=={'job_id','launch','start','status','streams'},'complete source execution binding')
 launch=parse(read(e['launch']));start=copy112_tool_json(read(e['start']));status=copy112_tool_json(read(e['status']));streams=copy112_tool_json(read(e['streams']))
 need(launch==dict(host='ai395',executable='/usr/bin/python3',args=['-I','-S','-B','-c',code.decode()],cwd='/home/qq/HeptaTorch-work',env={'PYTHONHASHSEED':'0'},stdin=packet.decode(),timeout_seconds=35,memory_max_bytes=268435456,nice=19,idempotency_key='r54-copy112-autograd-source110-materialization-v1'),'entire original source preparation invocation and resources')
 job=start['job'];job_id=job['id']
 need(job_id==e['job_id']and start['reused']is False and start['audit_recorded']is True and start['launch']['ok']is True
      and job['launch_state']=='launched'and job['launch_error']is None and job['host']=='ai395'and job['execution_mode']=='operator'
      and job['executable']==launch['executable']and job['args']==launch['args']and job['cwd']==launch['cwd']
      and job['env_keys']==['PYTHONHASHSEED']and job['idempotency_key']==launch['idempotency_key'],'whole genuine new source launch')
 need(status['job_id']==streams['job_id']==job_id and status['state']=='succeeded'and type(status['exit_code'])is int and status['exit_code']==0
      and status['timed_out']is False and status['cancelled']is False and status['automatic_retry']is False
      and status['output_complete']is True and status['output_durable']is True and status['terminal_publication_confirmed']is True,
      'authoritative successful source terminal without timeout or retry')
 stdout=copy112_stream_bytes(streams['stdout']);stderr=copy112_stream_bytes(streams['stderr'])
 expected=dict(status=report['status'],report=q['source_preparation_report'],handoff=q['source_preparation_handoff'],source_members=110,changed_members=6,full_SOURCE_admission=None)
 need(not stderr and stdout==(json.dumps(expected,sort_keys=True)+'\n').encode(),'complete source stdout binds current report and handoff')
 for name,raw in(('stdout',stdout),('stderr',stderr)):
  need(status['log_bytes'][name]==dict(seen=len(raw),stored=len(raw))and status['log_synced'][name]is True
       and status['log_truncated'][name]is False and status['log_errors'][name]is None,'whole durable source streams')
 return dict(job_id=job_id,launch=e['launch'],start=e['start'],status=e['status'],streams=e['streams'],stdout_bytes=len(stdout),stderr_bytes=0)

def verify_inputs(read,q,inventory):
 need(type(COPY112_FROZEN)is dict and q.get("ready")is True
      and {k:q.get(k)for k in COPY112_FROZEN}==COPY112_FROZEN,
      "genuine complete copy112 preparation must be bound before any read")
 parent_q=dict(q);parent_q.update(LOGICAL_NOT_FROZEN)
 prior=_copy112_parent_verify_inputs(read,parent_q,inventory)
 watched=dict(prior["watched_inputs"]);reads=list(prior["ordered_readback"])
 def take(e):
  need(type(e)is dict and set(e)=={"path","bytes","sha256"},"exact whole copy112 input row")
  raw=read(e);need(type(raw)is bytes and pin(raw)==ident(e),"whole copy112 source input")
  need(e["path"]not in watched or watched[e["path"]]==e,"one identity across all four source endpoints")
  watched[e["path"]]=dict(e);reads.append(dict(input=e,result=pin(raw)));return raw
 code=take(q["materializer"]);packet_raw=take(q["materializer_packet"])
 D=types.ModuleType("complete_copy112_materializer_readonly_derivation");D.__file__=q["materializer"]["path"]
 exec(compile(code,D.__file__,"exec",dont_inherit=True,optimize=0),D.__dict__)
 need(D.pin(code)==ident(q["materializer"])and D.pin(packet_raw)==D.PACKET_PIN,"entire fixed copy112 producer and packet")
 files,proof=D.derive(take,D.parse(packet_raw))
 need(len(files)==121 and set(files)==set(D.EXPECTED_OUTPUTS)
      and all(pin(b)==D.EXPECTED_OUTPUTS[n]for n,b in files.items()),"all121 recomputed current outputs")
 base=D.FROZEN["output"];need(base==str(Path(q["candidate"]).parent),"one current copy112 source directory")
 actual_rows={n:dict(path=base+"/"+n,**pin(b))for n,b in sorted(files.items())}
 for n,b in sorted(files.items()):need(take(actual_rows[n])==b,"whole current copy112 output: "+n)
 need(q["source_index"]==proof["source_index"]and q["origin_index"]==proof["origin_index"]
      and q["member_path_map"]==proof["member_path_map"]and q["complete_source_custody"]==proof["derivation"]
      and q["composition_index"]==proof["composition_index"],"all five exact copy112 endpoints")
 need(proof["source_members"]==110 and proof["changed_members"]==6 and proof["unchanged_members"]==104
      and proof["whole_reads"]==230 and len(proof["whole_input_rows"])==115,"complete seven-function source population")
 S=parse(take(q["source_preparation_report"]));verify_actual_copy112_preparation(S,proof,actual_rows)
 need(take(dict(path=base+"/REQUEST.original.json",**pin(packet_raw)))==packet_raw,"whole actual copy112 preparation request")
 expected_handoff=dict(schema="r54.copy112-autograd.complete110-materialization-handoff.v1",status=proof["status"],
      report=q["source_preparation_report"],source_index=proof["source_index"],continuation=proof["unbound_continuation"],
      ready_for_SOURCE_execution=False,full_SOURCE_admission=None,full3043_qualification=None)
 need(parse(take(q["source_preparation_handoff"]))==expected_handoff,"whole genuine copy112 source-only handoff")
 execution=verify_copy112_execution(take,q,S,code,packet_raw)
 inventory(D,base,set(files)|{"REPORT.json","REQUEST.original.json","HANDOFF.json"})
 I=parse(files["SOURCE_INDEX.json"]);O=parse(files["ORIGIN_SOURCE_INDEX.json"])
 need(len(I)==len(O)==16 and {k:I[k]for k in q["expected_source_counts"]}==q["expected_source_counts"]
      ==dict(functions=4470,blocks=44423,instructions=211711,external_calls=26562,unit_count=64),
      "whole sixteen-key current index and actual combined source counts")
 need(I["limits"]==O["limits"]==prior["index"]["limits"]==q["limits"]and len(q["limits"])==14,"all14 original limits preserved")
 need(all(I[k]is None and O[k]is None for k in("qualification","full_SOURCE_admission","actual_native")),"no source-index execution qualification")
 rows={};groups={};flat_files={};relations={}
 for g,d,count in D.GROUPS:
  need(len(I[g])==count and I[g]==O[g]and set(I[g])==set(prior["rows"][g]),"all original source and client names")
  rows[g]=dict(I[g]);groups[g]={}
  for n,e in sorted(I[g].items()):
   name=d+"/"+n;need(e==actual_rows["candidate/"+name],"entire actual copy112 member")
   before=prior["groups"][g][n];after=files["candidate/"+name];groups[g][n]=after;flat_files[name]=pin(after)
   relations[(g,n)]=dict(group=g,name=n,before=prior["rows"][g][n],after=e,byte_equal=before==after)
 expected_members=sorted(("source82",n.removeprefix("source82/"))for n in D.FROZEN["changed_members"])
 need(sorted(k for k,r in relations.items()if not r["byte_equal"])==expected_members
      and len(expected_members)==6 and len(relations)==110,"only runtime/four fixed units/manifest change")
 need(groups["client14"]==prior["groups"]["client14"]and groups["canonical_client14"]==prior["groups"]["canonical_client14"],"all28 complete client bytes unchanged")
 flat_raw=take(q["composition_index"]);flat=parse(flat_raw)
 prior_flat_raw=take(LOGICAL_NOT_FROZEN["composition_index"]);prior_flat=parse(prior_flat_raw)
 expected_flat=dict(prior_flat);expected_flat["files"]=flat_files;expected_flat["source_relation"]=q["complete_source_custody"]
 need(D.encoded(expected_flat)==flat_raw and flat==expected_flat,"whole generic composition and all110 exact identities")
 need(flat["schema"]=="heptatorch.integrated-compat.source110.r53.v1"and flat["status"]=="PASS_INTEGRATED_SOURCE_ONLY"
      and flat["actual_source"]is True and flat["unit_count"]==64 and len(flat["files"])==110,"original full-build input schema")
 need(parse(take(q["composition_inverse"]))==D.metadata_inverse(prior_flat_raw,flat_raw),"entire logical_not/current composition inverse")
 relation=parse(files["COMPLETE110_SOURCE_RELATION.json"])
 need(len(relation["members"])==110 and {(r["group"],r["name"]):r for r in relation["members"]}==relations,"all110 actual endpoint relations")
 need(relation["parent_actual"]==LOGICAL_NOT_FROZEN["source_preparation_report"]
      and relation["parent_relation"]==LOGICAL_NOT_FROZEN["complete_source_custody"],"entire actual logical_not parent retained")
 need(relation["all110_reverse_equal"]is True and relation["all104_unchanged"]is True
      and relation["all28_client_bytes_unchanged"]is True and relation["unchanged_function_count"]==4463,
      "all complete original function/source inverse populations")
 expected_functions=sorted(("retained_enable","r45_leaf_view_route","scanad3845_basic","retainedlayout_leaf_valid",
      "gradient_get_public","rankn_cast_ad_view_backward_r46_v1","normalization_cast_capture_r46_v1"))
 need(relation["actual_changed_functions"]==expected_functions
      and relation["complete64_external_call_occurrences"]==dict(before=26479,after=26562),"all seven changed original functions and all current calls")
 need(set(relation["preserved_logical_not_functions"])=={"rankn_logical_not_common_tensor","rankn_logical_not_value"},"both actual logical_not function bodies retained")
 need({k:relation["current_summary"][k]for k in("functions","blocks","instructions")}==proof["after_counts"]
      and relation["original_summary"]==prior["source_relation"]["current_summary"]and relation["original_limits"]==q["limits"],
      "complete original/current64 source parser results")
 need(relation["native_executed"]is False and relation["full_SOURCE_admission"]is None,"no transferred execution qualification")
 runtime="tools/current_runtime/source/runtime.hepta";manifest=parse(groups["source82"]["tools/current_runtime/source/manifest.json"])
 need(manifest["runtime"]==dict(path="runtime.hepta",sha256=pin(groups["source82"][runtime])["sha256"],
      **{k:q["expected_source_counts"][k]for k in("functions","blocks","instructions")}),"whole current runtime/manifest binding")
 combined=dict(schema="r54.copy112-autograd.complete110-source-binding.v1",status="PASS_RECOMPUTED_FOUR_COMPLETE110_SOURCE_ENDPOINTS_ONLY",
      parent_source_relation=prior["source_relation"],copy112_source_relation=relation,current_summary=relation["current_summary"],
      complete110_relations=[relations[(r["group"],r["name"])]for r in relation["members"]],all104_unchanged=True,
      all28_client_bytes_identical=True,changed_source_files=6,changed_functions=7,both_logical_not_bodies_retained=True,
      prior_object_equality_required=False,prior_native_qualification_inherited=False,full_SOURCE_admission=None,
      native_executed=False,full3043_qualification=None,genuine_materialization_execution=execution)
 for e in list(watched.values()):take(e)
 return dict(index=I,origin=O,rows=rows,groups=groups,manifest=manifest,source_relation=combined,
      preparation_proof=proof,actual_preparation=S,logical_not_parent_actual_preparation=prior["actual_preparation"],
      unified_parent_actual_preparation=prior["unified_parent_actual_preparation"],
      numeric_parent_actual_preparation=prior["numeric_parent_actual_preparation"],watched_inputs=watched,ordered_readback=reads)

def verify(read,q):return verify_inputs(read,q,_inventory)
