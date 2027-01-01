#!/usr/bin/env python3
"""Replay the exact recorded origins of all 648 fixed byte bodies; no models."""
import argparse,ast,base64,collections,hashlib,io,json,os,resource,signal,stat,sys,tarfile,time,zlib
from pathlib import Path
MAX=67108864
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
MANIFEST_PIN=dict(bytes=276306,sha256="e2659e32a3aa60522d731029283cfc5b4cba06addac54f61865efc4b8205ef10")
REPORT_PIN=dict(bytes=2046621,sha256="de925e2b3ca085d247fdb982edd07bd8592d0702de471b40352db72e244d8f75")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gs(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def fields(s):return [getattr(s,k)for k in FIELDS]
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete new entity readback")
def unzip(b,maximum,wbits):
 d=zlib.decompressobj(wbits);raw=d.decompress(b,maximum+1)
 need(len(raw)<=maximum and d.eof and not d.unused_data and not d.unconsumed_tail,"one complete bounded compression stream")
 return raw
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--root",required=True);ap.add_argument("--manifest",required=True);ap.add_argument("--parts",required=True);ap.add_argument("--previous-report",required=True);ap.add_argument("--git-cache",required=True);ap.add_argument("--output",required=True);a=ap.parse_args()
 resource.setrlimit(resource.RLIMIT_CPU,(90,90));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(120)
 root=Path(a.root).resolve();out=Path(a.output).resolve();out.mkdir(parents=True,exist_ok=False);started=time.monotonic();reads=[];recovered=[];missing=[];failure=None;work=0
 def read(p,want,git=None):
  need(p.is_file()and not p.is_symlink(),"ordinary immutable transport input: "+str(p))
  with p.open("rb")as f:
   before=os.fstat(f.fileno());b=f.read();after=os.fstat(f.fileno())
  need(stat.S_ISREG(before.st_mode)and fields(before)==fields(after)==fields(p.stat()),"stable full nine-field input read")
  need(pin(b)==want,"whole input pin: "+str(p))
  if git is not None:need(gs(b)==git,"whole Git object identity")
  reads.append(dict(path=str(p),pin=want,before=fields(before),after=fields(after),complete_EOF=True,git_blob_sha=git));return b
 try:
  manifest=json.loads(read(Path(a.manifest),MANIFEST_PIN));prior=json.loads(read(Path(a.previous_report),REPORT_PIN))
  need(manifest["status"]=="PASS_ALL112_ORIGINAL_SOURCE_BYTES_AND_WHOLE_CAPSULE_INVERSE"and manifest["source_count"]==568,"entire selected origin manifest")
  need(prior["status"]=="PASS_EXACT_BYTE_RECOVERY_ONLY"and len(prior["recovered"])==648 and prior["recovered_bodies"]==648 and prior["recovered_bytes"]==93614848,"entire actual fixed recovery population")
  qraw=read(root/"prepared/MATERIALIZATION_REQUEST.v14.json",dict(bytes=18949,sha256="6935a21f45bf0e13fcbbe24116f24563ae67cd647e140f1754771a09a0271e1f"));q=json.loads(qraw)
  spec=json.loads(read(root/"derived-values/metadata/INSTALL_SPEC.json",q["spec"]));fixed={(x["bytes"],x["sha256"])for x in spec["fixed_inputs"]};need(len(spec["fixed_inputs"])==2564 and len(fixed)==1215,"all original fixed byte identities")
  chunks=[];offset=0
  for i,row in enumerate(manifest["parts"]):
   r=json.loads(read(Path(a.parts)/Path(row["name"]).name,{k:row[k]for k in("bytes","sha256")},row["git_blob_sha"]))
   b=base64.b64decode(r["data_base64"],validate=True);need(base64.b64encode(b).decode()==r["data_base64"]and pin(b)==r["raw"]and r["index"]==i and r["offset"]==offset,"exact ordered capsule part")
   chunks.append(b);offset+=len(b)
  compressed=b"".join(chunks);need(pin(compressed)==manifest["compressed"],"entire selected-source compression");archive_raw=unzip(compressed,manifest["archive"]["bytes"],31);need(pin(archive_raw)==manifest["archive"],"whole selected-source tar")
  expected={x["member"]:x for x in manifest["observations"]};need(len(expected)==112,"all local original sources")
  with tarfile.open(fileobj=io.BytesIO(archive_raw),mode="r:")as archive:
   seen=set()
   for member in archive:
    need(member.isfile()and member.name in expected and member.name not in seen,"unique ordinary declared capsule member");seen.add(member.name);row=expected[member.name]
    b=archive.extractfile(member).read();need(member.size==len(b)and pin(b)=={k:row[k]for k in("bytes","sha256")},"complete original capsule member")
    put(out/"origins"/Path(member.name).name,b)
   need(seen==set(expected),"complete capsule population")
  del archive_raw,compressed,chunks
  groups=collections.defaultdict(list)
  for row in prior["recovered"]:
   need((row["bytes"],row["sha256"])in fixed and row["whole_expected_original_bytes_equal"]is True,"recorded recovered body remains an original fixed input");groups[row["origin"][0]["source"]].append(row)
  need(set(groups)==set(manifest["selected_sources"]),"every exact original origin selected")
  for historical,targets in sorted(groups.items()):
   source=manifest["selected_sources"][historical];route=source["route"]
   if route=="Git":path=Path(a.git_cache)/source["git_blob_sha"];git=source["git_blob_sha"]
   elif route=="original-v14-reconstruction":path=root/source["relative_path"];git=None
   else:need(route=="complete-local-capsule","known complete source route");path=out/"origins"/Path(source["member"]).name;git=None
   if not path.is_file():missing.append(dict(historical_source=historical,required_source=source,current_path=str(path),target_count=len(targets)));continue
   raw=read(path,source["pin"],git);cache={():raw};parsed={};asts={}
   for target in targets:
    need(target["origin"][0]==dict(source=historical,pin=source["pin"]),"exact original lineage head");key=()
    for step in target["origin"][1:]:
     next_key=key+(json.dumps(step,sort_keys=True,separators=(",",":")),)
     if next_key in cache:key=next_key;continue
     value=cache[key]
     if "json_pointer"in step:
      identity=id(value)
      if identity not in parsed:parsed[identity]=json.loads(value)
      item=parsed[identity]
      for component in step["json_pointer"]:item=item[component]
      if set(step)=={"json_pointer","string_bytes"}:need(step["string_bytes"]is True and type(item)is str,"exact JSON string extraction");result=item.encode()
      else:need(set(step)=={"json_pointer","serialization"}and step["serialization"]=="sorted-indent2-LF"and type(item)is dict,"exact original JSON serialization");result=enc(item)
     elif "codec"in step:
      need(set(step)=={"codec","input"}and pin(value)==step["input"],"entire codec input")
      if step["codec"]=="canonical-base64":
       text=value.decode().rstrip("\n");result=base64.b64decode(text,validate=True);need(base64.b64encode(result).decode()==text,"canonical base64")
      else:need(step["codec"]in("gzip","zlib"),"original selected compression codec");result=unzip(value,MAX,31 if step["codec"]=="gzip"else 15)
      work+=len(result);need(work<=1073741824,"original total decoded work bound")
     elif "python_AST_constant_index"in step:
      need(set(step)=={"python_AST_constant_index","literal_kind"},"exact literal lineage")
      identity=id(value)
      if identity not in asts:asts[identity]=list(ast.walk(ast.parse(value.decode())))
      node=asts[identity][step["python_AST_constant_index"]];need(isinstance(node,ast.Constant)and type(node.value).__name__==step["literal_kind"]and type(node.value)in(str,bytes),"exact original AST literal")
      result=node.value.encode()if type(node.value)is str else node.value
     else:
      need(set(step)=={"member_bytes","tar_member"},"exact tar lineage")
      with tarfile.open(fileobj=io.BytesIO(value),mode="r:")as archive:
       members=archive.getmembers();need(len({m.name for m in members})==len(members)and all((m.isfile()or m.isdir())and not Path(m.name).is_absolute()and".."not in Path(m.name).parts for m in members),"original ordinary unique tar entries")
       member=archive.getmember(step["tar_member"]);need(member.isfile()and member.size==step["member_bytes"]<=MAX,"exact original bounded tar member");result=archive.extractfile(member).read();need(len(result)==member.size,"complete member EOF")
     need(len(result)<=MAX,"bounded complete intermediate bytes");cache[next_key]=result;key=next_key
    result=cache[key];want={k:target[k]for k in("bytes","sha256")};need(pin(result)==want,"complete original recovered body")
    p=out/"bodies"/target["sha256"];put(p,result);recovered.append(dict(**want,current_path=str(p),historical_origin=target["origin"],whole_expected_original_bytes_equal=True))
   del cache,parsed,asts,raw
  for row in reads:need(fields(Path(row["path"]).stat())==row["after"],"all current transport source entities unchanged")
 except BaseException as e:
  failure=dict(type=type(e).__name__,message=str(e))
 signal.alarm(0);complete=failure is None and not missing and len(recovered)==648 and sum(x["bytes"]for x in recovered)==93614848
 report=dict(schema="heptatorch.source147.exact-selected-origin-replay.v1",status="PASS_ALL648_COMPLETE_ORIGINAL_BYTE_REPLAYS"if complete else"FAIL_INCOMPLETE_OR_INVALID_ORIGINAL_BYTE_REPLAY",failure=failure,missing_sources=missing,complete=complete,current_reads=reads,recovered=recovered,recovered_bodies=len(recovered),recovered_bytes=sum(x["bytes"]for x in recovered),decoded_work_bytes=work,elapsed_seconds=time.monotonic()-started,recovery_resource=dict(cpu_seconds=90,wall_seconds=120,address_space_bytes=1073741824),historical_origin_paths_are_lineage_only=True,historical_entities_recreated=False,models_executed=False,native_executed=False,SOURCE_executed=False,full_SOURCE_admission=None)
 put(out/"REPORT.json",enc(report));print(json.dumps({k:report[k]for k in("schema","status","complete","failure","recovered_bodies","recovered_bytes","elapsed_seconds","full_SOURCE_admission")},sort_keys=True));return 0 if complete else 1
if __name__=="__main__":sys.exit(main())
