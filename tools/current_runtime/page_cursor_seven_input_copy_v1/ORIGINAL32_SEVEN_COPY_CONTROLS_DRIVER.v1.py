import ast,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def unique(items):
 d={}
 for k,v in items:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def whole(r):
 b=r["whole_utf8"].encode();need(pin(b)==ident(r),"whole inverse side");return b
def inverse(x,expected):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"exact candidate")
 v=a;positions=[]
 for e in x["edits"]:
  f,t=e["before"].encode(),e["after"].encode()
  need(v.count(f)==1 and pin(v)==e["whole_before"],"unique whole forward")
  at=v.index(f);need(at==e["offset"],"exact offset");positions.append(at)
  v=v[:at]+t+v[at+len(f):];need(pin(v)==e["whole_after"],"whole forward output")
 need(v==b,"whole forward")
 for e,at in reversed(list(zip(x["edits"],positions))):
  f,t=e["before"].encode(),e["after"].encode();need(v[at:at+len(t)]==t,"reverse span")
  v=v[:at]+f+v[at+len(t):];need(pin(v)==e["whole_before"],"whole reverse")
 need(v==a,"entire inverse")
 return dict(before=pin(a),after=pin(b),edits=len(positions))
def metadata(x,expected,key):
 a,b=whole(x["before"]),whole(x["after"]);need(b==expected,"whole metadata after")
 before,restored=parse(a),parse(b)
 for field in x[key]:
  parts=field.split("/");old,current=before,restored
  for k in parts[:-1]:old,current=old[k],current[k]
  if parts[-1]in old:current[parts[-1]]=old[parts[-1]]
  else:current.pop(parts[-1])
 need(enc(restored)==enc(before),"only declared complete metadata fields")
 return dict(before=pin(a),after=pin(b),fields=x[key])
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole new file readback");return dict(path=str(p),**pin(b))
def module(name,b):
 ast.parse(b);m=types.ModuleType(name);m.__file__=name;exec(compile(b,name,"exec"),m.__dict__);return m

