"""Exercise the exact production materializer and real filesystem under its original limits."""
import ast,base64,copy,hashlib,io,json,os,pathlib,subprocess,sys,time,types,zlib
P=pathlib.Path(__file__).resolve().parent
D=P/"source110-v1"
O=pathlib.Path("/workspace/scratch/d5c0a953b5f8/sgd-original3043-performance-audit-v1")
N=pathlib.Path("/tmp/heptatorch-numeric-copy-phase64-v1/candidate")
H="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
 assert p.read_bytes()==b
def module():
 raw=(D/"MATERIALIZE_UNIFIED_SOURCE110.v1.py").read_bytes()
 assert pin(raw)==dict(bytes=43510,sha256="009ec7d0728c55768dbdc9e997fc6a38e633ca86b8a905cf0b8d17bddba4712f")
 m=types.ModuleType("_actual_unified_materializer");exec(compile(raw,str(D/"MATERIALIZE_UNIFIED_SOURCE110.v1.py"),"exec"),m.__dict__);return raw,m
def inputs():
 q=json.loads((D/"REQUEST.json").read_bytes());rows={}
 for key,name in (("source_index","NUMERIC_SOURCE_INDEX.actual.json"),("origin_index","NUMERIC_ORIGIN_INDEX.actual.json"),("member_map","NUMERIC_MEMBER_MAP.actual.json"),("parent_materialization","NUMERIC_MATERIALIZATION_REPORT.actual.json"),("parent_source_relation","NUMERIC_SOURCE_RELATION.actual.json")):
  e=q[key];p=P/"inputs"/name;assert pin(p.read_bytes())=={k:e[k]for k in("bytes","sha256")};rows[e["path"]]=(e,p)
 idx=json.loads((P/"inputs/NUMERIC_SOURCE_INDEX.actual.json").read_bytes())
 for g,d in (("source82","source82"),("client14","client14"),("canonical_client14","canonical-client14")):
  for name,e in idx[g].items():rows[e["path"]]=(e,N/d/name)
 assert len(rows)==115
 return q,rows
def child():
 case=sys.argv[2];base=pathlib.Path(sys.argv[3]);raw,m=module();target=base/"fs"
 class MappedPath(type(pathlib.Path())):
  def __fspath__(self):
   logical=str(self)
   return str(target/logical.lstrip("/")) if logical==H or logical.startswith(H+"/") else logical
 m.Path=MappedPath
 def mapped_open(path,*args,**kwargs):
  logical=os.fspath(path)
  return os.open(MappedPath(logical)if isinstance(logical,str)and(logical==H or logical.startswith(H+"/"))else path,*args,**kwargs)
 m.os=types.SimpleNamespace(**dict(os.__dict__,open=mapped_open))
 packet=(D/"PACKET.json").read_bytes();sys.stdin=io.TextIOWrapper(io.BytesIO(packet),encoding="utf-8")
 if case=="postwrite-reread-change":
  original=m.Reader.finish
  def changed_finish(reader):
   logical=m.FROZEN["source_index"]["path"];p=MappedPath(logical)
   with p.open("ab")as f:f.write(b" ");f.flush();os.fsync(f.fileno())
   return original(reader)
  m.Reader.finish=changed_finish
 m.main()
