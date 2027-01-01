#!/usr/bin/env python3
"""Whole fixed readback artifact, original aggregate resources and full proof audit."""
import argparse,ast,binascii,hashlib,json,os,re,resource,signal,stat,sys,time,traceback,types,zipfile,zlib
from pathlib import Path,PurePosixPath
MEMORY=4294967296;INNER=1500;OUTER=1800
RUN=53015340656;JOB=164155012069;HEAD="84080c3b85bf70be2fa73ae957f016853b077487"
ARCHIVE={"bytes":144870543,"sha256":"709c14c89e815b6cb21dae89c9f93251d318bbffe66c93e3012b4bc3d3aa32eb"}
ROOT_PREFIX="/home/runner/work/_temp/heptatorch-scalar-runtime-readback-53015340656-1/"
OLD_PACKAGE="tools/current_runtime/scalar_result_contract_v1/runtime-readback-ci-v1/"
OLD_READER="tools/current_runtime/scalar_result_contract_v1/live-family-reader-v1/"
PIPELINE={"bytes":20399,"sha256":"8d32ff7121d6a5a71b2c558604d1f72cc1399f94a5f3f6038909b8f322fac646"}
MANIFEST={"bytes":3297,"sha256":"2bc02201f4a703b7fa74d3db30689c9951d9e18914a12570463b8d4e4f3f7bf2"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def parse(b):
 def pairs(items):
  d={}
  for k,v in items:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 def bad(x):raise ValueError("nonfinite JSON value")
 return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def raw(p,want=None):
 a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary single-link complete input")
 b=p.read_bytes();z=p.lstat();fields=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
 need(len(b)==a.st_size and tuple(getattr(a,k)for k in fields)==tuple(getattr(z,k)for k in fields),"stable full input EOF")
 if want is not None:need(pin(b)==want,"fixed whole content "+str(p))
 return b
def save(p,v):
 b=(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode();p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(raw(p)==b,"whole saved report inverse");return pin(b)
def module(p,name,want=None):
 b=raw(p,want);m=types.ModuleType(name);m.__file__=str(p);exec(compile(b,str(p),"exec"),m.__dict__);return m
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),"ordinary stable full archive input");return [getattr(s,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")]
def complete_zip(path,expected,census,copy_root=None,max_archive=2147483648,max_decoded=2147483648):
 before=physical(path)
 need(expected["bytes"]<=max_archive,"unchanged archive byte ceiling")
 digest=hashlib.sha256();count=0
 with path.open("rb")as f:
  while True:
   b=f.read(1048576)
   if not b:break
   digest.update(b);count+=len(b)
 need({"bytes":count,"sha256":digest.hexdigest()}==expected,"whole fixed archive identity")
 rows=census["members"];need(isinstance(rows,list),"complete original member census");seen=set();actual=[];total=0
 with zipfile.ZipFile(path)as z:
  infos=z.infolist();need(len(infos)==len(rows),"complete identical ZIP member population")
  for info,want in zip(infos,rows):
   name=info.filename;p=PurePosixPath(name)
   need(name==str(p)and not p.is_absolute()and".."not in p.parts and"\\"not in name and not info.is_dir()and not stat.S_ISLNK(info.external_attr>>16)and not(info.flag_bits&1)and name not in seen,"every canonical unique ordinary ZIP member");seen.add(name)
   total+=info.file_size;need(total<=max_decoded,"unchanged complete decoded ceiling")
   h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(info.file_size).encode()+b"\0");crc=0;n=0
   with z.open(info)as f:
    while True:
     b=f.read(1048576)
     if not b:break
     h.update(b);g.update(b);crc=binascii.crc32(b,crc);n+=len(b)
   need(n==info.file_size and crc&0xffffffff==info.CRC,"complete ZIP CRC and EOF")
   row={"path":name,"bytes":n,"sha256":h.hexdigest(),"git_blob_sha":g.hexdigest(),"CRC32":info.CRC,"compressed_bytes":info.compress_size}
   need(row==want,"every full original member census row")
   if copy_root is not None:
    counterpart=copy_root/p;version=physical(counterpart);h2=hashlib.sha256();n2=0
    with counterpart.open("rb")as f:
     while True:
      b=f.read(1048576)
      if not b:break
      h2.update(b);n2+=len(b)
    need(n2==n and h2.hexdigest()==row["sha256"]and physical(counterpart)==version,"complete stable extracted counterpart")
   actual.append(row)
 need(total==census["decoded_bytes"]and physical(path)==before,"entire decoded population and stable complete archive")
 return {"archive":expected,"members":len(actual),"decoded_bytes":total,"all_CRC_SHA_GitSHA_EOF":True}

def complete_proof(path,want):
 before=physical(path);need(type(want["decoded_bytes"])is int and want["decoded_bytes"]>=0,"exact original proof decoded length field")
 decoder=zlib.decompressobj(31);encoded=hashlib.sha256();decoded=hashlib.sha256();compressed=total=rows=0;pending=b"";kinds={}
 def accept(data):
  nonlocal total,rows,pending
  total+=len(data);need(total<=want["decoded_bytes"],"exact original reported proof output length");decoded.update(data);pending+=data
  while b"\n"in pending:
   line,pending=pending.split(b"\n",1);need(line,"nonempty whole proof row");item=parse(line)
   need(isinstance(item,dict)and set(item)=={"kind","value"}and isinstance(item["kind"],str),"whole source-defined proof row")
   rows+=1;kinds[item["kind"]]=kinds.get(item["kind"],0)+1
  need(len(pending)<=want["decoded_bytes"],"whole proof row within exact original reported output")
 with path.open("rb")as f:
  while True:
   block=f.read(65536)
   if not block:break
   compressed+=len(block);encoded.update(block);remain=block
   while remain:
    data=decoder.decompress(remain,1048576);accept(data)
    need(not decoder.unused_data,"one gzip member without appended bytes")
    tail=decoder.unconsumed_tail;need(tail!=remain or data,"bounded gzip progress");remain=tail
  accept(decoder.flush())
 need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and not pending,"entire gzip CRC EOF and final complete JSON line")
 actual={"gzip":{"bytes":compressed,"sha256":encoded.hexdigest()},"rows":rows,"decoded_bytes":total,"decoded_sha256":decoded.hexdigest(),"all_rows_full_readback":True}
 need(actual==want and physical(path)==before,"all full proof lines and stable original exact identity")
 return {**actual,"complete_kind_population":kinds}
def own_namespace(root,name):
 p=PurePosixPath(name);need(name==str(p)and not p.is_absolute()and".."not in p.parts and"\\"not in name,"canonical source role");return root/p
def archived(root,name):
 need(isinstance(name,str),"original complete absolute path")
 checkout="/home/runner/work/HeptaTorch/HeptaTorch/"
 for prefix,relative in((ROOT_PREFIX,""),(checkout+OLD_PACKAGE,"formal-readback/source/"),(checkout+OLD_READER,"formal-readback/fixed-live-reader/")):
  if name.startswith(prefix):return own_namespace(root,relative+name[len(prefix):])
 raise ValueError("unrecognized original physical path "+name)
def bound(root,row):
 need(isinstance(row,dict)and isinstance(row.get("path"),str),"complete original path-and-content binding")
 return raw(archived(root,row["path"]),{k:row[k]for k in("bytes","sha256")})
def events(text):
 result={}
 for line in text.splitlines():
  key,value=line.split();need(key not in result and value.isdecimal(),"unique complete actual memory event");result[key]=int(value)
 return result
def group(name):
 p=PurePosixPath(name);need(p.is_absolute()and".."not in p.parts and str(p)==name,"canonical actual unified cgroup");return Path("/sys/fs/cgroup").joinpath(*p.parts[1:])
