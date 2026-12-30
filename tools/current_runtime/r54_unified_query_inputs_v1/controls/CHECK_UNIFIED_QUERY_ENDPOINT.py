import copy,hashlib,io,json,pathlib,tarfile,types
P=pathlib.Path("/tmp/heptatorch-d5c0a953b5f8-unified-source-bridge");W=pathlib.Path("/workspace/scratch/d5c0a953b5f8");D=P/"query-unified-v1";F=D/"fixture";F.mkdir(exist_ok=True)
O=P/"query-parent-v5/prepared";E=D/"prepared";S=P/"source110-v1";N=P/"numeric-local-restoration"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def module(n,b):
 m=types.ModuleType(n);m.__file__="/immutable/unified/query/"+n;exec(compile(b,m.__file__,"exec"),m.__dict__);return m
paths={};identities={}
def register(p):
 p=pathlib.Path(p);b=p.read_bytes();r=pin(b);identities[(r["bytes"],r["sha256"])]=str(p);return b
def content(n,b):
 p=F/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);register(p);return p
with tarfile.open(W/"type54-static/SOURCE.tar.xz","r:xz")as t:
 for m in t:
  if m.isfile():content("old110/"+m.name,t.extractfile(m).read())
for p in (N/"candidate").rglob("*"):
 if p.is_file():register(p)
oldexpected=W/"sgd-original3043-performance-audit-v1/integration/expected"
for p in oldexpected.iterdir():
 if p.is_file():register(p)
for n in ("SOURCE_INDEX","ORIGIN_SOURCE_INDEX","MEMBER_PATH_MAP"):
 q=json.loads((oldexpected/(n+"_WHOLE_METADATA_INVERSE.json")).read_bytes());b=q["before"]["whole_utf8"].encode();assert pin(b)==ident(q["before"]);content("old-metadata/"+n+".json",b)
oldpatch=json.loads((oldexpected/"CLIENT_PATCH_WHOLE_INVERSE.json").read_bytes())
content("old-matching-tensor.py",oldpatch["candidate_utf8"].encode())
for p in (D/"originals").iterdir():
 if p.is_file():register(p)
for n in ["SOURCE_INDEX.json","REPORT.json"]:register(W/"numeric-recovery-v2/materialization-v2-actual"/n)
for n in ["ORIGIN_SOURCE_INDEX.json","MEMBER_PATH_MAP.json","COMPLETE110_SOURCE_RELATION.json"]:register(N/n)
for n in ["PACKET.json","SOURCE110_REPORT.actual.json","SOURCE110_HANDOFF.actual.json"]:register(S/n)
records=[]
def read(path,row):
 assert path==row["path"]and set(row)=={"path","bytes","sha256"}
 key=(row["bytes"],row["sha256"]);local=identities.get(key)
 if local is None:raise FileNotFoundError(json.dumps(row,sort_keys=True))
 b=pathlib.Path(local).read_bytes();assert pin(b)==ident(row)
 assert path not in paths or paths[path]["row"]==row
 paths[path]=dict(row=row,local_path=local);records.append(dict(input=row,result=pin(b)));return b
Source=module("actual_source_materializer",(S/"MATERIALIZE_UNIFIED_SOURCE110.v1.py").read_bytes())
payloads,sourceproof=Source.derive(lambda r:read(r["path"],r),json.loads((S/"PACKET.json").read_bytes()))
for n,b in payloads.items():content("current/"+n,b)
assert len(payloads)==120
I=module("query_current_endpoint",(E/"query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py").read_bytes())
diag=json.loads(payloads["SOURCE_INDEX.prepared.json"])
groups={g:{n:read(r["path"],r)for n,r in diag[g].items()}for g,_ in I.GROUPS}
records.clear();paths.clear()
positive=I.endpoint(I.UNIFIED_BINDING["current_endpoint"],groups,read)
assert positive[0]==diag and len(positive[3])==110
positive_reads=list(records);positive_paths=copy.deepcopy(paths)
negatives=[]
def reject(name,expected,call):
 try:call()
 except (AssertionError,ValueError)as e:
  assert expected in str(e),(name,str(e));negatives.append(dict(name=name,rejected=True,error=str(e)))
 else:raise AssertionError("admitted "+name)