def main():
 raw,m=module();q,rows=inputs();data={p:l.read_bytes()for p,(e,l)in rows.items()};packet=json.loads((D/"PACKET.json").read_bytes())
 guard={};exec(compile((O/"ORIGINAL_NO_EFFECTS.py").read_bytes(),"original_no_effects","exec"),guard)
 checks=[]
 def reject(label,current=None,change=None,semantic=False):
  current=packet if current is None else current
  saved=m.FROZEN
  if semantic:m.FROZEN=copy.deepcopy(current["request"])
  calls={};effects=guard["NoEffects"]()
  def read(e):
   p=e["path"];calls[p]=calls.get(p,0)+1;b=data[p]
   return change(p,calls[p],b)if change else b
  try:
   with effects:
    try:m.derive(read,current)
    except(ValueError,AssertionError)as error:failure=str(error)
    else:raise AssertionError("not refused: "+label)
  finally:m.FROZEN=saved
  assert effects.events==[]and effects.stdout.getvalue()==effects.stderr.getvalue()==""
  checks.append(dict(name=label,rejected=True,whole_reads=sum(calls.values()),error=failure,NoEffects_events=[],test_only_frozen_request_rebound=semantic))
 x=copy.deepcopy(packet);x["extra"]=True;reject("extra-packet-role",x)
 for label,path,value in (
  ("changed-original64-limit",("limits","objects"),65),
  ("changed-native-reference",("native","bytes"),q["native"]["bytes"]+1)):
  x=copy.deepcopy(packet);x["request"][path[0]][path[1]]=value;reject(label,x)
 x=copy.deepcopy(packet);x["request"]["output"]+="-other";reject("different-output-root",x)
 x=copy.deepcopy(packet);x["patch_inverse_utf8"]+=" ";reject("altered-whole-patch-proof",x)
 x=copy.deepcopy(packet);x["patch_manifest_utf8"]+=" ";reject("altered-whole-client-manifest",x)
 tensor=json.loads(data[q["source_index"]["path"]])["client14"]["heptatorch/_tensor.py"]["path"]
 reject("changed-original-client",change=lambda p,i,b:b+b" "if p==tensor else b)
 reject("changed-final-input-reread",change=lambda p,i,b:b+b" "if p==tensor and i==2 else b)
 for key in("parent_materialization","parent_source_relation"):
  target=q[key]["path"];reject("changed-complete-"+key,change=lambda p,i,b,t=target:b+b" "if p==t else b)
 for label,field,value in(
  ("parent-incomplete-population","source_members",109),
  ("parent-native-qualification-import","source_compiler_linker_native_executed",True),
  ("parent-SOURCE-qualification-import","full_SOURCE_admission","PASS"),
  ("parent-wrong-physical-counts","after_counts",dict(functions=4470,blocks=44361,instructions=211340))):
  x=copy.deepcopy(packet);target=q["parent_materialization"]["path"];v=json.loads(data[target]);v[field]=value;b=enc(v)
  x["request"]["parent_materialization"].update(pin(b));reject(label,x,lambda p,i,d,t=target,b=b:b if p==t else d,True)
 for label,mutate in(
  ("numeric-incomplete-reverse",lambda v:v.update(all110_reverse_equal=False)),
  ("numeric-wrong-external-after",lambda v:v["complete64_external_call_occurrences"].update(after=26478)),
  ("numeric-wrong-external-before",lambda v:v["complete64_external_call_occurrences"].update(before=26481))):
  x=copy.deepcopy(packet);r=x["request"];num=json.loads(data[q["parent_source_relation"]["path"]]);mutate(num);nr=enc(num)
  r["parent_source_relation"].update(pin(nr));mapping=json.loads(data[q["member_map"]["path"]]);mapping["whole_derivation"]=r["parent_source_relation"];mr=enc(mapping);r["member_map"].update(pin(mr))
  par=json.loads(data[q["parent_materialization"]["path"]]);par.update(derivation=r["parent_source_relation"],member_path_map=r["member_map"]);pr=enc(par);r["parent_materialization"].update(pin(pr))
  replacements={r["parent_source_relation"]["path"]:nr,r["member_map"]["path"]:mr,r["parent_materialization"]["path"]:pr}
  reject(label,x,lambda p,i,b,replacements=replacements:replacements.get(p,b),True)
 effects=guard["NoEffects"]()
 with effects:files,proof=m.derive(lambda e:data[e["path"]],packet)
 assert effects.events==[]and effects.stdout.getvalue()==effects.stderr.getvalue()==""
 assert enc(proof)==(D/"DERIVATION_PROOF.local.json").read_bytes()
 assert len(files)==120 and proof["whole_reads"]==230 and len(proof["whole_input_rows"])==115
 assert {name:pin(b)for name,b in files.items()}==json.loads((D/"EXPECTED_OUTPUTS.json").read_bytes())
 candidate=P/"client-bridge-v1/candidate"
 for name,b in files.items():
  if name.startswith("candidate/"):assert (candidate/name.removeprefix("candidate/")).read_bytes()==b
 controller=json.loads((D/"SOURCE_CONTROLLER_WHOLE_INVERSE.json").read_bytes());m.inverse(controller,raw)
 launch=json.loads((D/"MATERIALIZATION_EXECUTION_ARGS.json").read_bytes())
 assert launch["args"]==["-I","-S","-B","-c",raw.decode()]and launch["stdin"].encode()==(D/"PACKET.json").read_bytes()
 envelope=json.loads((D/"LAUNCH_WHOLE_INVERSE.zlib_base64.json").read_bytes());z=base64.b64decode(envelope["data_base64"],validate=True);assert pin(z)==envelope["compressed"];li=zlib.decompress(z);assert pin(li)==envelope["decoded"]
 # The original metadata relation contains complete before/after JSON and ordered leaf replacements.
 inv=json.loads(li);assert inv["after"]["whole_utf8"].encode()==enc(launch)
 before=json.loads(inv["before"]["whole_utf8"]);after=json.loads(inv["after"]["whole_utf8"])
 assert all(before[k]==after[k]for k in before if k not in("args","stdin","idempotency_key"))
 base=P/"filesystem-tests-v2";base.mkdir(exist_ok=False)
 fs_results=[]
 for case in("positive","input-change-before-create","extra-input-member","postwrite-reread-change"):
  root=base/case;fs=root/"fs";fs.mkdir(parents=True)
  for logical,(entry,local)in rows.items():
   dst=fs/logical.lstrip("/");dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(data[logical]);assert pin(dst.read_bytes())=={k:entry[k]for k in("bytes","sha256")}
  if case=="input-change-before-create":
   path=fs/tensor.lstrip("/");path.write_bytes(path.read_bytes()+b" ")
  if case=="extra-input-member":
   path=fs/pathlib.Path(q["source_index"]["path"]).parent.relative_to("/")/"candidate"/"unlisted";path.write_bytes(b"unlisted")
  start=time.monotonic();result=subprocess.run([sys.executable,"-I","-S","-B",str(pathlib.Path(__file__).resolve()),"--child",case,str(root)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=35);elapsed=time.monotonic()-start
  put(root/"stdout.log",result.stdout);put(root/"stderr.log",result.stderr)
  output=fs/q["output"].lstrip("/");stage=fs/q["staging"].lstrip("/")
  row=dict(case=case,exit_code=result.returncode,elapsed_seconds=elapsed,stdout=pin(result.stdout),stderr=pin(result.stderr),production_controller=pin(raw),only_test_path_mapping=True,test_alias_boundaries=["Path.__fspath__","os.open logical strings"],original_CPU_alarm_AS_unchanged=True,output_exists=output.exists(),staging_exists=stage.exists())
  if case=="positive":
   assert result.returncode==0 and result.stderr==b"" and output.is_dir()and not stage.exists(),row
   actual=json.loads((output/"REPORT.json").read_bytes());assert all(actual[k]==v for k,v in proof.items())
   assert len(actual["runtime_input_readback"])==345 and actual["all_outputs_whole_readback"]is True
   versions={}
   for read in actual["runtime_input_readback"]:
    e=read["input"];assert read["result"]=={k:e[k]for k in("bytes","sha256")}
    assert e["path"]not in versions or versions[e["path"]]==read["version"];versions[e["path"]]=read["version"]
   assert len(versions)==115
   assert {p.relative_to(output).as_posix()for p in output.rglob("*")if p.is_file()}==set(files)|{"REPORT.json","REQUEST.original.json","HANDOFF.json"}
   for n,b in files.items():assert(output/n).read_bytes()==b
   row.update(actual_read_count=345,stable_input_versions=115,whole_outputs=123,report=pin((output/"REPORT.json").read_bytes()))
   # Exact same original main must refuse reuse without altering its completed output.
   snapshot={p.relative_to(output).as_posix():pin(p.read_bytes())for p in output.rglob("*")if p.is_file()}
   repeat=subprocess.run([sys.executable,"-I","-S","-B",str(pathlib.Path(__file__).resolve()),"--child",case,str(root)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=35)
   assert repeat.returncode!=0 and b"two fresh fixed names" in repeat.stderr
   assert snapshot=={p.relative_to(output).as_posix():pin(p.read_bytes())for p in output.rglob("*")if p.is_file()}and not stage.exists()
   put(root/"repeat.stdout.log",repeat.stdout);put(root/"repeat.stderr.log",repeat.stderr)
   row["existing_target_retry_refused_without_mutation"]=True
  else:
   assert result.returncode!=0 and not output.exists(),row
   if case=="postwrite-reread-change":
    assert stage.is_dir()and(stage/"FAILURE.json").is_file()
    failure=json.loads((stage/"FAILURE.json").read_bytes());assert failure["status"]=="FAIL_NOT_PUBLISHED"and failure["staging_retained"]is True
    assert all((stage/n).read_bytes()==b for n,b in files.items())
    row.update(all120_staged_payloads_preserved=True,failure_report=pin((stage/"FAILURE.json").read_bytes()))
   else:assert not stage.exists()
  fs_results.append(row)
 # Call the unchanged Linux no-replace primitive on an actual racing target.
 race=base/"atomic-race";race.mkdir();stage=race/"stage";target=race/"existing";stage.mkdir();target.mkdir()
 (stage/"sentinel").write_bytes(b"candidate");(target/"sentinel").write_bytes(b"original")
 try:m.publish(stage,target)
 except ValueError:pass
 else:raise AssertionError("existing directory replaced")
 assert(stage/"sentinel").read_bytes()==b"candidate"and(target/"sentinel").read_bytes()==b"original"
 fresh=race/"fresh";m.publish(stage,fresh);assert not stage.exists()and(fresh/"sentinel").read_bytes()==b"candidate"
 result=dict(schema="r54.unified-source110.local-materialization-verification.v1",status="PASS_COMPLETE_PRODUCTION_DERIVE_AND_FILESYSTEM_MAIN",
  production_controller=pin(raw),packet=pin((D/"PACKET.json").read_bytes()),complete_fixed_inputs=115,complete_pure_reads=230,
  source_members=110,unchanged_numeric_members=109,complete_outputs=120,AST=43,
  negative_payload_checks=checks,filesystem_cases=fs_results,actual_rename_noreplace_refused=True,actual_rename_publish_passed=True,
  original_resources=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=268435456),
  H_operations=0,native_processes=0,full_SOURCE_admission=None,original32_qualification=None,original3043_qualification=None)
 put(D/"LOCAL_MATERIALIZATION_VERIFICATION.json",enc(result));print(json.dumps(dict(report=pin(enc(result)),refusals=len(checks),filesystem_cases=len(fs_results),production_main_calls=5),sort_keys=True))
if __name__=="__main__":
 if len(sys.argv)>1 and sys.argv[1]=="--child":child()
 else:main()