def resource_facts(limits,after,R,expected_service):
 need(limits["aggregate_memory_max_bytes"]==MEMORY and limits["runtime_max_seconds"]==OUTER and limits["nice"]==19 and limits["service_CPU_quota"]is None,"exact actual4GiB/1800/nice19/noquota")
 need(limits["service"]==expected_service,"exact original single readback service")
 names=("MemoryMax","RuntimeMaxUSec","Nice","KillMode","User","ControlGroup","ExecMainPID","CPUQuotaPerSecUSec")
 prop=limits["properties"];need(set(prop)==set(names),"all original eight actual systemd properties")
 cg=limits["cgroup"];need(prop["MemoryMax"]==str(MEMORY)and R.duration_seconds(prop["RuntimeMaxUSec"])==OUTER and prop["Nice"]=="19"and prop["KillMode"]=="control-group"and prop["ControlGroup"]==cg and prop["CPUQuotaPerSecUSec"]=="infinity","all exact original aggregate properties")
 need(prop["User"]in("runner","1001")and prop["ExecMainPID"].isdecimal()and int(prop["ExecMainPID"])>0,"actual original runner and positive parent identity")
 observed={}
 for line in limits["systemctl_stdout"].splitlines():
  key,value=line.split("=",1);need(key not in observed,"unique actual systemctl output");observed[key]=value
 need(observed==prop and limits["systemctl_stderr"]==""and limits["systemctl_argv"]==["/usr/bin/systemctl","show",expected_service]+["--property="+name for name in names],"entire original systemctl request and both streams")
 need(limits["cgroup_membership"]=="0::"+cg+"\n","whole original self unified membership")
 ancestors=limits["ancestor_CPU_limits"];base=group(cg);paths=[str(base),*[str(p)for p in base.parents if p==Path("/sys/fs/cgroup")or Path("/sys/fs/cgroup")in p.parents]]
 need(ancestors and ancestors[0]["cgroup"]==str(base)and len({r["cgroup"]for r in ancestors})==len(ancestors),"complete unique actual CPU ancestry")
 indexes=[]
 for row in ancestors:
  need(row["cgroup"]in paths and row["quota"]=="max"and isinstance(row["period"],int)and row["period"]>0 and row["cpu_max"]=="max "+str(row["period"]),"every observed actual CPU ancestor without quota");indexes.append(paths.index(row["cgroup"]))
 need(indexes==sorted(indexes),"actual ordered controller ancestry")
 before_events=events(limits["memory_events_before"]);after_events=events(after)
 need(set(before_events)==set(after_events)and all(after_events[k]>=before_events[k]for k in before_events),"entire monotone actual memory events")
 need(all(before_events[k]==after_events[k]for k in("oom","oom_kill","oom_group_kill")),"no actual aggregate OOM or descendant kill")
 return {"actual_service":expected_service,"stage_pid":int(prop["ExecMainPID"]),"cgroup":cg,"exact_original_limits":True,"ancestor_CPU_limits":ancestors,"memory_events_before":before_events,"memory_events_after":after_events}
def no_qualification(value,keys=("native_executed","Torch_executed","runtime_qualified","whole_frontend_qualified","production_registry_changed")):
 for key in keys:need(value[key]is False,"preserved explicit false "+key)
def input_closure(root,stage,basis,reader_basis,out):
 manifest_raw=raw(stage/"source/FIXED_READBACK_INPUTS.json",MANIFEST);need(raw(basis/"FIXED_READBACK_INPUTS.json",MANIFEST)==manifest_raw,"same fixed complete source20 manifest")
 manifest=parse(manifest_raw);need(manifest["complete_files"]==len(manifest["files"])==20,"entire original20 source closure")
 for name,want in manifest["files"].items():need(raw(own_namespace(stage/"source",name),want)==raw(own_namespace(basis,name),want),"whole original and independently fixed source "+name)
 pins=parse(raw(stage/"source/LIVE_READER_PINS.json"));need(pins["complete_files"]==len(pins["files"])==21,"entire original21 live source closure")
 for name,want in pins["files"].items():need(raw(own_namespace(stage/"fixed-live-reader",name),want)==raw(own_namespace(reader_basis,name),want),"whole exact live reader source "+name)
 pipeline=module(basis/"READBACK_PIPELINE.py","_fixed_original_readback_pipeline",PIPELINE);inverse=parse(raw(stage/"WHOLE_RESOURCE_INVERSE.json"));before=raw(basis/"basis/ORIGINAL_CI_CONTROLLER.py",pipeline.ORIGINAL_RESOURCE)
 text=before.decode();need(text.count(pipeline.OLD)==1,"unique complete original service selector");after=text.replace(pipeline.OLD,pipeline.NEW)
 need(inverse["before"]=={"pin":pin(before),"whole_utf8":text}and inverse["after"]=={"pin":pin(after.encode()),"whole_utf8":after}and inverse["edits"]==[{"before":pipeline.OLD,"after":pipeline.NEW}],"complete resource-controller source and exact one-edit relation")
 need(after.replace(pipeline.NEW,pipeline.OLD)==text and raw(stage/"resource.py")==after.encode(),"full resource-controller inverse and actual executed source")
 need(inverse["whole_inverse_equal"]is True and inverse["all_resource_constants_algorithms_and_child_EOF_checks_unchanged"]is True,"original declared whole resource boundary")
 R=module(stage/"resource.py","_actual_original_readback_resource",pin(after.encode()))
 need(R.MEMORY_MAX==MEMORY and R.WALL_SECONDS==600 and R.duration_seconds("25min")==INNER and R.duration_seconds("30min")==OUTER,"complete unchanged original resource algorithms and duration parser")
 old=ast.parse(before).body;new=ast.parse(after).body
 need(len(old)==len(new)and[getattr(a,"name",None)for a,b in zip(old,new)if ast.dump(a,include_attributes=False)!=ast.dump(b,include_attributes=False)]==["observe_limits"],"all original resource/EOF algorithms with one selector change")
 save(out/"COMPLETE_SOURCE_RELATIONS.json",{"original20":manifest,"live21":pins,"resource_before":pin(before),"resource_after":pin(after.encode()),"whole_resource_inverse":True,"only_changed_AST":"observe_limits","no_original_limits_or_algorithms_changed":True})
 return pipeline,R,manifest,pins