import re,stat,traceback,zlib,base64
ROOT=Path("/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1")
LOGICAL_ROOT="/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2"
BINDER=dict(bytes=53906,sha256="3be622ef405022b2eb9425e64fa89a0adf8c61c62a989e84c88eac936f5e6309")
EXTRA={"controls":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ORIGINAL32_LEGACY_REFERENCE_CONTROLS.v3.py","bytes":12966,"sha256":"f1b232995ba4b1db480f333020ca7af667f754d3f43a29acabb78010a4f56097"},"archive_controls":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/SOURCE_V5_ARCHIVE_REFERENCE_CONTROLS.v1.py","bytes":8898,"sha256":"4b277d10040129d35c1edcf5c96faecc8e6d0e3917d74824980b8abd667e081f"},"binder_inverse":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/SEVEN_COPY_BINDER_WHOLE_INVERSE.v3.json","bytes":115367,"sha256":"11fc3863f5b0abd1c42c8b0bc0917cbda89d321579bd8d87507fc37222189f1c"},"fixtures":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/LEGACY_REFERENCE_ORIGINAL_FIXTURES.v2.json","bytes":412459,"sha256":"1dad6dd9285fa418d69ba3ff7b5f159a727b3df9efd72aed35b2b1fe58b95f9e"},"controls_inverse":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/LEGACY_REFERENCE_CONTROLS_WHOLE_INVERSE.v3.json","bytes":29437,"sha256":"a75a469daf6f368ca4d4ecb21e57437802398f6e9972165f938972d55ade0747"},"copy_controls":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ORIGINAL32_SEVEN_COPY_CONTROLS.v1.py","bytes":12799,"sha256":"83cb3c7cd10eab6ab15c01f98d99d57bd8f65309e69c71739850f0af26fd10da"},"copy_fixtures":{"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/SEVEN_COPY_ORIGINAL_FIXTURES.v1.json","bytes":142711,"sha256":"3cb4ae83bad2a9caea13a77a9ac998c30d16361cc878a1ca6841fa66d12d7495"},"ai_io":{"bytes":36501,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-source-controls-v5/AI_SOURCE_IO.py","sha256":"e67c6e7ce2ca8c28cfdec3869eb4b742a7d5d5f229fa79a718b275a9d96848aa"},"ai_settings":{"bytes":4127,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-source-controls-v5/IO_BINDINGS.json","sha256":"d66da88e532c4174322f9b0a35b136148a4e7681e21ddb87f6ba02317327d5f6"},"stage_manifest":{"bytes":4250,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-source-controls-v5/CONTROL_MANIFEST.json","sha256":"70d4ab70b660553b87b6857222a25322e80d27292d4b3429ccdf54a8870aa7c4"},"directory_aliases":{"bytes":189465,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v2/DIRECTORY_ALIASES.json","sha256":"3e807535114af9462dc6d5d943c6c4d8de29bdcfae8b4e2573084778376e3764"},"previous_proof":{"bytes":1391716,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/original32-legacy-reference-controls-actual-v3/COMPLETE_CONTROLS.json.zlib","sha256":"af1bf8052fbaeb2fbb0c4f3760c3c82088742261b20250b27435ca45a0dc5da0"}}
MANIFEST=dict(bytes=72960,sha256="9bae92a11bb0825d7986194c1d8e50d3e41c429d15e007eb621d06a4a98b8317")
ALIASES=dict(bytes=871023,sha256="1d995af43b0759dbb6076d3fad60298de203acee5670d8e4d71439508ee61442")
GUARD=dict(bytes=2346,sha256="54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9")
BUDGET=dict(cpu_seconds=15,alarm_seconds=30,timeout_seconds=35,memory_max_bytes=536870912)
READS={}
READ_CALLS=0
def stable_read(r):
 global READ_CALLS
 need(type(r)is dict and all(k in r for k in("path","bytes","sha256")),"full source input")
 p=Path(r["path"]);need(p.is_absolute()and str(p)==r["path"]and ".."not in p.parts and type(r["bytes"])is int and r["bytes"]>=0,"absolute regular input")
 parent=os.open("/",os.O_RDONLY|os.O_DIRECTORY)
 try:
  for part in p.parts[1:-1]:
   child=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);os.close(parent);parent=child
  fd=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=parent)
  try:
   before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and before.st_size==r["bytes"],"whole ordinary pinned input")
   with os.fdopen(fd,"rb",closefd=False)as f:b=f.read(r["bytes"]+1)
   after=os.fstat(fd);named=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
   stamp=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink,s.st_mode,s.st_uid,s.st_gid)
   need(stamp(before)==stamp(after)==stamp(named)and pin(b)==ident(r),"whole stable input bytes and directory entry")
  finally:os.close(fd)
 finally:os.close(parent)
 prior=READS.get(r["path"]);rr=dict(path=r["path"],**pin(b))
 need(prior is None or prior["row"]==rr,"one immutable identity per physical input")
 READS[r["path"]]=dict(row=rr,calls=1 if prior is None else prior["calls"]+1);READ_CALLS+=1
 return b

def alarm_handler(_signum,_frame):raise TimeoutError("bounded whole legacy-reference census")
def pointer_part(value):return str(value).replace("~","~0").replace("/","~1")
def inspect_value(B,value,pointer,invalid,counts):
 if type(value)is dict:
  if {"path","bytes","sha256"}<=set(value):
   counts["reference_rows"]+=1
   try:B.full(value)
   except ValueError as error:
    need(str(error)=="entire normalized immutable file identity","only original full-row predicate refusal is classified")
    invalid.append(dict(pointer=pointer,whole_row=value,error_type=type(error).__name__,error=str(error)))
   else:counts["absolute_valid_rows"]+=1
  for key,child in value.items():inspect_value(B,child,pointer+"/"+pointer_part(key),invalid,counts)
 elif type(value)is list:
  for index,child in enumerate(value):inspect_value(B,child,pointer+"/"+str(index),invalid,counts)
