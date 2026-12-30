"""Bind actual installation and stage two exact transport controls; do not run SSH or create reference-input."""
import hashlib,json,os,resource,signal,stat,sys,time,traceback,zlib
from pathlib import Path
import ast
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


import hashlib,json,stat
RF_FIXED=json.loads('{"expectations":{"bytes":151465,"sha256":"fbb17e3e6cff26eb9430a2ea9b89a9f20984ae33a1665bfd3403311c5fb54389"},"original_launch":{"bytes":2566,"sha256":"f3948900d52efb6a9e8bd641374f269a95e64c9a45f149e9c32e3cbe2105d6af"},"original_request":{"bytes":1898,"sha256":"c43704e6b7fd91864b2d0e29b9a707d2cbabebb06fb729cd67bd906d02443b7c"},"receiver_path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-reference-transport-controls-v1/TRANSFER_ORIGINAL_REFERENCE.py","report_path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/MATERIALIZATION_REPORT.json","root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1"}')
def rf_need(value,message):
 if not value:raise ValueError(message)
def rf_pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def rf_enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
def rf_parse(raw):
 def pairs(rows):
  value={}
  for key,item in rows:rf_need(key not in value,"unique complete JSON keys");value[key]=item
  return value
 def bad(value):raise ValueError("finite JSON values only")
 value=json.loads(raw.decode("utf-8","strict"),object_pairs_hook=pairs,parse_constant=bad)
 rf_need(rf_enc(value)==raw,"whole canonical JSON bytes");return value
def rf_row(row,path=None):
 rf_need(type(row)is dict and set(row)=={"path","bytes","sha256"},"exact complete artifact row")
 rf_need(type(row["bytes"])is int and 0<=row["bytes"]<=1048576 and type(row["sha256"])is str and len(row["sha256"])==64 and all(x in"0123456789abcdef"for x in row["sha256"]),"bounded complete artifact identity")
 if path is not None:rf_need(row["path"]==path,"fixed complete artifact path")
 return row
def rf_fields_inverse(before,after,fields):
 a,b=rf_parse(before),rf_parse(after);rf_need(set(a)==set(b),"same metadata field population")
 rf_need(sorted(k for k in a if a[k]!=b[k])==sorted(fields),"only declared ready metadata changes")
 restored=dict(b)
 for field in fields:restored[field]=a[field]
 rf_need(rf_enc(restored)==before,"whole metadata reverse restores exact original")
 forward=dict(a)
 for field in fields:forward[field]=b[field]
 rf_need(rf_enc(forward)==after,"whole metadata forward restores exact ready")
 return dict(schema="r54.c8fd.puretype-reference-ready-metadata-whole-inverse.v1",before=dict(**rf_pin(before),whole_utf8=before.decode()),after=dict(**rf_pin(after),whole_utf8=after.decode()),fields=fields,whole_forward_equal=True,whole_reverse_equal=True)