def original_runtime_stdout(root,stage,body,out,value):
 # P.prepare() emits one materialization status before the complete report.
 lines=out.splitlines(keepends=True)
 need(len(lines)==2 and all(line.endswith(b"\n")and b"\r"not in line for line in lines),"exact original runtime materialization then final-report stdout records")
 first,last=[parse(line)for line in lines]
 need(last==value,"complete original runtime final stdout equals saved report")
 need(isinstance(first,dict)and set(first)=={"status","files","manifest"}and first["status"]=="PASS_COMPLETE_RUNTIME_INPUT_MATERIALIZATION_ONLY"and type(first["files"])is int and first["files"]==53,"complete first original runtime materialization stdout")
 source=raw(stage/"source/AUDIT_ORIGINAL_RUNTIME.py",{"bytes":16876,"sha256":"c6735a1a51ed56bd25e00dbbb9c1a9b6c59c3353805536c449e0ae7bfd67d26c"})
 need(body==source,"same complete original runtime stdout producer")
 P=module(stage/"source/basis/ORIGINAL_RUNTIME_PIPELINE.py","_fixed_original_runtime_materialization_protocol",{"bytes":31135,"sha256":"98b9269ce54f854512232117942dca7419cc7ff36c098a4088e07786e18d8dd3"})
 need(P.INNER==INNER and P.OUTER==OUTER and P.MEMORY==MEMORY and P.SPACE_BEFORE==16777216,"unchanged original preparation limits")
 prefix=ROOT_PREFIX+"formal-readback/worker/original-runtime-audit/independent-fixed-input-reconstruction/"
 old_prefix="/home/runner/work/_temp/heptatorch-scalar-result-52999943024-1/runtime-inputs/"
 def historical_row(row,expected_prefix):
  need(isinstance(row,dict)and set(row)=={"path","bytes","sha256","version"}and type(row["path"])is str and row["path"].startswith(expected_prefix),"complete original materialized path identity")
  relative=row["path"][len(expected_prefix):];p=PurePosixPath(relative)
  need(relative==str(p)and not p.is_absolute()and p.parts and".."not in p.parts and"\\"not in relative,"contained complete materialized role")
  need(type(row["bytes"])is int and row["bytes"]>=0 and type(row["sha256"])is str and re.fullmatch("[0-9a-f]{64}",row["sha256"]),"whole materialized content identity")
  v=row["version"];need(type(v)is list and len(v)==7 and all(type(x)is int and x>=0 for x in v)and stat.S_ISREG(v[2])and v[3]==1 and v[4]==row["bytes"],"complete historical single-link physical tuple remains distinct from current readback")
  return relative
 first_row=first["manifest"];need(historical_row(first_row,prefix)=="MATERIALIZATION_REPORT.json","source-owned exact original materialization report path")
 materialized_raw=bound(root,first_row);materialized=parse(materialized_raw)
 original_raw=raw(root/"custody/artifact/runtime-inputs/MATERIALIZATION_REPORT.json");original=parse(original_raw)
 expected_keys={"schema","status","files","complete_original75_assets","original_source_counts","original_reference","source_owned_native","source_owned_core","resource_policy","qualification","native_executed","reference_executed"}
 need(set(materialized)==set(original)==expected_keys,"whole original materialization report field set")
 need(materialized["schema"]=="heptatorch.scalar-result.formal-runtime-inputs.v1"and materialized["status"]==first["status"]and materialized["original_source_counts"]=={"observer":14,"Owner":25},"complete original materialization source profile")
 need(materialized["original_reference"]==P.REFERENCE and materialized["source_owned_native"]==P.NATIVE and materialized["source_owned_core"]==P.SOURCE,"all exact original materialization role pins")
 need(materialized["resource_policy"]=={"child_seconds":INNER,"outer_seconds":OUTER,"aggregate_memory_max_bytes":MEMORY,"nice":19,"CPU_quota":None,"RLIMIT_AS_substitution":False,"persistent_min_free_bytes":P.SPACE_BEFORE},"entire unchanged original preparation resource policy")
 for key in("qualification","native_executed","reference_executed"):need(materialized[key]is False,"unchanged materialization scope "+key)
 need({k:v for k,v in materialized.items()if k!="files"}=={k:v for k,v in original.items()if k!="files"},"every original materialization metadata value retained")
 need(isinstance(materialized["files"],list)and isinstance(original["files"],list)and len(materialized["files"])==len(original["files"])==53,"all53 original and independent materialized files")
 assets=materialized["complete_original75_assets"];need(type(assets)is list and len(assets)==75 and len({r["path"]for r in assets})==75,"all75 distinct original asset identities retained")
 new_files={};old_files={}
 for row in materialized["files"]:
  name=historical_row(row,prefix);need(name not in new_files,"one complete independent materialized role");new_files[name]=row
 for row in original["files"]:
  name=historical_row(row,old_prefix);need(name not in old_files,"one complete original materialized role");old_files[name]=row
 need(set(new_files)==set(old_files),"all53 original materialization roles without missing or extra roles")
 base=archived(root,prefix+"MATERIALIZATION_REPORT.json").parent;old_base=root/"custody/artifact/runtime-inputs"
 for name,row in new_files.items():
  need(bound(root,row)==raw(own_namespace(old_base,name),{k:old_files[name][k]for k in("bytes","sha256")}),"every complete independent materialized byte equals original role "+name)
 need({p.relative_to(base).as_posix()for p in base.rglob("*")if p.is_file()}==set(new_files)|{"MATERIALIZATION_REPORT.json"}and{p.relative_to(old_base).as_posix()for p in old_base.rglob("*")if p.is_file()}==set(old_files)|{"MATERIALIZATION_REPORT.json"},"both whole materialized directories contain exactly53 files and the report")
 need(value["result"]["complete_actual_prepared_files"]==53 and value["result"]["all_original_inputs_logically_equal"]is True and value["result"]["historical_physical_versions_not_reassigned"]is True,"final source-owned runtime report binds full materialization")
 return last