OWNED_OUTPUT=None
RESULTS={}
def main():
 global OWNED_OUTPUT
 started=time.monotonic();cpu=time.process_time()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated complete controls")
 request_raw=sys.stdin.buffer.read(65537);need(len(request_raw)<=65536,"bounded entire request");q=parse(request_raw)
 base_keys={"schema","ready","driver","binder","manifest","aliases","guard","logical_root","output","resource"}
 need(type(q)is dict and set(q)==base_keys|set(EXTRA),"closed complete legacy controls request")
 need(q["schema"]=="r47.original32.complete-seven-copy-and-legacy-controls.v1"and q["ready"]is True,"explicit ready legacy controls")
 need(q["logical_root"]==LOGICAL_ROOT and q["resource"]==BUDGET,"fixed original legacy scope and finite budget")
 for name,expected in(("binder",BINDER),("manifest",MANIFEST),("aliases",ALIASES),("guard",GUARD)):
  need(ident(q[name])==expected,"fixed complete input "+name)
 for name,row in EXTRA.items():need(q[name]==row,"complete additional actual control "+name)
 out=Path(q["output"]);need(out==ROOT/"original32-seven-copy-controls-actual-v1"and not out.exists(),"fresh independent controls output")
 need(Path(__file__)==Path(q["driver"]["path"]),"actual fixed controls driver")
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));signal.signal(signal.SIGALRM,alarm_handler);signal.alarm(30)
 fixed={name:stable_read(q[name])for name in("driver","binder","manifest","aliases","guard",*EXTRA)}
 manifest=parse(fixed["manifest"]);aliases_doc=parse(fixed["aliases"]);fixtures=parse(fixed["fixtures"])
 need(type(manifest["files"])is dict and len(manifest["files"])==445
      and sum(r["bytes"]for r in manifest["files"].values())==20137931,"entire actual445 original legacy file population")
 B=module("_r47_complete_legacy_reference_binder",fixed["binder"]);G=module("_r47_original_census_no_effects",fixed["guard"])
 X=module("_r47_unchanged_archive_method_controls",fixed["archive_controls"])
 Y=module("_r47_complete_legacy_method_controls",fixed["controls"])
 Z=module("_r47_exact_seven_copy_controls",fixed["copy_controls"])
 IO=module("_r47_unchanged_actual_IO",fixed["ai_io"])
 need(B.ident(B.SMALL_ARCHIVE_HANDOFF)==dict(bytes=1802,sha256="44b1793699486abee5ce3e337a151bb249b050837050004e2bd1a5610632a60a"),"original completed archive version")
 binder_inverse=parse(fixed["binder_inverse"]);inverse_fact=inverse(binder_inverse,fixed["binder"])
 need(inverse_fact["edits"]==2,"exact two complete binder edits")
 controls_inverse_fact=inverse(parse(fixed["controls_inverse"]),fixed["controls"])
 need(controls_inverse_fact["edits"]==3,"all retained and added method controls through complete inverse")
 original_binder=whole(binder_inverse["before"])
 def segment(raw,start,end):
  begin=raw.index(start);return raw[begin:raw.index(end,begin)]
 registration=b' E.bind_seven_model_copy(AIIO,R["explicit_ai_io_binding"]["query_binding"])\n'
 need(fixed["binder"].count(registration)==1,"one exact added copy registration before original IO verifier")
 restored_source=fixed["binder"].replace(registration,b"",1)
 need(segment(original_binder,b"def full(row):",b"class Evidence:")==segment(fixed["binder"],b"def full(row):",b"class Evidence:")
      and segment(original_binder,b" def references(self,value):",b" def legacy_document_references")==segment(fixed["binder"],b" def references(self,value):",b" def legacy_document_references")
      and segment(original_binder,b" def legacy_document_references",b" def bind_ai_io")==segment(fixed["binder"],b" def legacy_document_references",b" def bind_seven_model_copy")
      and segment(original_binder,b" def fread(self,path,expected=None):",b" def final(self):")==segment(fixed["binder"],b" def fread(self,path,expected=None):",b" def final(self):")
      and original_binder[original_binder.index(b"def closure(E,"):]==restored_source[restored_source.index(b"def closure(E,"):],
      "complete original predicates and exact one-call source restoration; unique fread unchanged")
 aliases={}
 for entry in aliases_doc["aliases"]:
  logical=B.full(entry["logical"]);actual=B.full(entry["actual"])
  need(logical["path"]not in aliases and ident(logical)==ident(actual)and entry["complete_bytes_equal"]is True,"whole one-to-one fixed input alias")
  aliases[logical["path"]]=dict(logical=logical,actual=actual)
 need(len(aliases)==1046 and sum(r["logical"]["bytes"]for r in aliases.values())==249582537,"entire original1046 alias population")
 need(aliases[LOGICAL_ROOT+"/CONTROL_MANIFEST.json"]["actual"]==q["manifest"],"actual manifest is its frozen logical alias")
 fixture_docs={}
 for d in fixtures["all_original_invalid_documents"]:
  need(d["name"]not in fixture_docs and aliases[d["logical"]["path"]]==dict(logical=d["logical"],actual=d["actual"])
       and pin(d["whole_original_utf8"].encode())==ident(d["logical"]),"entire original fixture alias and bytes")
  fixture_docs[d["name"]]=d
 need(len(fixture_docs)==5,"all five real original fixture documents")
 population=[];documents=[];bad_documents=[];all_invalid=[];totals=dict(reference_rows=0,absolute_valid_rows=0)
 def no_reference_read(row):raise AssertionError("document classification cannot read referenced metadata files")
 E=B.Evidence(no_reference_read);E.ai_aliases=aliases
 out.mkdir(mode=0o700);OWNED_OUTPUT=out
 saved={name:put(out/(name.upper()+(".py"if name in("driver","binder","guard","controls","archive_controls","copy_controls","ai_io")else".json.zlib"if name=="previous_proof"else".json")),raw)for name,raw in fixed.items()}
 saved["request"]=put(out/"REQUEST.json",request_raw)
 guard=G.NoEffects()
 with guard:
  archive=fixture_docs["model_records/HANDOFF.json"]
  RESULTS["archive"]=X.verify(B,archive["whole_original_utf8"].encode(),archive["actual"])
  need(RESULTS["archive"]["positive_count"]==5 and RESULTS["archive"]["negative_count"]==36,"unchanged original archive5+36 population")
  RESULTS["legacy"]=Y.verify(B,fixtures)
  need(RESULTS["legacy"]["positive_count"]==13 and RESULTS["legacy"]["negative_count"]==113,"entire new legacy13+113 population")
  previous_decoder=zlib.decompressobj();previous_raw=previous_decoder.decompress(fixed["previous_proof"],6881661)
  need(pin(previous_raw)==dict(bytes=6881660,sha256="d623d2862cbcf1afce4ee3948cabb3f1124d37b1e6b91595b161a7a97c3194e3")
       and previous_decoder.eof and not previous_decoder.unused_data and not previous_decoder.unconsumed_tail
       and previous_decoder.flush()==b"","entire previous actual18/149 proof, bounded EOF")
  previous=parse(previous_raw)
  need(RESULTS["archive"]==previous["original_archive_method_controls"]
       and RESULTS["legacy"]==previous["complete_legacy_method_controls"],
       "all previous18 positives and149 negatives complete result objects unchanged")
  CE=B.Evidence(stable_read)
  actual_io=IO.AliasIO(CE.fread,parse(fixed["ai_settings"]),q["ai_settings"],fixed["aliases"],
       fixed["directory_aliases"],parse(fixed["stage_manifest"]),q["stage_manifest"])
  CE.bind_ai_io(actual_io)
  RESULTS["seven_copy"]=Z.verify(B,IO,CE,actual_io,parse(fixed["copy_fixtures"]),stable_read)
  need(RESULTS["seven_copy"]["positive_count"]==4 and RESULTS["seven_copy"]["negative_count"]==40,
       "entire derived-copy regression4 and40 negatives")
  CE.final()
  for ordinal,(name,identity)in enumerate(manifest["files"].items(),1):
   rel=Path(name);need(not rel.is_absolute()and ".."not in rel.parts and str(rel)==name,"whole normalized legacy member")
   logical=dict(path=str(Path(LOGICAL_ROOT)/rel),**ident(identity))
   need(logical["path"]in aliases and aliases[logical["path"]]["logical"]==logical,"every complete manifest row occurs in actual1046")
   actual=aliases[logical["path"]]["actual"];raw=stable_read(actual);E.note(logical)
   member=dict(ordinal=ordinal,name=name,logical=logical,actual=actual,entire_bytes_read=True);population.append(member)
   if not name.endswith(".json"):continue
   value=parse(raw);invalid=[];counts=dict(reference_rows=0,absolute_valid_rows=0)
   inspect_value(B,value,"",invalid,counts)
   for key in totals:totals[key]+=counts[key]
   classification=E.document_references(logical,raw)
   if name in fixture_docs:
    need(raw==fixture_docs[name]["whole_original_utf8"].encode()
         and invalid==fixture_docs[name]["invalid_reference_rows"],"actual whole original relative fixture unchanged")
   schema=value.get("schema")if type(value)is dict else None
   record=dict(member=member,schema=schema,top_level_type=type(value).__name__,counts=counts,
               invalid_reference_rows=invalid,complete_classification=classification)
   documents.append(record)
   if invalid:
    bad_documents.append(dict(**record,whole_original_utf8=raw.decode("utf-8")))
    all_invalid.extend(dict(member=name,schema=schema,**r)for r in invalid)
  need(len(population)==445 and len(documents)==275 and len(bad_documents)==5 and len(all_invalid)==371
       and totals==dict(reference_rows=2604,absolute_valid_rows=2233),"all original445/275/371 census facts exactly retained")
  kinds={}
  for d in documents:
   kind=d["complete_classification"]["kind"];kinds[kind]=kinds.get(kind,0)+1
  need(kinds==dict(ordinary_absolute_references=270,fixed_legacy_rooted_metadata=4,
                  fixed_archive_rooted_pending_metadata=1),"only exact five legacy document roles receive explicit projections")
  for member in population:stable_read(member["actual"])
  for name in fixed:need(stable_read(q[name])==fixed[name],"complete fixed input final read "+name)
 need(not guard.events and not guard.stdout.getvalue()and not guard.stderr.getvalue(),"controls have no model/process/write/output side effect")
 catalog=[dict(path=path,complete_versions=[E.catalog[path][key]for key in sorted(E.catalog[path])])for path in sorted(E.catalog)]
 proof=dict(schema="r47.original32.complete-seven-copy-and-legacy-controls-proof.v1",
   original_archive_method_controls=RESULTS["archive"],complete_legacy_method_controls=RESULTS["legacy"],
    complete_seven_copy_controls=RESULTS["seven_copy"],previous_entire18_149_results_equal=True,
    exact_copy_actual_input_read_rows=[CE.observed[p]for p in sorted(CE.observed)],
   exact_binder_inverse=inverse_fact,exact_controls_inverse=controls_inverse_fact,original_manifest=q["manifest"],alias_input=q["aliases"],
   complete_population=population,all275_documents=documents,complete_invalid_documents=bad_documents,
   original_relative_rows=all_invalid,all_original445_final_reads=True,all_fixed_final_reads=True,
   complete_metadata_catalog=catalog,metadata_catalog_is_not_actual_file_authority=True,
   all_ambiguous_metadata_paths=[r for r in catalog if len(r["complete_versions"])>1],
   complete_input_reads=dict(read_calls=READ_CALLS,rows=[READS[p]for p in sorted(READS)]),
   original_full_row_predicate_unchanged=True,original_source_machine_algorithms_unchanged=True,
   binder_verify_executed=False,models_executed=False,compiler_or_native_executed=False,full_SOURCE_admission=None)
 proof_raw=enc(proof);compressed=zlib.compress(proof_raw,1)
 d=zlib.decompressobj();need(d.decompress(compressed)==proof_raw and d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b"","whole controls archive inverse")
 proof_row=put(out/"COMPLETE_CONTROLS.json.zlib",compressed)
 report=dict(schema="r47.original32.complete-seven-copy-and-legacy-controls-actual.v1",status="PASS_COMPLETE_SEVEN_COPY_AND_LEGACY_CONTROLS_ONLY",
   original_archive_positive=5,original_archive_negative=36,legacy_positive=13,legacy_negative=113,
    seven_copy_positive=4,seven_copy_negative=40,previous_entire18_149_results_equal=True,
   original_files=445,original_JSON_documents=275,total_original_bytes=20137931,original_relative_document_count=5,
   original_relative_row_count=371,counts=totals,classification_kinds=kinds,
   metadata_catalog_paths=len(catalog),ambiguous_metadata_paths=[r for r in catalog if len(r["complete_versions"])>1],
   proof=dict(compressed=proof_row,decoded=pin(proof_raw)),fixed=saved,resource=BUDGET,
   elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
   all_original445_final_reads=True,original_full_row_predicate_unchanged=True,
   original32_executed=False,complete_binding_executed=False,SOURCE_executed=False,models_executed=False,compiler_or_native_executed=False,
   no_effects_events=guard.events,full_SOURCE_admission=None)
 rr=put(out/"REPORT.json",enc(report));signal.alarm(0)
 print(json.dumps(dict(status=report["status"],report=rr,proof=proof_row,
  positive=22,negative=189,original_files=445,original_JSON_documents=275),sort_keys=True),flush=True)
 return 0
if __name__=="__main__":
 try:raise SystemExit(main())
 except SystemExit:raise
 except BaseException as error:
  signal.alarm(0);failure=dict(schema="r47.original32.complete-seven-copy-and-legacy-controls-failure.v1",
   error_type=type(error).__name__,error=str(error),traceback=traceback.format_exception(type(error),error,error.__traceback__),
   completed_method_results=RESULTS,full_SOURCE_admission=None)
  if OWNED_OUTPUT is not None:
   row=put(OWNED_OUTPUT/"FAILURE.json",enc(failure));print(json.dumps(dict(status="FAIL_SEVEN_COPY_AND_LEGACY_CONTROLS",failure=row),sort_keys=True),flush=True)
  else:sys.stderr.write("".join(failure["traceback"]))
  raise SystemExit(1)