def derive(installation_raw,installation_row,expectations_raw,request_raw,launch_raw):
 rf_row(installation_row,RF_FIXED["report_path"])
 rf_need(rf_pin(installation_raw)=={k:installation_row[k]for k in("bytes","sha256")},"whole actual installation report")
 for raw,key in[(expectations_raw,"expectations"),(request_raw,"original_request"),(launch_raw,"original_launch")]:rf_need(rf_pin(raw)==RF_FIXED[key],"fixed whole input "+key)
 expected=rf_parse(expectations_raw);r=rf_parse(installation_raw);request=rf_parse(request_raw);launch=rf_parse(launch_raw)
 rf_need(set(r)==set(expected["report_fields"]),"complete original installation result fields")
 rf_need(r["schema"]=="r54.c8fd.puretype.complete-control-materialization.v1"and r["status"]=="PASS_EXACT_CURRENT_CONTROL_MATERIALIZATION_ONLY"and r["root"]==RF_FIXED["root"],"actual successful exact installation")
 for key in("all_original75_sources_retained","all_launches_unbound","every_input_reread"):rf_need(r[key]is True,"complete installation predicate "+key)
 for key in("native_executed","full_contract_qualified","registry_changed"):rf_need(r[key]is False,"installation-only boundary "+key)
 rf_need(type(r["installed_fixed_files"])is int and r["installed_fixed_files"]==128 and type(r["paired_copies"])is int and r["paired_copies"]==2,"complete 128 original files and two paired copies")
 rf_need(r["materialization_resource"]==expected["materialization_resource"],"original installation resource declaration")
 rf_need(r["files"]==expected["files"]and len(r["files"])==133,"all 133 complete actual installed rows")
 rf_need(r["request"]==expected["request"],"exact installed original request")
 rf_need(r["python_AST_and_compile"]==expected["python_AST_and_compile"]and len(r["python_AST_and_compile"])==63,"all 63 original syntax entries and order")
 rf_need(r["whole_inverse_results"]==expected["whole_inverse_results"]and len(r["whole_inverse_results"])==11,"all eleven original whole inverse outcomes")
 rf_need(type(r["complete_inputs"])is list and len(r["complete_inputs"])==len(expected["complete_input_rows"])==153,"all 153 original complete input records")
 seen={}
 for record in r["complete_inputs"]:
  rf_need(type(record)is dict and set(record)=={"row","identity"},"complete original input record")
  row=record["row"];identity=record["identity"]
  rf_need(type(row)is dict and set(row)=={"path","bytes","sha256"}and row["path"]in expected["complete_input_rows"]and row["path"]not in seen,"unique fixed original input path")
  rf_need(row==expected["complete_input_rows"][row["path"]],"whole original input pin")
  rf_need(type(identity)is list and len(identity)==7 and all(type(x)is int and x>=0 for x in identity),"all lossless seven-field original input identities")
  rf_need(stat.S_ISREG(identity[2])and identity[3]==1 and identity[4]==row["bytes"],"ordinary single-link whole original input")
  seen[row["path"]]=record
 rf_need(set(seen)==set(expected["complete_input_rows"]),"complete original input population")
 rf_need(request["ready"]is False and request["installation_report"]is None,"original unbound request")
 rf_need(launch["stdin"].encode()==request_raw and launch["args"]==["-I","-S","-B",RF_FIXED["receiver_path"]],"original launch whole stdin and receiver")
 rf_need(launch["memory_max_bytes"]==268435456 and launch["timeout_seconds"]==35 and launch["nice"]==19 and not any("quota"in k.lower()for k in launch),"unchanged reference transport outer budget")
 bound=dict(request,ready=True,installation_report=dict(installation_row));ready_request=rf_enc(bound)
 ready_launch=rf_enc(dict(launch,stdin=ready_request.decode()))
 request_inverse=rf_fields_inverse(request_raw,ready_request,["ready","installation_report"])
 launch_inverse=rf_fields_inverse(launch_raw,ready_launch,["stdin"])
 proof=dict(schema="r54.c8fd.puretype-reference-ready-binding.v1",status="PASS_ACTUAL_INSTALLATION_METADATA_BOUND_FOR_RAW_COPY_ONLY",actual_installation_report=installation_row,original_request=rf_pin(request_raw),original_launch=rf_pin(launch_raw),ready_request=rf_pin(ready_request),ready_launch=rf_pin(ready_launch),expectations=rf_pin(expectations_raw),installed_rows=133,original_fixed_files=128,paired_copies=2,python_syntax=63,whole_inverse_records=11,complete_input_records=153,full_report_read=True,complete_actual_installed_rows_equal=True,all_raw_integer_text_preserved=True,original_transport_functions_changed=False,reference_directory_precreated=False,SSH_executed=False,oracle_executed=False,native_executed=False,full_contract_qualification=None)
 return {"REQUEST.ready.json":ready_request,"LAUNCH.ready.json":ready_launch,"REQUEST_WHOLE_INVERSE.json":rf_enc(request_inverse),"LAUNCH_WHOLE_INVERSE.json":rf_enc(launch_inverse),"BINDING_PROOF.json":rf_enc(proof)}

STAGE_FIXED=json.loads('{"contract_root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1","files":{"SEND_ORIGINAL_REFERENCE.py":{"bytes":5364,"sha256":"dbd5731cd37f770975552d0c8a336b5dc085a02b572e98ae5eb359b307883393"},"TRANSFER_ORIGINAL_REFERENCE.py":{"bytes":17876,"sha256":"f272aeb36b0fd4bab940d019ed812144e62bcfe28ffcf9437b9830b90528a5f6"}},"output":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-reference-bind-actual-v1","parent":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1","resource":{"alarm_seconds":30,"cpu_seconds":15,"memory_bytes":268435456,"nice":19,"outer_timeout_seconds":35},"root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-reference-transport-controls-v1"}')