def runtime_stdout_controls(root,stage,out):
 body=raw(stage/"source/AUDIT_ORIGINAL_RUNTIME.py")
 stream=raw(stage/"worker/original-runtime-audit-process/stdout.bin")
 value=parse(raw(stage/"worker/original-runtime-audit/REPORT.json"))
 need(original_runtime_stdout(root,stage,body,stream,value)==value,"actual complete original two-record positive control")
 lines=stream.splitlines(keepends=True);first=parse(lines[0]);last=parse(lines[1])
 prefix=ROOT_PREFIX+"formal-readback/worker/original-runtime-audit/independent-fixed-input-reconstruction/"
 old_prefix="/home/runner/work/_temp/heptatorch-scalar-result-52999943024-1/runtime-inputs/"
 prepared=archived(root,prefix+"MATERIALIZATION_REPORT.json").parent
 material=parse(raw(prepared/"MATERIALIZATION_REPORT.json"))
 old_base=root/"custody/artifact/runtime-inputs";old_material=parse(raw(old_base/"MATERIALIZATION_REPORT.json"))
 fixture=out/"stdout-protocol-fixture";need(not fixture.exists(),"fresh exact full stdout protocol fixture");fixture.mkdir()
 originals=[stage/"source/AUDIT_ORIGINAL_RUNTIME.py",stage/"source/basis/ORIGINAL_RUNTIME_PIPELINE.py",prepared/"MATERIALIZATION_REPORT.json",old_base/"MATERIALIZATION_REPORT.json"]
 originals+=[archived(root,row["path"])for row in material["files"]]
 originals+=[own_namespace(old_base,row["path"][len(old_prefix):])for row in old_material["files"]]
 need(len(originals)==len(set(originals))==110,"all110 complete source and both materialization fixture inputs")
 copied=[]
 for source in originals:
  relative=source.relative_to(root);target=fixture/relative;target.parent.mkdir(parents=True,exist_ok=True);b=raw(source)
  with target.open("xb")as f:need(f.write(b)==len(b),"whole create-only fixture copy");f.flush();os.fsync(f.fileno())
  need(raw(target)==b,"entire real fixture copy equals original evidence");copied.append({"path":relative.as_posix(),**pin(b)})
 fixture_stage=fixture/stage.relative_to(root)
 need(original_runtime_stdout(fixture,fixture_stage,body,stream,value)==value,"entire110-file fixture positive with unchanged historical tuples")
 records=[]
 def line(v):return(json.dumps(v,sort_keys=True,allow_nan=False)+"\n").encode()
 def cloned(v):return parse(json.dumps(v,allow_nan=False))
 def attempt(name,b,expected,changes=(),supplied_body=None):
  touched=[];failure=None;exception_type=None;trace=None
  try:
   for relative,after in changes:
    path=own_namespace(fixture,relative);before=raw(path)if path.exists()else None
    need(before is None or before!=after,"actual changed fixture bytes")
    touched.append({"path":relative,"before":None if before is None else{"pin":pin(before),"hex":before.hex()},"after":None if after is None else{"pin":pin(after),"hex":after.hex()}})
    if after is None:path.unlink()
    else:
     path.parent.mkdir(parents=True,exist_ok=True)
     with path.open("wb"if before is not None else"xb")as f:need(f.write(after)==len(after),"whole actual mutation write");f.flush();os.fsync(f.fileno())
     need(raw(path)==after,"whole actual mutated fixture readback")
   try:original_runtime_stdout(fixture,fixture_stage,body if supplied_body is None else supplied_body,b,value)
   except (ValueError,FileNotFoundError,KeyError)as error:failure=str(error);exception_type=type(error).__name__;trace=traceback.format_exc()
   need(failure is not None and expected in failure,"actual same-entry intended stdout refusal "+name)
  finally:
   for row in reversed(touched):
    path=own_namespace(fixture,row["path"]);before=row["before"]
    if before is None:
     if path.exists():path.unlink()
    else:
     b0=bytes.fromhex(before["hex"])
     with path.open("wb"if path.exists()else"xb")as f:need(f.write(b0)==len(b0),"whole fixture restoration");f.flush();os.fsync(f.fileno())
     need(raw(path)==b0,"complete byte-identical restored fixture")
  need(original_runtime_stdout(fixture,fixture_stage,body,stream,value)==value,"original full positive remains valid after isolated refusal")
  records.append({"name":name,"actual_same_complete_helper_invoked":True,"stdout":{"pin":pin(b),"hex":b.hex()},"supplied_producer_body":None if supplied_body is None else{"pin":pin(supplied_body),"hex":supplied_body.hex()},"complete_file_changes":touched,"expected_error_contains":expected,"actual_error":failure,"actual_error_type":exception_type,"complete_traceback":trace,"original110_file_fixture_restored":True,"native_executed":False})
 cardinality="exact original runtime materialization then final-report stdout records"
 attempt("missing-materialization",lines[1],cardinality)
 attempt("missing-final-report",lines[0],cardinality)
 attempt("swapped-records",lines[1]+lines[0],"complete original runtime final stdout equals saved report")
 attempt("extra-leading-record",b"{}\n"+stream,cardinality)
 attempt("extra-trailing-record",stream+b"{}\n",cardinality)
 attempt("blank-record",lines[0]+b"\n"+lines[1],cardinality)
 attempt("unterminated-final-record",stream[:-1],cardinality)
 attempt("CRLF-record",lines[0][:-1]+b"\r\n"+lines[1],cardinality)
 need(lines[0].count(b'"files": 53')==1,"exact actual duplicate-key negative insertion")
 attempt("duplicate-materialization-key",lines[0].replace(b'"files": 53',b'"files": 53, "files": 53')+lines[1],"duplicate JSON key")
 def first_case(name,change,expected):
  v=cloned(first);change(v);attempt(name,line(v)+lines[1],expected)
 first_case("wrong-first-file-count",lambda v:v.update(files=52),"complete first original runtime materialization stdout")
 first_case("wrong-first-status",lambda v:v.update(status="FAIL"),"complete first original runtime materialization stdout")
 first_case("wrong-first-manifest-path",lambda v:v["manifest"].update(path=prefix+"another.json"),"source-owned exact original materialization report path")
 first_case("wrong-first-manifest-SHA",lambda v:v["manifest"].update(sha256="0"*64),"fixed whole content")
 def wrong_size(v):v["manifest"]["bytes"]+=1;v["manifest"]["version"][4]+=1
 first_case("wrong-first-manifest-length",wrong_size,"fixed whole content")
 first_case("non-single-link-historical-manifest",lambda v:v["manifest"]["version"].__setitem__(3,2),"complete historical single-link physical tuple")
 first_case("wrong-historical-manifest-size",lambda v:v["manifest"]["version"].__setitem__(4,0),"complete historical single-link physical tuple")
 bad_last=cloned(last);bad_last["status"]="FAIL"
 attempt("different-final-report",lines[0]+line(bad_last),"complete original runtime final stdout equals saved report")
 attempt("different-producer-body",stream,"same complete original runtime stdout producer",supplied_body=body+b"\n")
 relative_manifest=(prepared/"MATERIALIZATION_REPORT.json").relative_to(root).as_posix()
 def manifest_case(name,change,expected,extra=()):
  m=cloned(material);change(m);new=(json.dumps(m,indent=2,sort_keys=True,allow_nan=False)+"\n").encode();v=cloned(first);v["manifest"].update(pin(new));v["manifest"]["version"][4]=len(new)
  attempt(name,line(v)+lines[1],expected,[(relative_manifest,new),*extra])
 manifest_case("missing-complete-materialized-role",lambda m:m["files"].pop(),"all53 original and independent materialized files")
 manifest_case("duplicate-complete-materialized-role",lambda m:m["files"].__setitem__(-1,cloned(m["files"][0])),"one complete independent materialized role")
 manifest_case("extra-materialization-field",lambda m:m.update(extra=True),"whole original materialization report field set")
 manifest_case("different-materialized-native",lambda m:m["source_owned_native"].update(sha256="0"*64),"all exact original materialization role pins")
 manifest_case("relaxed-materialization-resource",lambda m:m["resource_policy"].update(child_seconds=1501),"entire unchanged original preparation resource policy")
 manifest_case("false-materialization-qualification",lambda m:m.update(qualification=True),"unchanged materialization scope qualification")
 manifest_case("missing-original75-asset",lambda m:m["complete_original75_assets"].pop(),"every original materialization metadata value retained")
 manifest_case("escaping-materialized-role",lambda m:m["files"][0].update(path=prefix+"../escape"),"contained complete materialized role")
 manifest_case("non-single-link-materialized-role",lambda m:m["files"][0]["version"].__setitem__(3,2),"complete historical single-link physical tuple")
 shortest=min((r for r in material["files"]if r["bytes"]>0),key=lambda r:(r["bytes"],r["path"]))
 role=shortest["path"];source=archived(root,role);source_bytes=raw(source);changed=bytes([source_bytes[0]^1])+source_bytes[1:];relative_changed=source.relative_to(root).as_posix()
 def changed_role(m):
  row=next(r for r in m["files"]if r["path"]==role);row.update(pin(changed));row["version"][4]=len(changed)
 manifest_case("changed-body-and-rebound-new-manifest",changed_role,"every complete independent materialized byte equals original role",[(relative_changed,changed)])
 extra=(prepared/"UNDECLARED_ACTUAL_FILE").relative_to(root).as_posix()
 attempt("undeclared-materialized-entity",stream,"both whole materialized directories contain exactly53 files and the report",[(extra,b"actual extra fixture byte\n")])
 attempt("missing-materialized-entity",stream,"No such file or directory",[(relative_changed,None)])
 need(len(records)==30,"all30 source-defined exact stdout and materialization refusals")
 for row in copied:need(pin(raw(own_namespace(fixture,row["path"])))=={k:row[k]for k in("bytes","sha256")},"all110 complete fixture inputs restored after all controls")
 result={"schema":"heptatorch.scalar-result.complete-original-two-record-stdout-controls.v1","status":"PASS_ALL30_ACTUAL_ENTRY_STDOUT_AND_MATERIALIZATION_REFUSALS","positive":{"source":pin(body),"stdout":pin(stream),"actual_records":2,"all53_materialized_files":True,"all75_original_asset_identities":True,"complete_original_metadata_and_resources":True},"fixture_inputs":copied,"cases":records,"all_original_inputs_unchanged":True,"all_historical_physical_tuples_remain_historical":True,"native_executed":False,"Torch_executed":False,"runtime_qualified":False,"production_registry_changed":False}
 report=save(out/"COMPLETE_STDOUT_PROTOCOL_CONTROLS.json",result)
 return{"status":result["status"],"complete_report":report,"actual_refusals":len(records),"complete_fixture_files":len(copied),"native_executed":False}