wrong=copy.deepcopy(I.UNIFIED_BINDING["current_endpoint"]);wrong["source_index"]["path"]+=".wrong"
reject("wrong_current_endpoint_path","exact unified three endpoint rows",lambda:I.endpoint(wrong,groups,read))
g={k:dict(v)for k,v in groups.items()};g["canonical_client14"].pop(sorted(g["canonical_client14"])[0])
reject("missing_complete_canonical_member","full unified group census",lambda:I.endpoint(I.UNIFIED_BINDING["current_endpoint"],g,read))
g={k:dict(v)for k,v in groups.items()};g["client14"]["heptatorch/_tensor.py"]+=b"\n"
reject("changed_complete_matching_tensor","entire current member equals fresh exact payload",lambda:I.endpoint(I.UNIFIED_BINDING["current_endpoint"],g,read))
g={k:dict(v)for k,v in groups.items()};g["source82"][I.RP]=(F/"old110/source82"/I.RP).read_bytes()
reject("substituted_previous_physical_runtime","entire current member equals fresh exact payload",lambda:I.endpoint(I.UNIFIED_BINDING["current_endpoint"],g,read))
original_binding=copy.deepcopy(I.UNIFIED_BINDING);original_report=json.loads((S/"SOURCE110_REPORT.actual.json").read_bytes())
def report_case(name,mutate,expected):
 changed=copy.deepcopy(original_report);mutate(changed);b=enc(changed)
 I.UNIFIED_BINDING=copy.deepcopy(original_binding);oldrow=I.UNIFIED_BINDING["source110_actual_report"];I.UNIFIED_BINDING["source110_actual_report"]=dict(path=oldrow["path"],**pin(b))
 def changed_read(path,row):
  if path==oldrow["path"]:assert ident(row)==pin(b);return b
  return read(path,row)
 try:reject(name,expected,lambda:I.endpoint(I.UNIFIED_BINDING["current_endpoint"],groups,changed_read))
 finally:I.UNIFIED_BINDING=copy.deepcopy(original_binding)
report_case("missing_actual_source_read",lambda r:r["runtime_input_readback"].pop(),"all original345 actual source reads")
def change_version(r):r["runtime_input_readback"][-1]["version"]["st_ino"]+=1
report_case("changed_repeated_actual_version",change_version,"stable complete source versions")
assert len(negatives)==6
plan=[positive_paths[p]["row"]for p in sorted(positive_paths)]
report=dict(schema="r54.unified-query.full-endpoint-local-validation.v1",integration=pin((E/"query-page-cursor-v1/PAGE_CURSOR_QUERY_INTEGRATION.py").read_bytes()),status="PASS_COMPLETE_OLD_AND_NEW_ENDPOINT_RELATIONS_ONLY",complete_input_count=len(plan),complete_input_bytes=sum(r["bytes"]for r in plan),complete_ordered_read_count=len(positive_reads),ordered_reads=positive_reads,complete_read_set=plan,all_six_negative_controls=negatives,complete_original_prior_endpoint_executed=True,complete_source110_pure_producer_executed=True,all345_actual_source_read_records_checked=True,all120_actual_output_bytes_checked=True,models_executed=False,H_executed=False,full_SOURCE_admission=None)
(D/"ENDPOINT_LOCAL_CHECK.json").write_bytes(enc(report));(D/"ENDPOINT_READ_SET.json").write_bytes(enc(plan));(D/"LOCAL_BINDINGS.json").write_bytes(enc(positive_paths));(D/"SOURCE110_FRESH_DERIVE.json").write_bytes(enc(sourceproof))
print(json.dumps(dict(status=report["status"],inputs=len(plan),reads=len(positive_reads),refusals=len(negatives),report=pin(enc(report))),sort_keys=True))