def stage(qraw,code):
 started=time.monotonic();q=rf_parse(qraw)
 need(type(q)is dict and set(q)=={"schema","ready","controller","root","output","installation_report","expectations_utf8","templates","files","resource"},"exact reference staging request")
 need(q["schema"]=="r54.c8fd.puretype-reference-binding-stage-request.v1"and q["ready"]is True,"actual INSTALL required before control staging")
 need(q["controller"]==pin(code)and q["root"]==STAGE_FIXED["root"]and q["output"]==STAGE_FIXED["output"]and q["resource"]==STAGE_FIXED["resource"],"fixed whole staging controller paths and resources")
 need(type(q["templates"])is dict and set(q["templates"])=={"request","launch"}and all(type(x)is str for x in q["templates"].values())and type(q["expectations_utf8"])is str,"complete original textual inputs")
 rf_row(q["installation_report"],RF_FIXED["report_path"])
 installation_raw=read(q["installation_report"])
 bound=derive(installation_raw,q["installation_report"],q["expectations_utf8"].encode(),q["templates"]["request"].encode(),q["templates"]["launch"].encode())
 expected=rf_parse(q["expectations_utf8"].encode());installed_request=read(expected["request"])
 need(type(q["files"])is list and len(q["files"])==2,"two complete original transport controls")
 originals={};syntax=[]
 for row in q["files"]:
  need(type(row)is dict and set(row)=={"path","bytes","sha256","whole_utf8"}and type(row["whole_utf8"])is str,"whole fixed control row")
  name=Path(row["path"]).name;need(name in STAGE_FIXED["files"]and name not in originals and row["path"]==STAGE_FIXED["root"]+"/"+name,"exact two control names and paths")
  raw=row["whole_utf8"].encode();need(pin(raw)==ident(row)==STAGE_FIXED["files"][name],"whole original transport control bytes")
  ast.parse(raw,filename=name);compile(raw,name,"exec",dont_inherit=True);originals[name]=raw;syntax.append(dict(name=name,**pin(raw)))
 need(set(originals)==set(STAGE_FIXED["files"]),"both complete unchanged controls")
 parent=ordinary(STAGE_FIXED["parent"]);root=ordinary(q["root"]);out=ordinary(q["output"]);installed=ordinary(STAGE_FIXED["contract_root"])
 need(parent.is_dir()and installed.is_dir()and root.parent==out.parent==parent,"existing installed root and exact sibling output parents")
 need(not os.path.lexists(installed/"reference-input"),"reference-input must still be absent")
 need(not os.path.lexists(root)and not os.path.lexists(out),"both new staging roots absent")
 installed_identity=(installed.stat().st_dev,installed.stat().st_ino)
 root.mkdir(mode=0o700);out.mkdir(mode=0o700)
 rows={name:put(root/name,raw)for name,raw in originals.items()}
 evidence={name:put(out/name,raw)for name,raw in bound.items()}
 for name,raw in[("STAGE_CONTROLLER.py",code),("STAGE_REQUEST.ready.json",qraw),("INSTALLATION_REPORT.raw.json",installation_raw)]:evidence[name]=put(out/name,raw)
 for name,raw in originals.items():need(read(rows[name])==raw,"complete original control final reread")
 need(read(q["installation_report"])==installation_raw and read(expected["request"])==installed_request,"complete actual installation inputs final reread")
 need((installed.stat().st_dev,installed.stat().st_ino)==installed_identity and not os.path.lexists(installed/"reference-input"),"same installed root and no reference directory created")
 need(sorted(p.name for p in root.iterdir())==sorted(originals)and sorted(p.name for p in out.iterdir())==sorted(evidence),"exact complete two-control and evidence directories")
 for directory in(root,out):
  for path in directory.iterdir():need(not path.is_symlink()and path.is_file()and path.stat().st_nlink==1,"all staged members are unique regular files")
 report=dict(schema="r54.c8fd.puretype-reference-control-staging-result.v1",status="PASS_TWO_ORIGINAL_CONTROLS_AND_ACTUAL_INSTALL_BINDING_ONLY",controls=rows,syntax=syntax,evidence=evidence,actual_installation_report=q["installation_report"],resource=STAGE_FIXED["resource"],elapsed_seconds=time.monotonic()-started,only_original_transport_controls_staged=True,original_sender_and_receiver_unchanged=True,reference_input_created=False,INSTALL_executed=False,SSH_executed=False,HIA_executed=False,native_executed=False,oracle_executed=False,full_contract_qualification=None)
 report_row=put(out/"REPORT.json",report)
 need(sorted(p.name for p in out.iterdir())==sorted(set(evidence)|{"REPORT.json"}),"final exact evidence membership")
 print(json.dumps(dict(status=report["status"],report=report_row,transport_launch=evidence["LAUNCH.ready.json"],transport_request=evidence["REQUEST.ready.json"],controls=2,reference_input_created=False),sort_keys=True),flush=True)
 return report
def stage_main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 raw=sys.stdin.buffer.read(1048577);need(len(raw)<=1048576,"bounded whole staging request")
 stage(raw,sys.orig_argv[-1].encode("utf-8","strict"));signal.alarm(0)
if __name__=="__main__":stage_main()