def original_processes(root,stage,manifest,pins,R):
 report=parse(raw(stage/"REPORT.json"));need(report["schema"]=="heptatorch.scalar-result.formal-independent-runtime-readback.v1"and report["status"]=="PASS_FORMAL_COMPLETE_INDEPENDENT_READBACK_ONLY"and report["error"]is None,"entire original formal readback report")
 need(report["source_run"]==52999943024 and report["source_head"]=="4778fa6cf7824f590f6e408d95bbc434dc0d2be6"and report["all_complete_inputs_unchanged"]is True,"sole original runtime binding and complete input stability");no_qualification(report)
 limits=parse(raw(stage/"OBSERVED_LIMITS.json"));need(limits==report["observed_limits"],"whole original observed resource report")
 facts=resource_facts(limits,report["memory_events_after"],R,"heptatorch-current110-scalar-runtime-readback-53015340656-1");pid=facts["stage_pid"];cg=facts["cgroup"]
 terminal=parse(raw(stage/"CHILD.json"));need(terminal==report["worker_process"],"whole original outer terminal")
 for key in("child_reaped","stdout_EOF","stderr_EOF","all_child_processes_terminated"):need(terminal[key]is True,"actual worker termination and full stream EOF "+key)
 need(terminal["exit_code"]==0 and terminal["child_cgroups"]==[] and{int(x)for x in terminal["cgroup_members_after_child_exit"].split()}=={pid},"whole actual worker descendants gone")
 stdout=bound(root,terminal["stdout"]);stderr=bound(root,terminal["stderr"]);need(stdout and stderr==b"","whole actual worker streams")
 need(terminal["outer_timeout_enforcer"]=="observed systemd RuntimeMaxUSec; whole cgroup KillMode","original complete outer enforcer")
 env={"PATH":"/usr/bin:/bin","LC_ALL":"C","PYTHONDONTWRITEBYTECODE":"1"};need(terminal["environment"]==env and terminal["cwd"]=="/home/runner/work/HeptaTorch/HeptaTorch","exact original worker environment and cwd")
 S=ROOT_PREFIX+"formal-readback";W=S+"/worker";C=ROOT_PREFIX+"custody";B=S+"/source";L=S+"/fixed-live-reader";worker_pid=terminal["pid"]
 expected_worker=["/usr/bin/python3","-I","-S","-B",B+"/READBACK_PIPELINE.py","worker","--package",B,"--reader",L,"--custody",C,"--output",W,"--parent-pid",str(pid),"--cgroup",cg,"--manifest-bytes",str(MANIFEST["bytes"]),"--manifest-sha256",MANIFEST["sha256"]]
 need(terminal["argv"]==expected_worker and worker_pid>0 and worker_pid!=pid,"entire actual original worker invocation")
 worker=parse(raw(stage/"worker/REPORT.json"));request=parse(raw(stage/"worker/REQUEST.json"))
 need(worker==report["complete_worker"]and worker["schema"]=="heptatorch.scalar-result.complete-runtime-readback-worker.v1"and worker["status"]=="PASS_COMPLETE_RUNTIME_INDEPENDENT_READBACK_ONLY"and worker["error"]is None,"whole actual complete worker report")
 need(parse(stdout)=={"status":worker["status"],"error":None,"runtime_qualified":False},"entire actual worker stdout equals saved report");no_qualification(worker)
 for obj in(worker,request):need(obj["inner_seconds"]==INNER and obj["outer_seconds"]==OUTER and obj["aggregate_memory_max_bytes"]==MEMORY and obj["nice"]==19,"unchanged original combined inner and outer budgets")
 need(0<worker["elapsed_seconds"]<INNER and worker["source_run"]==report["source_run"]and worker["source_head"]==report["source_head"],"actual complete worker deadline and sole input run")
 need(request["pid"]==worker_pid and request["actual_parent_pid"]==pid and request["cgroup"]==cg,"original actual worker parent and cgroup")
 need(bound(root,request["package_manifest"])==raw(stage/"source/FIXED_READBACK_INPUTS.json")and set(request["source_inputs"])==set(manifest["files"]),"whole executed worker20 source roles")
 for name,row in request["source_inputs"].items():need(bound(root,row)==raw(own_namespace(stage/"source",name),manifest["files"][name]),"whole executed worker source identity "+name)
 before=parse(raw(stage/"BEFORE_INPUTS.json"));after=parse(raw(stage/"FINAL_INPUTS.json"));need(after=={**before,"all_full_inputs_unchanged":True},"entire original before/final closure equal")
 need(set(before)=={"source","custody"}and set(before["source"])=={"package_manifest","package_files","reader_source_files"},"complete original source/custody role set")
 need(bound(root,before["source"]["package_manifest"])==raw(stage/"source/FIXED_READBACK_INPUTS.json"),"full original package manifest path binding")
 for key,wants in(("package_files",manifest["files"]),("reader_source_files",pins["files"])):
  need(set(before["source"][key])==set(wants),"all original watched source roles")
  for name,row in before["source"][key].items():need(pin(bound(root,row))==wants[name],"every full original watched source")
 need(set(before["custody"])=={"COMPLETE_SOURCE_RUN.zip","CENSUS.json","COMPLETE_SOURCE_JOB.log","ACTUAL_RUN_BINDING.json","REPORT.json"},"all original custody roles")
 for name,row in before["custody"].items():need(bound(root,row)==raw(root/"custody"/name),"whole actual original custody role "+name)
 labels=["derive-original-formal","original-runtime-audit","original65-machine64","neutral","complete-live","semantic-mutants"]
 need([v["label"]for v in worker["processes"]]==labels and set(worker["results"])==set(labels),"all six complete original readback processes in order")
 artifacts=C+"/artifact";capsule=artifacts+"/scalar-runtime/worker/LIVE_FAMILIES_COMPLETE.zip";reference=W+"/complete-original-reference"
 specs={
  "derive-original-formal":(B+"/DERIVE_COMPLETE_FORMAL_READER.py",["--basis",B+"/basis","--output",W+"/derived"]),
  "original-runtime-audit":(B+"/AUDIT_ORIGINAL_RUNTIME.py",["--artifact",artifacts,"--binding",C+"/ACTUAL_RUN_BINDING.json","--pipeline",B+"/basis/ORIGINAL_RUNTIME_PIPELINE.py","--output",W+"/original-runtime-audit"]),
  "original65-machine64":(W+"/derived/COMPLETE_FORMAL_READER.py",["--binding",C+"/ACTUAL_RUN_BINDING.json","--archive",C+"/COMPLETE_SOURCE_RUN.zip","--census",C+"/CENSUS.json","--output",W+"/original65-machine64"]),
  "neutral":(B+"/basis/ORIGINAL_NEUTRAL_READER.py",["--native-root",artifacts+"/scalar-runtime/worker/neutral","--reference-root",reference+"/reference","--upstream-root",reference+"/upstream","--protocol-admission",L+"/basis/ORIGINAL_PROTOCOL_ADMISSION.py","--protocol-model",L+"/basis/ORIGINAL_COMPLETE_HIA_MODEL.py","--protocol-closure",L+"/basis/COMPLETE_VALUE_CLOSURE.hepta","--output",W+"/neutral"]),
  "complete-live":(L+"/review.py",["--capsule",capsule,"--output",W+"/complete-live","--mode","complete"]),
  "semantic-mutants":(B+"/CHECK_READER_MUTATIONS.py",["--reader-package",L,"--reader-pins",B+"/LIVE_READER_PINS.json","--capsule",capsule,"--positive-report",W+"/complete-live/REPORT.json","--output",W+"/semantic-mutants"])}
 child_pids=[];reports={}
 for item in worker["processes"]:
  label=item["label"];directory=stage/"worker"/(label+"-process");t=parse(raw(directory/"TERMINAL.json"));q=parse(raw(directory/"REQUEST.json"))
  need(item=={"label":label,**t},"whole original ordered child terminal "+label)
  need(t["returncode"]==0 and t["reaped"]is True and t["stdout_EOF"]is True and t["stderr_EOF"]is True and t["failure"]is None and t["termination_actions"]==[] and t["child_cgroups"]==[],"actual complete pure-child termination and streams "+label)
  need({int(x)for x in t["cgroup_members_after"].split()}=={pid,worker_pid},"all original pure-child descendants gone "+label)
  need(t["native_executed"]is False and t["Torch_executed"]is False and t["pid"]>0 and t["pid"]not in(pid,worker_pid),"actual independent pure-child identity");child_pids.append(t["pid"])
  out=bound(root,t["complete_stdout"]);need(bound(root,t["complete_stderr"])==b""and out,"entire original pure-child output "+label)
  script,args=specs[label];body=bound(root,q["script"]);boot=bound(root,q["bootstrap"])
  need(q["script"]["path"]==script and q["bootstrap"]["path"]==B+"/NO_NATIVE_PROCESS_BOOTSTRAP.py"and pin(boot)==manifest["files"]["NO_NATIVE_PROCESS_BOOTSTRAP.py"],"whole original script and process-denial bootstrap")
  expected=["/usr/bin/python3","-I","-S","-B",B+"/NO_NATIVE_PROCESS_BOOTSTRAP.py","--script",script,"--bytes",str(len(body)),"--sha256",pin(body)["sha256"],"--",*args]
  need(q["argv"]==expected and q["environment"]==env and q["cwd"]==W+"/"+label+"-process"and q["parent_pid"]==worker_pid and q["aggregate_cgroup"]==str(group(cg)),"whole original child request and actual cgroup")
  need(q["absolute_worker_deadline_monotonic"]==t["absolute_worker_deadline_monotonic"]==request["absolute_combined_deadline_monotonic"]and 0<q["worker_seconds_remaining_at_launch"]<=INNER and 0<=t["elapsed_seconds"]<INNER,"one actual combined1500 deadline")
  if label!="derive-original-formal":
   result=worker["results"][label];b=bound(root,result["report"]);value=parse(b)
   need(result["report"]["path"]==W+"/"+label+"/REPORT.json"and value==result["result"]and value.get("error")is None and value["status"].startswith("PASS"),"entire actual independent result "+label)
   shown=original_runtime_stdout(root,stage,body,out,value)if label=="original-runtime-audit"else parse(out)
   if label=="original65-machine64":need(shown=={k:value.get(k)for k in("status","complete_members","source_files","machine_counts","imported_calls","native","image_headroom_bytes","replay_seconds","elapsed_seconds","error")},"entire original formal summary stdout")
   else:need(shown==value,"complete original child stdout equals full saved report "+label)
   reports[label]=value
 need(len(set(child_pids))==6,"six original distinct actual readback children")
 relation_entry=worker["results"]["derive-original-formal"];relation=parse(bound(root,relation_entry["whole_inverse"]))
 need(relation_entry["actual_derivation_completed"]is True and len(relation["edits"])==8,"original actual full eight-edit derivation")
 original=raw(stage/"source/basis/ORIGINAL_ACTUAL_FORMAL_READER.py");actual=raw(stage/"worker/derived/COMPLETE_FORMAL_READER.py",{"bytes":19634,"sha256":"fefa8ddf0f0d4bfb5e20c58137767d1d7c6b43cce7b21a8e352313860764240a"})
 need(relation["before"]=={"pin":pin(original),"whole_utf8":original.decode()}and relation["after"]=={"pin":pin(actual),"whole_utf8":actual.decode()},"full original/derived formal reader sources")
 text=original.decode()
 for e in relation["edits"]:need(text.count(e["before"])==1,"unique whole formal forward edit");text=text.replace(e["before"],e["after"])
 need(text.encode()==actual,"complete formal forward reconstruction")
 for e in reversed(relation["edits"]):need(text.count(e["after"])==1,"unique whole formal inverse edit");text=text.replace(e["after"],e["before"])
 need(text.encode()==original,"full eight-edit exact original inverse")
 old={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(original).body if isinstance(n,ast.FunctionDef)};new={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(actual).body if isinstance(n,ast.FunctionDef)}
 need(set(old)==set(new)and all(old[k]==new[k]for k in old if k!="main"),"all original formal decoder/stack/custody functions byte-structurally unchanged")
 marker="   source=obj('source/REPORT.json')['source_result'];";end="   report.update(status='PASS_COMPLETE_FORMAL_CAPTURE_AND_UNCHANGED_MACHINE_ALGORITHM_REPLAY'"
 oldtext=original.decode();newtext=actual.decode();need(oldtext[oldtext.index(marker):oldtext.index(end)]==newtext[newtext.index(marker):newtext.index(end)],"entire original source110/toolchain4/native65/machine64 algorithm region byte-identical")
 return {"resources":facts,"stage":report,"worker":worker,"child_pids":child_pids,"reports":reports}

