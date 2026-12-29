"""Materialize complete original SOURCE input bytes and real directory trees; no SOURCE/model execution."""
import hashlib,json,os,resource,signal,stat,sys,time,traceback,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def pairs(rows):
 value={}
 for k,v in rows:need(k not in value,"duplicate JSON key");value[k]=v
 return value
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ordinary(path):
 p=Path(path);need(p.is_absolute()and all(x not in(".","..")for x in p.parts),"absolute canonical file")
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlink in complete path")
 return p
def read(row):
 path=ordinary(row["path"]);fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary single-link input")
  need(before.st_size==row["bytes"],"entire input size")
  with os.fdopen(fd,"rb",closefd=False)as f:raw=f.read(row["bytes"]+1)
  after=os.fstat(fd);last=path.lstat()
  need(all(getattr(before,k)==getattr(after,k)==getattr(last,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"whole stable file")
 finally:os.close(fd)
 need(pin(raw)==ident(row),"whole original bytes "+str(path));return raw
def put(path,raw):
 raw=raw if type(raw)is bytes else enc(raw);path=ordinary(path);path.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 row=dict(path=str(path),**pin(raw));need(read(row)==raw,"complete create-only readback")
 dfd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(dfd)
 finally:os.close(dfd)
 return row

import base64,subprocess
FIELDS=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
ACTUAL_FIELDS=FIELDS+("st_mode","st_nlink","st_uid","st_gid")
OLD_ROOT="/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1"
def entity(s):return {k:getattr(s,k)for k in ACTUAL_FIELDS}
def row(r):
 need(type(r)is dict and set(r)=={"path","bytes","sha256"}and type(r["bytes"])is int and r["bytes"]>=0
  and type(r["sha256"])is str and len(r["sha256"])==64 and all(c in"0123456789abcdef"for c in r["sha256"]),"entire immutable row")
 p=ordinary(r["path"]);need(str(p)==r["path"]and not r["path"].startswith("//")and"\0"not in r["path"],"normalized absolute row")
 return r
def read_entity(r):
 row(r);p=ordinary(r["path"]);before=entity(p.stat());b=read(r);after=entity(p.stat())
 need(before==after and stat.S_ISREG(before["st_mode"])and before["st_nlink"]==1,"same actual nine-field entity around original complete reader")
 return b,before
def put_entity(p,b):
 r=put(p,b);raw,e=read_entity(r);need(raw==(b if type(b)is bytes else enc(b)),"whole actual created output")
 return r,e
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"strict pure I/O process")
 resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(120)
 need(len(sys.argv)==3,"exact request path and hash")
 qp=ordinary(sys.argv[1]);qraw=qp.read_bytes();need(pin(qraw)["sha256"]==sys.argv[2],"exact complete request")
 qr=dict(path=str(qp),**pin(qraw));qraw,qe=read_entity(qr);q=parse(qraw)
 need(set(q)=={"schema","controller","old_aliases","old_directories","source_report","source_custody","source_payload","source_payload_decoded","input_root","output","resource"}
  and q["schema"]=="r47.ai-source.append-original189-model-inputs.v1","complete exact closure request")
 need(q["input_root"]==OLD_ROOT and q["resource"]==dict(cpu_seconds=30,alarm_seconds=120,address_space_bytes=536870912),"original complete input copy budget")
 controller,ce=read_entity(q["controller"]);need(q["controller"]["path"]==str(Path(__file__).absolute()),"actual full controller")
 old_raw,oe=read_entity(q["old_aliases"]);directory_raw,de=read_entity(q["old_directories"])
 old=parse(old_raw);old_dir=parse(directory_raw);old_rows=old["aliases"]
 need(len(old_rows)==857 and sum(x["logical"]["bytes"]for x in old_rows)==185126694
  and len(old_dir["directories"])==129 and len(old_dir["closed_scopes"])==10,"entire original857 and real directory graph")
 out=ordinary(q["output"]);need(not out.exists(),"new independent metadata and transfer root");out.mkdir(parents=True)
 transport=out/"transport";transport.mkdir();started=time.monotonic();cpu=time.process_time();copies=[];created=[];initial={}
 R=dict(schema="r47.ai-source.complete-original300-input-closure-result.v1",status="RUNNING",SOURCE_executed=False,HIA_interpreter_executed=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
 try:
  old_by_path={};donors={}
  for a in old_rows:
   need(set(a)=={"logical","actual","complete_bytes_equal","evidence"}and a["complete_bytes_equal"]is True,"complete original alias row")
   logical,actual=row(a["logical"]),row(a["actual"]);p=logical["path"]
   need(p not in old_by_path and actual["path"]==OLD_ROOT+"/logical"+p and ident(logical)==ident(actual),"one fixed old alias")
   b,e=read_entity(actual);initial[p]=e;old_by_path[p]=a;donors.setdefault((logical["bytes"],logical["sha256"]),[]).append(a)
  def scp(source,name):
   row(source);need(source["path"].startswith("/home/qian-qi/HeptaTorch-work/")and all(c.isalnum()or c in"/._-"for c in source["path"]),"fixed original desktop source")
   target=transport/name;need(not target.exists(),"new exact SCP destination")
   command=["/usr/bin/scp","-q","-oBatchMode=yes","-oStrictHostKeyChecking=yes","desktop-ts:"+source["path"],str(target)]
   start=time.monotonic_ns();p=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=40,check=False)
   r=dict(path=str(target),**ident(source))
   receipt=dict(command=command,exit_code=p.returncode,stdout_hex=p.stdout.hex(),stderr_hex=p.stderr.hex(),
    elapsed_ns=time.monotonic_ns()-start,source=source,actual=r,whole_bytes_verified=False);copies.append(receipt)
   need(p.returncode==0 and p.stdout==b""and p.stderr==b"","authenticated original complete transfer")
   b,e=read_entity(r);receipt["whole_bytes_verified"]=True;return r,b,e
  sr,sraw,se=scp(q["source_report"],"ORIGIN_REPORT.json");report=parse(sraw)
  need(report["status"]=="PASS_ORIGINAL300_SOURCE_ENTITIES_AND_EXACT27_TRANSPORT_ONLY"
   and report["custody"]==q["source_custody"]
   and {k:report["transport"][k]for k in("path","bytes","sha256")}==q["source_payload"]
   and report["transport"]["decoded"]==q["source_payload_decoded"],"actual complete source preparation graph")
  source_custody,craw,cse=scp(q["source_custody"],"SOURCE_ENTITY_CUSTODY.json");origin=parse(craw)
  payload_row,compressed,pe=scp(q["source_payload"],"MISSING27_PAYLOAD.json.zlib")
  need(origin["status"]=="PASS_ALL300_ORIGINAL_SOURCE_ENTITIES_AND_BYTES"
   and origin["complete_old_aliases"]==q["old_aliases"]
   and origin["complete_file_count"]==300 and origin["complete_bytes"]==97308752
   and origin["all_source_entities_checked_before_and_after"]is True and origin["all_source_bytes_checked_before_and_after"]is True
   and origin["all_inputs_unchanged"]is True and origin["all276_original_control_entities_equal"]is True,
   "actual whole300 source entity and byte verification")
  previous_raw=origin["previous_report_utf8"].encode();need(pin(previous_raw)==ident(origin["previous_report"]),"whole original actual report bytes")
  previous=parse(previous_raw);population=previous["all_inputs"];need(len(population)==300,"complete original300 domain")
  z=zlib.decompressobj();decoded=z.decompress(compressed,q["source_payload_decoded"]["bytes"]+1)
  need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(decoded)==q["source_payload_decoded"],"entire one-stream original transport")
  packed=parse(decoded);need(enc(packed)==decoded and packed["schema"]=="r47.ai-source.original-missing27-exact-bytes.v1"
   and packed["source_report"]==origin["previous_report"]and len(packed["files"])==27,"canonical entire source27 packet")
  payloads={}
  for item in packed["files"]:
   need(set(item)=={"logical","data_base64"},"complete original payload row");logical=row(item["logical"])
   need(logical["path"]not in payloads,"one original payload per logical file")
   b=base64.b64decode(item["data_base64"],validate=True);need(pin(b)==ident(logical),"whole original transferred payload")
   payloads[logical["path"]]=dict(logical=logical,raw=b)
  need(sum(len(x["raw"])for x in payloads.values())==28058595,"all original27 byte lengths")
  del compressed,decoded,packed,b
  source_rows={};missing=[]
  for s in origin["rows"]:
   need(set(s)=={"logical","original_expected_entity","observed_source_entity","route","donor"},"complete source entity row")
   logical=row(s["logical"]);p=logical["path"]
   need(p not in source_rows and p in population and ident(population[p])==ident(logical)
    and set(population[p])=={"bytes","sha256","physical"}and set(s["original_expected_entity"])==set(FIELDS)
    and set(s["observed_source_entity"])==set(ACTUAL_FIELDS)
    and all(type(s["observed_source_entity"][k])is int for k in ACTUAL_FIELDS)
    and s["original_expected_entity"]==population[p]["physical"]=={k:s["observed_source_entity"][k]for k in FIELDS},
    "entire source row tied to original actual entity")
   source_rows[p]=s
   if p in old_by_path:
    need(old_by_path[p]["logical"]==logical and s["route"]=="existing_logical_alias"and s["donor"]==old_by_path[p]["actual"],"all111 existing aliases exact")
   else:
    choices=sorted(donors.get((logical["bytes"],logical["sha256"]),[]),key=lambda x:x["actual"]["path"])
    donor=choices[0]["actual"]if choices else None
    expected_route="new_logical_existing_bytes"if choices else"new_exact_payload"
    need(s["route"]==expected_route and s["donor"]==donor,"original whole-pin donor selection unchanged")
    missing.append(dict(logical=logical,route=expected_route,donor=donor))
  need(len(source_rows)==300 and set(source_rows)==set(population)and len(missing)==189
   and missing==origin["additional_aliases"]and sum(x["logical"]["bytes"]for x in missing)==64455843,"entire derived original missing189 closure")
  need({x["logical"]["path"]for x in missing if x["route"]=="new_exact_payload"}==set(payloads)
   and len([x for x in missing if x["route"]=="new_logical_existing_bytes"])==162,"all27 and162 complete source routes")
  for item in missing:
   target=ordinary(OLD_ROOT+"/logical"+item["logical"]["path"])
   need(not target.exists(),"all189 destinations are fresh before any logical input is created")
  aliases=list(old_rows)
  for item in missing:
   logical=item["logical"];p=logical["path"]
   need(not any(p.startswith(s["logical"]+"/")for s in old_dir["closed_scopes"]),"new inputs cannot alter any original closed scope")
   if item["donor"]is not None:
    b,e=read_entity(item["donor"]);need(e==initial[next(a["logical"]["path"]for a in old_rows if a["actual"]==item["donor"])],"same existing source entity through copy")
   else:
    need(payloads[p]["logical"]==logical,"one exact transferred logical row");b=payloads[p]["raw"]
   actual,e=put_entity(Path(OLD_ROOT+"/logical"+p),b)
   need(ident(actual)==ident(logical),"whole actual newly materialized input")
   alias=dict(logical=logical,actual=actual,complete_bytes_equal=True,evidence="original300_explicit_entity_relocation_v2")
   aliases.append(alias);created.append(dict(logical=logical,actual=actual,actual_entity=e,source_route=item["route"],source_donor=item["donor"]))
  del payloads,b
  need(aliases[:857]==old_rows and len(aliases)==1046 and sum(x["logical"]["bytes"]for x in aliases)==249582537,"all original857 entire rows preserved in complete1046 graph")
  amap={a["logical"]["path"]:a for a in aliases};need(len(amap)==1046 and len({a["actual"]["path"]for a in aliases})==1046,"one-to-one entire file map")
  expected_actual={a["actual"]["path"]for a in aliases};actual_files=set()
  for p in Path(OLD_ROOT+"/logical").rglob("*"):
   need(not p.is_symlink(),"real complete hierarchy has no symbolic member")
   st=p.lstat();need(stat.S_ISREG(st.st_mode)or stat.S_ISDIR(st.st_mode),"ordinary actual complete hierarchy")
   if stat.S_ISREG(st.st_mode):need(st.st_nlink==1,"single actual hierarchy member");actual_files.add(str(p))
  need(actual_files==expected_actual,"real entire1046 hierarchy matches its complete map")
  final_entities={}
  created_by={x["logical"]["path"]:x for x in created}
  for a in aliases:
   p=a["logical"]["path"];b,e=read_entity(a["actual"])
   expected=initial[p]if p in initial else created_by[p]["actual_entity"]
   need(e==expected,"same actual file entity on final complete1046 read");final_entities[p]=e
  directories={x["logical"]:x["actual"]for x in old_dir["directories"]}
  for item in missing:
   p=Path(item["logical"]["path"]).parent
   while str(p).startswith(("/home/qian-qi/HeptaTorch-work","/home/qq/HeptaTorch-work")):
    actual=ordinary(OLD_ROOT+"/logical"+str(p));need(actual.is_dir(),"real appended input directory")
    need(str(p)not in directories or directories[str(p)]==str(actual),"all original real directory locators unchanged")
    directories[str(p)]=str(actual);p=p.parent
  for scope in old_dir["closed_scopes"]:
   actual=ordinary(scope["actual"]);names=sorted(p.relative_to(actual).as_posix()for p in actual.rglob("*")if p.is_file())
   need(names==scope["expected_relative_files"]==scope["actual_relative_files"]and len(names)==scope["expected_count"],
    "each original closed real directory remains exact")
  new_alias_value=dict(schema="r47.ai-source.complete-original300-input-aliases.v2",aliases=aliases,
   previous_source=q["old_aliases"],previous_logical_rows_retained=857,previous_actual_rows_retained=857,
   all_old_alias_rows_entirely_unchanged=True,logical_paths_unmodified=True,source_indices_unmodified=True,full_SOURCE_admission=None)
  ar,_=put_entity(out/"READ_ALIASES.json",new_alias_value)
  dr,_=put_entity(out/"DIRECTORY_ALIASES.json",dict(schema="r47.ai-source.complete-original300-real-directory-aliases.v2",
   directories=[dict(logical=k,actual=v)for k,v in sorted(directories.items())],closed_scopes=old_dir["closed_scopes"],
   complete_file_aliases=ar,virtual_inventory_used_instead_of_rglob=False,full_SOURCE_admission=None))
  relations=[];entities=set()
  for p in sorted(source_rows):
   s=source_rows[p];a=amap[p];e=final_entities[p];which=(e["st_dev"],e["st_ino"])
   need(which not in entities,"each mapped source has one independent actual destination entity");entities.add(which)
   relations.append(dict(logical=s["logical"],actual=a["actual"],original_expected_entity=s["original_expected_entity"],
    observed_source_entity=s["observed_source_entity"],actual_entity=e,source_route=s["route"]))
  cr,_=put_entity(out/"MODEL300_COPY_ENTITY_CUSTODY.json",dict(schema="r47.ai-source.complete-model300-copy-entity-custody.v1",
   status="PASS_ALL1046_BYTES_AND300_ENTITY_RELOCATIONS_ONLY",previous_aliases=q["old_aliases"],current_aliases=ar,
   original_source_custody=source_custody,original_source_report=origin["previous_report"],complete_file_count=1046,original_file_count=857,
   all_original_alias_rows_preserved=True,all_inputs_unchanged=True,original300_count=300,rows=relations,
   actual_destination_host=dict(uname=list(os.uname()),uid=os.getuid(),gid=os.getgid()),full_SOURCE_admission=None))
  for rr,oldbytes,olde in((q["old_aliases"],old_raw,oe),(q["old_directories"],directory_raw,de),(q["controller"],controller,ce),(qr,qraw,qe),
    (sr,sraw,se),(source_custody,craw,cse)):
   b,e=read_entity(rr);need(b==oldbytes and e==olde,"all actual control and source-custody entities unchanged")
  _,e=read_entity(payload_row);need(e==pe,"whole transferred packet unchanged")
  R.update(status="PASS_ALL1046_COMPLETE_INPUTS_AND_ORIGINAL300_REAL_ENTITY_RELATIONS_ONLY",
   read_aliases=ar,directory_aliases=dr,custody=cr,source_origin_custody=source_custody,source_origin_report=sr,
   transport=payload_row,scp=copies,old_aliases_preserved=857,new_logical_inputs=189,new_payload_inputs=27,
   new_payload_bytes=28058595,new_whole_pin_copies=162,complete_files=1046,complete_bytes=249582537,
   original_model_inputs=300,original_model_input_bytes=97308752,directory_count=len(directories),closed_scope_count=10,
   all_inputs_unchanged=True,all_actual_entities_stable=True,old857_files_and_aliases_unmodified=True,
   original_same_source_entity_gate_executed_on_AI=False,explicit_cross_host_entity_relation_ready=True)
 except BaseException as error:
  R.update(status="FAIL_ORIGINAL300_INPUT_CLOSURE",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()),
   scp=copies,created_input_files=created,original857_not_modified=True)
 finally:
  R.update(resource=q["resource"],elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,
   maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,controller=q["controller"])
  rr,_=put_entity(out/"REPORT.json",R);put(out/"REQUEST.json",qraw);put(out/"CONTROLLER.py",controller)
  print(json.dumps(dict(status=R["status"],report=rr),sort_keys=True),flush=True)
 return 0 if R["status"]=="PASS_ALL1046_COMPLETE_INPUTS_AND_ORIGINAL300_REAL_ENTITY_RELATIONS_ONLY"else 1
if __name__=="__main__":raise SystemExit(main())