def gzip_document(path,want):
 compressed=raw(path,want["compressed"]);maximum=want["decoded"]["bytes"];need(type(maximum)is int and maximum>=0,"exact original machine proof decoded length");decoder=zlib.decompressobj(31);decoded=decoder.decompress(compressed,maximum+1)
 need(len(decoded)<=maximum and not decoder.unconsumed_tail,"exact original machine proof output length");decoded+=decoder.flush()
 need(len(decoded)<=maximum and decoder.eof and not decoder.unused_data and pin(decoded)==want["decoded"],"whole complete machine proof gzip CRC EOF and SHA")
 return parse(decoded)
def semantic_reports(root,stage,reports,out):
 neutral=reports["neutral"];need(neutral["status"]=="PASS_COMPLETE_ACTUAL_SCALAR_REFERENCE_OWNER_PROTOCOL_REPLAY_ONLY","entire original neutral reader")
 for key,want in{"matrix_rows":7398,"type_class_rows":3888,"payload_boundary_rows":3510,"complete_frames":20411,"complete_Owner_endpoints":40822,"default_transitions":2304,"default_mutation_rollbacks":2304,"protocol_refusals":3696}.items():need(neutral[key]==want,"entire original neutral population "+key)
 need(neutral["return_and_full_exception_counts"]=={"success":5628,"260":1298,"258":140,"259":140,"261":96,"262":96},"all7398 actual return and exception outcomes")
 for key in("all_response_records_independently_reparsed","all_adjacent_Owner_chains_checked","every_full_exception_text_checked","all77_by48_protocol_labels_commands_defaults_codes_independently_checked"):need(neutral[key]is True,"entire original neutral semantic gate "+key)
 join=parse(raw(stage/"worker/neutral/COMPLETE_JOIN.json",neutral["complete_join"]));need(isinstance(join,list)and len(join)==7398 and all(row["whole_equal"]is True for row in join),"complete7398 original C10 join")
 raw(stage/"worker/neutral/COMPLETE_PROTOCOL_ADMISSION.json",neutral["protocol_admission"])
 need(neutral["runtime_qualified"]is False and neutral["source_contract_qualification_granted"]is False and neutral["production_registry_changed"]is False,"neutral alone does not grant qualification")
 formal=reports["original65-machine64"];need(formal["status"]=="PASS_COMPLETE_FORMAL_CAPTURE_AND_UNCHANGED_MACHINE_ALGORITHM_REPLAY"and formal["run_id"]==52999943024 and formal["job_id"]==164103345183 and formal["artifact_id"]==18348091979 and formal["head"]=="4778fa6cf7824f590f6e408d95bbc434dc0d2be6","whole original formal machine reader identity")
 need(formal["complete_members"]==897 and formal["decoded_bytes"]==355757347 and formal["source_files"]==110 and formal["builder_inputs"]==70 and formal["watched_inputs"]==120 and formal["machine_counts"]=={"functions":4510,"blocks":44638,"instructions":211289}and formal["imported_calls"]==26586,"all original source110/toolchain4/native65/machine64 populations")
 need(len(formal["original_tool_processes"])==4 and len(formal["original65_processes"])==65 and len(formal["original65_runtime_children"])==65,"all original65 and four real tool process records")
 need(formal["native"]=={"bytes":16769024,"sha256":"f16eca064f79e3a2cbb06361e2b08e77d5ab755cda1f448bcf1d6f31fed085ea"}and formal["image_headroom_bytes"]==8192,"exact sole original f16 image identity")
 need(formal["complete_CRC_SHA_GitSHA_EOF"]is True and formal["original_four_blocks_AST_nodes"]==49 and formal["new_scalar1500_1800_runtime_gate_satisfied"]is False,"original formal algorithm replay retained at its declared scope")
 no_qualification(formal,("native_executed","Torch_executed","compiler_executed","linker_executed","runtime_qualified","production_registry_changed"))
 whole=gzip_document(stage/"worker/original65-machine64/COMPLETE_REPLAY.json.gz",formal["complete_replay"]);need(whole["schema"]=="heptatorch.scalar-result.complete-original-algorithm-replay.v1"and len(whole["units"])==64 and whole["all_decoded_records_equal"]is True,"every full original decoded unit and complete machine replay")
 no_qualification(whole,("native_executed","Torch_executed","runtime_qualified"))
 live=reports["complete-live"];need(live["schema"]=="heptatorch.scalar-result.complete-independent-live-reader.v1"and live["status"]=="PASS_COMPLETE_BOTH_LIVE_FAMILY_SOURCE_OWNER_DEFAULT_FRAME_REPLAY"and live["mode"]=="complete"and live["error"]is None,"actual complete both-family reader")
 no_qualification(live);need(live["global_qualification_counts_changed"]is False and(live["declaration_denominator"],live["derivative_denominator"],live["functionalization_denominator"])==(2590,688,17),"unchanged complete qualification denominators")
 need(live["actual_reader_nice"]==19 and live["actual_reader_child_deadline_seconds"]==INNER and live["blocked_execution_attempts"]==[] and live["observer_imported"]is False and live["unchanged_original_fixture_replay_uses_captured_real_bytes"]is True,"actual reader isolation and complete original fixture reuse")
 counts={"complete_frames":41502,"complete_Owner_endpoints":83004,"real_C10_matrix_rows":14796,"full_C10_exceptions":3540,"all_original_Owner_refusals":50,"all_default_transitions":4608,"all_default_rollbacks":4608,"all_source_protocol_refusals":7392,"all_new_mixed_frames":292,"all_new_foreign_refusals":24,"all_new_framing_refusals":48,"all_new_unknown_refusals":6}
 for key,want in counts.items():need(live["result"][key]==want,"complete original live population "+key)
 need(live["result"]["complete_live_family_gate"]is True and live["result"]["producer_required_aggregate4GiB"]is True and live["result"]["independent_outer_systemd_gate_in_this_capsule"]is False,"complete live result remains distinct from actual outer service admission")
 capsule=root/"custody/artifact/scalar-runtime/worker/LIVE_FAMILIES_COMPLETE.zip";census=parse(raw(stage/"worker/complete-live/COMPLETE_CAPSULE_CENSUS.json"));need(census["archive"]==live["capsule"]and census["member_count"]==len(census["members"]),"whole original live capsule binding")
 live_zip=complete_zip(capsule,live["capsule"],census,max_archive=12*1024*1024,max_decoded=268435456);proofs={"positive":complete_proof(stage/"worker/complete-live/COMPLETE_PROOF.jsonl.gz",live["complete_proof"])}
 need(proofs["positive"]["rows"]==105220,"all105220 complete positive source/frame/Owner proof rows")
 originals={r["path"]:r for r in census["members"]};inputs={n for n in originals if n.startswith("inputs/")};need(len(inputs)==46,"all46 complete original producer source inputs")
 mutant=reports["semantic-mutants"];need(mutant["schema"]=="heptatorch.scalar-result.full-reader-complete-semantic-mutation-controls.v1"and mutant["status"]=="PASS_ALL6_FULL_READER_SEMANTIC_REFUSALS"and mutant["error"]is None and mutant["source_actual_capsule"]==live["capsule"]and mutant["all_original50_Owner_controls_retained"]is True and mutant["original_R53_registry_changed"]is False,"all six actual full-reader semantic controls with all original Owner refusals")
 no_qualification(mutant,("native_executed","Torch_executed","runtime_qualified"))
 nodes=[node.value for node in ast.parse(raw(stage/"source/CHECK_READER_MUTATIONS.py")).body if isinstance(node,ast.Assign)and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)and node.targets[0].id=="CASES"]
 need(len(nodes)==1,"one complete source-defined refusal population");cases=ast.literal_eval(nodes[0]);need(len(cases)==6 and[row["mutation"]for row in mutant["cases"]]==list(cases),"exact original six semantic refusal names and order")
 controls={}
 with zipfile.ZipFile(capsule)as original_zip:
  for row in mutant["cases"]:
   name=row["mutation"];case=stage/"worker/semantic-mutants"/name;need(parse(raw(case/"REPORT.json"))==row,"complete identical per-mutation original report")
   need(row["status"]=="PASS_EXPECTED_FULL_READER_REFUSAL"and row["expected_refusal"]==row["actual_error"]==cases[name]and row["actual_error_type"]=="ValueError"and row["actual_full_review_entry_invoked"]is True and row["producer_source_admission_not_bypassed"]is True and row["complete_actual_traceback"],"actual source-owned exact semantic refusal "+name)
   no_qualification(row,("native_executed","Torch_executed","runtime_qualified"));mutant_census=parse(raw(case/"COMPLETE_MUTANT_CENSUS.json"));need(mutant_census["archive"]==row["whole_mutated_input"],"entire mutated input binding")
   mutated=case/"COMPLETE_MUTATED_CAPSULE.zip";full=complete_zip(mutated,row["whole_mutated_input"],mutant_census,max_archive=12*1024*1024,max_decoded=268435456)
   relation=parse(raw(case/"MUTATION_RELATION.json"));need(relation["mutation"]==name and relation["expected_refusal"]==cases[name]and relation["original_capsule"]==live["capsule"]and relation["mutated_capsule"]==row["whole_mutated_input"],"whole declared mutation relation")
   changed={v["path"]:v for v in relation["whole_changed_members"]};removed={v["path"]:v for v in relation["whole_removed_members"]};actuals={v["path"]:v for v in mutant_census["members"]}
   need(len(changed)==len(relation["whole_changed_members"])and len(removed)==len(relation["whole_removed_members"])and not(set(changed)&set(removed)),"unique exact mutation edit set")
   need(set(actuals)==(set(originals)-set(removed))|set(changed)and inputs=={n for n in actuals if n.startswith("inputs/")}and not(inputs&(set(changed)|set(removed))),"complete original member population and all producer inputs retained")
   with zipfile.ZipFile(mutated)as new_zip:
    for member in sorted(set(originals)|set(actuals)):
     before=original_zip.read(member)if member in originals else None;after=new_zip.read(member)if member in actuals else None
     if member in changed:need(changed[member]["before"]==(pin(before)if before is not None else None)and changed[member]["after"]==pin(after),"whole exact declared mutant bytes")
     elif member in removed:need(removed[member]["before"]==pin(before)and after is None,"whole exact declared removal")
     else:need(before==after,"every complete undeclared member byte unchanged")
   proofs[name]=complete_proof(case/"reader-output/COMPLETE_PROOF.jsonl.gz",row["proof"]);controls[name]={"archive":full,"intended_refusal":cases[name],"all46_inputs_byte_equal":True,"whole_declared_mutation_inverse":True}
 audit=reports["original-runtime-audit"];need(audit["status"]=="PASS_COMPLETE_ACTUAL_RUNTIME_RESOURCE_AND_SOURCE_CUSTODY"and audit["result"]["head"]=="4778fa6cf7824f590f6e408d95bbc434dc0d2be6"and audit["result"]["run_id"]==52999943024 and audit["result"]["job_id"]==164103345183,"entire original native runtime resource audit")
 result=audit["result"]
 need(result["actual_original_inner_seconds"]==INNER and result["actual_original_outer_seconds"]==OUTER and result["actual_original_aggregate_MemoryMax_bytes"]==MEMORY and result["actual_original_nice"]==19 and result["all_original_streams_full_read"]is True and result["original_all50_Owner_refusals_observed"]==50,"all actual original native resources and Owner controls")
 save(out/"COMPLETE_PROOF_AND_POPULATION_REVIEW.json",{"complete_positive":live_zip,"populations":counts,"all_seven_complete_proof_streams":proofs,"all_six_source_defined_refusals":controls,"complete_original_machine_replay":formal["complete_replay"],"all46_original_producer_inputs_unchanged":True,"runtime_qualified":False})
 return {"populations":counts,"complete_positive_proof_rows":proofs["positive"]["rows"],"full_refusal_controls":len(controls),"all_original65_and64_proofs_preserved":True,"all_original_native_resources_preserved":True}
def audit_complete(a,out):
 custody=a.custody;binding=parse(raw(custody/"ACTUAL_RUN_BINDING.json"));capture=parse(raw(custody/"REPORT.json"))
 need((binding["schema"],binding["run_id"],binding["job_id"],binding["run_attempt"],binding["head"],binding["artifact_id"])==("heptatorch.scalar-result.actual-independent-readback-artifact-binding.v1",RUN,JOB,1,HEAD,18355874644),"exact sole official independent readback binding")
 need(binding["archive"]==ARCHIVE and binding["all_archive_members_full_read"]is True and binding["native_executed"]is False and capture["status"]=="PASS_COMPLETE_OFFICIAL_FIXED_READBACK_CUSTODY"and capture["error"]is None,"complete actual fixed custody")
 census=parse(raw(custody/"CENSUS.json",binding["census"]));need(census["archive"]==ARCHIVE and census["member_count"]==len(census["members"])and census["all_member_CRC_SHA256_GitSHA_EOF_checked"]is True,"whole actual complete outer census")
 root=custody/"artifact";outer=complete_zip(custody/"COMPLETE_READBACK_RUN.zip",ARCHIVE,census,root)
 log=raw(custody/"COMPLETE_READBACK_JOB.log",binding["complete_job_log"]);need(pin(log)=={"bytes":29045,"sha256":"59ac498618c285eb2f6b8f192f03255f99670db438a346e9ea96f35cd27c3e5f"}and log.startswith(b"\xef\xbb\xbf"),"entire independently observed original log with original BOM")
 for name,want in binding["metadata_files"].items():raw(own_namespace(custody,name),want)
 original=parse(raw(root/"custody/ACTUAL_RUN_BINDING.json"));need(original["run_id"]==52999943024 and original["job_id"]==164103345183 and original["head"]=="4778fa6cf7824f590f6e408d95bbc434dc0d2be6"and original["artifact_id"]==18348091979,"whole nested original runtime binding")
 expected={"bytes":45947465,"sha256":"ccda71f01115d67b6651c8bf1076759a1b7284a82dfca644d54f2e12642e26a1"};need(original["archive"]==expected,"exact original native whole ZIP")
 original_census=parse(raw(root/"custody/CENSUS.json",original["census"]));need(original_census["member_count"]==897 and original_census["decoded_bytes"]==355757347,"all897 original runtime members")
 nested=complete_zip(root/"custody/COMPLETE_SOURCE_RUN.zip",expected,original_census,root/"custody/artifact")
 stage=root/"formal-readback";P,R,manifest,pins=input_closure(root,stage,a.basis,a.reader_basis,out);executed=original_processes(root,stage,manifest,pins,R);stdout_controls=runtime_stdout_controls(root,stage,out);semantic=semantic_reports(root,stage,executed["reports"],out)
 save(out/"COMPLETE_ORIGINAL_RESOURCE_REVIEW.json",{"actual_original_readback_resources":executed["resources"],"original_stage_report":executed["stage"],"original_six_children":executed["child_pids"],"all_original_source20_live21":True,"whole_current_readback_package_unchanged":True,"native_executed":False,"runtime_qualified":False})
 return {"whole_outer":outer,"whole_nested_original":nested,"actual_original_readback_resources":executed["resources"],"semantics":semantic,"complete_stdout_protocol_controls":stdout_controls,"same_fixed_original_head":HEAD,"new_combined_image_admitted":False}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for key in("custody","basis","reader-basis","output"):p.add_argument("--"+key,type=Path,required=True)
 p.add_argument("--parent-pid",type=int,required=True);p.add_argument("--cgroup",required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated assertion-enabled full audit")
 need(not a.output.exists(),"fresh complete artifact-audit worker");a.output.mkdir();start=time.monotonic();error=None;result={};before_source=pin(raw(Path(__file__)))
 def timeout(signum,frame):raise TimeoutError("one original combined1500-second artifact audit budget")
 signal.signal(signal.SIGALRM,timeout);signal.alarm(INNER)
 try:
  cg=group(a.cgroup);need(os.getppid()==a.parent_pid and os.getpriority(os.PRIO_PROCESS,0)==19 and Path("/proc/self/cgroup").read_text()=="0::"+a.cgroup+"\n"and(cg/"memory.max").read_text().strip()==str(MEMORY),"actual audit worker original parent/nice/aggregate4GiB")
  need({int(x)for x in(cg/"cgroup.procs").read_text().split()}=={a.parent_pid,os.getpid()}and not[p for p in cg.iterdir()if p.is_dir()]and resource.getrlimit(resource.RLIMIT_CPU)==(resource.RLIM_INFINITY,resource.RLIM_INFINITY)and(cg/"cpu.max").read_text().split()[0]=="max","actual complete isolated audit process set and no CPU quota")
  save(a.output/"REQUEST.json",{"pid":os.getpid(),"parent_pid":os.getppid(),"cgroup":a.cgroup,"inner_seconds":INNER,"outer_seconds":OUTER,"aggregate_memory_max_bytes":MEMORY,"nice":19,"source":before_source,"original_run":RUN,"original_head":HEAD})
  result=audit_complete(a,a.output);need(time.monotonic()-start<INNER and pin(raw(Path(__file__)))==before_source,"whole audit completes within unchanged combined budget and unchanged source")
 except BaseException:error=traceback.format_exc()
 finally:signal.alarm(0)
 report={"schema":"heptatorch.scalar-result.complete-readback-artifact-audit-worker.v1","status":"FAIL_COMPLETE_READBACK_ARTIFACT_AUDIT"if error else"PASS_COMPLETE_READBACK_ARTIFACT_CUSTODY_AND_RESOURCE_REVIEW_ONLY","error":error,"result":result,"elapsed_seconds":time.monotonic()-start,"inner_seconds":INNER,"outer_seconds":OUTER,"aggregate_memory_max_bytes":MEMORY,"nice":os.getpriority(os.PRIO_PROCESS,0),"native_executed":False,"Torch_executed":False,"runtime_qualified":False,"whole_frontend_qualified":False,"production_registry_changed":False,"new_combined_image_admitted":False}
 save(a.output/"REPORT.json",report);print(json.dumps(report,sort_keys=True),flush=True);return int(error is not None)
if __name__=="__main__":raise SystemExit(main())
