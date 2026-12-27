#!/usr/bin/env python3
"""Verify the frozen af97 records. This program never runs native tests."""
import argparse,base64,collections,hashlib,json,lzma,os,pathlib,shutil,stat,struct,sys,zlib
sys.dont_write_bytecode=True
MAGIC=b"AF97-RECORDS-v1\n"
END=b"END-AF97-RECORDS\n"
CHUNK=1048576
def need(value,message):
 if not value:raise ValueError(message)
def identity(data):
 return {"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()}
def git_sha(data):
 return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
def normalized(value):
 p=pathlib.PurePosixPath(value)
 need(isinstance(value,str) and value and not p.is_absolute() and ".." not in p.parts and str(p)==value,"normalized package path")
 return p
def stable(path):
 path=pathlib.Path(path)
 need(not any(p.is_symlink() for p in (path,*path.parents)),"symlink rejected")
 with os.fdopen(os.open(path,os.O_RDONLY|os.O_NOFOLLOW),"rb") as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular file required")
  b=f.read();z=os.fstat(f.fileno())
 fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
 need(fields(a)==fields(z)==fields(path.lstat()) and len(b)==a.st_size,"file changed during read")
 return b
def checked(path,pin):
 data=stable(path)
 need(identity(data)=={k:pin[k] for k in ("bytes","sha256")},"byte/SHA256 mismatch: "+str(path))
 if "git_blob_sha1" in pin:need(git_sha(data)==pin["git_blob_sha1"],"Git blob mismatch: "+str(path))
 return data
def package(root):
 lock=json.loads(stable(root/"LOCK.json"))
 need(lock["schema"]=="heptatorch.af97.qualification-records.lock.v1","lock schema")
 manifest=json.loads(checked(root/"PACKAGE_MANIFEST.json",lock["package_manifest"]))
 need(manifest["schema"]=="heptatorch.af97.qualification-records.package.v1","manifest schema")
 rows=manifest["files"];names=[x["path"] for x in rows]
 need(names==sorted(set(names)),"unique sorted package membership")
 actual=[]
 for d,ds,fs in os.walk(root,followlinks=False):
  for name in ds:need(not pathlib.Path(d,name).is_symlink(),"package symlink directory")
  for name in fs:actual.append(pathlib.Path(d,name).relative_to(root).as_posix())
 need(set(actual)==set(names)|{"LOCK.json","PACKAGE_MANIFEST.json"},"package omission or extra file")
 for row in rows:
  normalized(row["path"]);checked(root/row["path"],row)
 need(len(actual)==lock["physical_files"],"physical file population")
 streams=json.loads(checked(root/"STREAMS.json",lock["streams"]))
 qualification=json.loads(checked(root/"QUALIFICATION.json",lock["qualification"]))
 return lock,manifest,streams,qualification
def xz_stream(root,descriptor):
 need(descriptor["encoding"]=="base64-consecutive-chunks-of-one-xz-stream","encoding")
 parts=descriptor["parts"];need(parts and len({p["path"] for p in parts})==len(parts),"chunk population")
 z=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=268435456)
 ch=hashlib.sha256();rh=hashlib.sha256();cn=rn=0
 for part in parts:
  normalized(part["path"]);text=checked(root/part["path"],part)
  need(len(text)<=900000,"900000-byte UTF8 chunk limit")
  text.decode("ascii");b=base64.b64decode(text,validate=True)
  need(base64.b64encode(b)==text,"canonical base64")
  need(len(b)==part["decoded_bytes"] and hashlib.sha256(b).hexdigest()==part["decoded_sha256"],"decoded chunk identity")
  cn+=len(b);ch.update(b)
  need(not z.eof,"data after XZ end")
  data=z.decompress(b,max_length=CHUNK)
  while True:
   if data:
    rn+=len(data);need(rn<=descriptor["uncompressed"]["bytes"],"decompression exceeds exact size")
    rh.update(data);yield data
   if z.eof:need(not z.unused_data,"trailing or concatenated XZ stream");break
   if z.needs_input:break
   data=z.decompress(b"",max_length=CHUNK)
 need(z.eof and not z.unused_data,"incomplete XZ stream")
 need({"bytes":cn,"sha256":ch.hexdigest()}==descriptor["compressed"],"whole compressed stream")
 need({"bytes":rn,"sha256":rh.hexdigest()}==descriptor["uncompressed"],"whole reconstructed stream")
def validate_index(index,streams,qualification):
 need(index["schema"]=="heptatorch.af97.lossless.original-files.v1","original index schema")
 need(index["record_verification_only"] is True,"record-only index")
 rows=index["files"];objects=index["objects"]
 need(len(rows)==streams["files"]==qualification["original_files"],"original file omission")
 need(len(objects)==streams["objects"]==qualification["distinct_contents"],"object omission")
 paths=[r["original_path"] for r in rows]
 need(paths==sorted(set(paths)),"original paths must be complete, sorted and unique")
 used=set();aliases=collections.defaultdict(list);groups=collections.Counter()
 for row in rows:
  path=row["original_path"];p=pathlib.PurePosixPath(path)
  need(p.is_absolute() and str(p)==path and ".." not in p.parts and path.startswith("/home/qq/"),"original path")
  k=row["object"];need(type(k) is int and 0<=k<len(objects),"object index")
  obj=objects[k];need(obj["object"]==k,"object order")
  need(all(row[f]==obj[f] for f in ("bytes","sha256","git_blob_sha1")),"alias identity mismatch")
  need(type(row["bytes"]) is int and row["bytes"]>=0,"original byte length")
  need(row["groups"]==sorted(set(row["groups"])) and row["groups"],"scope groups")
  used.add(k);aliases[k].append(row)
  for g in row["groups"]:groups[g]+=1
 need(used==set(range(len(objects))),"unreferenced or omitted object")
 need(groups["original219"]==index["original219_count"]==219,"all original 219 records")
 need(groups["original610_transport_parts"]==index["original_transport_parts_count"]==610,"all original 610 transport fragments")
 need(sum(r["bytes"] for r in rows)==streams["logical_bytes"]==qualification["original_bytes"],"logical bytes")
 need(sum(r["bytes"] for r in objects)==streams["unique_object_bytes"]==qualification["distinct_content_bytes"],"unique content bytes")
 need(index["native_identity_only"]==streams["native_identity_only"]==qualification["recorded_native"],"single native identity")
 return aliases,dict(groups)
class Reader:
 def __init__(self,it):self.it=iter(it);self.buf=bytearray();self.done=False
 def take(self,n):
  while len(self.buf)<n and not self.done:
   try:self.buf.extend(next(self.it))
   except StopIteration:self.done=True
  need(len(self.buf)>=n,"truncated object archive")
  v=bytes(self.buf[:n]);del self.buf[:n];return v
 def end(self):
  need(not self.buf,"trailing object bytes")
  for b in self.it:need(not b,"trailing object stream")
  self.done=True
def decode_objects(root,streams,index,aliases,selected,extract):
 r=Reader(xz_stream(root,streams["record_objects"]))
 need(r.take(len(MAGIC))==MAGIC,"archive magic")
 need(struct.unpack("<Q",r.take(8))[0]==len(index["objects"]),"archive object count")
 keep={};all_paths=set()
 for obj in index["objects"]:
  k,n=struct.unpack("<QQ",r.take(16));sha=r.take(32).hex()
  need((k,n,sha)==(obj["object"],obj["bytes"],obj["sha256"]),"object header")
  paths=aliases[k];want=any(x["original_path"] in selected for x in paths)
  chunks=[] if want else None;h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(n).encode()+b"\0")
  f=None;primary=None;remaining=n;first=True
  if extract:
   primary=extract/pathlib.PurePosixPath(paths[0]["original_path"]).relative_to("/")
   primary.parent.mkdir(parents=True,exist_ok=True);f=primary.open("xb")
  try:
   while remaining:
    data=r.take(min(CHUNK,remaining));remaining-=len(data)
    if first:need(not data.startswith(b"\x7fELF"),"native/base ELF is not part of this record package");first=False
    h.update(data);g.update(data)
    if chunks is not None:chunks.append(data)
    if f:f.write(data)
  finally:
   if f:f.flush();os.fsync(f.fileno());f.close()
  need(h.hexdigest()==obj["sha256"] and g.hexdigest()==obj["git_blob_sha1"],"reconstructed object identity")
  if chunks is not None:
   data=b"".join(chunks)
   for row in paths:
    if row["original_path"] in selected:keep[row["original_path"]]=data
  for row in paths:
   need(row["original_path"] not in all_paths,"duplicate reconstruction");all_paths.add(row["original_path"])
   if extract and row is not paths[0]:
    dest=extract/pathlib.PurePosixPath(row["original_path"]).relative_to("/")
    dest.parent.mkdir(parents=True,exist_ok=True)
    with primary.open("rb") as src,dest.open("xb") as dst:shutil.copyfileobj(src,dst,CHUNK)
    checked(dest,row)
  if extract:checked(primary,paths[0])
 need(r.take(len(END))==END,"archive end")
 r.end();need(len(all_paths)==streams["files"],"all original files reconstructed")
 need(set(keep)==set(selected),"required record omission")
 return keep
def bound_json(records,pin):
 need(pin["path"] in records,"required original record missing")
 b=records[pin["path"]];need(identity(b)=={k:pin[k] for k in ("bytes","sha256")},"required original record identity")
 return json.loads(b)
def verify_claims(records,q,index):
 a=bound_json(records,q["original3918_report"]);s=bound_json(records,q["six_report"])
 need(a["status"]=="PASS_ORIGINAL3918_SINGLE_AF97_IMAGE" and a["cases"]==a["passed"]==3918 and a["failed"]==0 and a["groups"]==19 and a["actual_jobs"]==31,"recorded original3918 result")
 need(s["matched"]==5176 and len(s["observations"])==6,"recorded six result")
 need(a["native"]==s["native"]==q["recorded_native"],"recorded native boundary")
 need(a["source_index"]==s["source_index"]==q["recorded_source_index"],"recorded source boundary")
 need(a["actual_SOURCE"] is None and s["actual_SOURCE"] is None and a["full_pytorch_rewrite_complete"] is False,"qualification boundary")
 need(a["all31_original_resource_contracts_preserved"] is True and a["original_comparators_all_byte_equal"] is True,"original comparison/resource records")
 need(a["original_ELU410_execution_remains_unknown"] is True and a["original_976a_six_mish_failures_preserved"] is True,"historical failure boundary")
 need(sum(x["cases"] for x in a["groups_summary"])==3918 and all(x["failed"]==0 and x["passed"]==x["cases"] for x in a["groups_summary"]),"all 19 group records")
 need(sum(x["cases"] for x in s["observations"].values())==5176 and all(x["matched"]==x["cases"] for x in s["observations"].values()),"all six group records")
 warnings=bound_json(records,q["allocation_warning_record"])
 need(bool(warnings),"complete original warning record")
 for name,pin in q["historical_records"].items():bound_json(records,pin)
 transport=bound_json(records,q["original_transport_index"])
 need(len(transport["files"])==219 and sum(len(x["parts"]) for x in transport["files"])==610,"complete historical transport")
 for row in transport["files"]:
  original=records[row["logical"]["path"]]
  need(identity(original)=={k:row["logical"][k] for k in ("bytes","sha256")},"original219 identity")
  text=b"".join(records[p["path"]] for p in row["parts"])
  need(len(text)==row["base64_bytes"],"original transport byte length")
  raw=base64.b64decode(text,validate=True);need(identity(raw)==row["compressed"],"original compressed bytes")
  z=zlib.decompressobj();reconstructed=z.decompress(raw)+z.flush()
  need(z.eof and not z.unused_data and not z.unconsumed_tail and reconstructed==original,"complete original transport inverse")
  need(git_sha(original)==row["git_blob_sha1"],"original transport Git identity")
 status_candidates=collections.defaultdict(list)
 def walk_status(value):
  if isinstance(value,dict):
   if all(k in value for k in ("job_id","launch_nonce","state","exit_code","output_complete","output_durable","terminal_publication_confirmed")):
    status_candidates[value["job_id"]].append(value)
   for child in value.values():walk_status(child)
  elif isinstance(value,list):
   for child in value:walk_status(child)
 for pin in q["api_status_records"]:walk_status(bound_json(records,pin))
 groups=collections.defaultdict(dict)
 for row in index["files"]:
  for label in row["groups"]:
   if label.startswith("outer_six/"):groups[label[10:]][pathlib.PurePosixPath(row["original_path"]).name]=row
 need(len(groups)==42,"37 original jobs plus five preparation/collection jobs")
 required={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 jobs=[]
 for label,rows in sorted(groups.items()):
  need(set(rows)==required,"complete original six files")
  raw={name:records[row["original_path"]] for name,row in rows.items()}
  request=json.loads(raw["request.json"]);exit=json.loads(raw["exit.json"]);witness=json.loads(raw["exit.witness.json"])
  need(request["job_id"]==exit["job_id"]==witness["job_id"],"job identity")
  need(request["launch_nonce"]==exit["launch_nonce"]==witness["launch_nonce"],"nonce identity")
  need(witness["exit_sha256"]==identity(raw["exit.json"])["sha256"],"exit witness")
  candidates=status_candidates.get(exit["job_id"],[])
  need(candidates,"recorded API status required separately from raw exit.json")
  for api in candidates:
   need(all(k in api and api[k]==value for k,value in exit.items()),"raw exit must equal corresponding recorded API fields")
   need(api["state"]=="succeeded" and api["exit_code"]==0 and api["output_complete"] and api["output_durable"] and api["terminal_publication_confirmed"] and not api["timed_out"] and not api["cancelled"],"recorded API successful durable terminal")
  for stream,file in (("stdout","stdout.log"),("stderr","stderr.log")):
   need(exit["log_bytes"][stream]["seen"]==exit["log_bytes"][stream]["stored"]==len(raw[file]),"whole original stream")
   need(not exit["log_truncated"][stream] and exit["log_errors"][stream] is None,"original stream completeness")
  jobs.append({"label":label,"job_id":exit["job_id"],"nonce":exit["launch_nonce"],"timeout_seconds":request["timeout_seconds"],"memory_max_bytes":request["memory_max_bytes"],"stdout_bytes":len(raw["stdout.log"]),"stderr_bytes":len(raw["stderr.log"])})
 for label,expected in (("all680-canonical",337),("all680-matching",328)):
  row=next(x for x in jobs if x["label"]==label);need(row["stderr_bytes"]==expected,"original allocation warning stderr must remain intact")
 return {"original3918":{"cases":3918,"matched":3918,"groups":19,"actual_jobs":31},"six":{"cases":5176,"matched":5176,"groups":6,"frames":sum(x["frames"] for x in s["observations"].values()),"owner_reads":sum(x["owner_reads"] for x in s["observations"].values())},"actual_job_records":jobs}
def run(root,output,extract_originals=False,write_index=False):
 lock,manifest,streams,q=package(root)
 index_bytes=b"".join(xz_stream(root,streams["original_files_index"]))
 index=json.loads(index_bytes);aliases,groups=validate_index(index,streams,q)
 selected={p["path"] for p in q["required_json_records"]}
 for row in index["files"]:
  if any(g.startswith("outer_six/") or g in ("original219","original610_transport_parts") for g in row["groups"]):selected.add(row["original_path"])
 need(root.resolve()!=output.resolve() and root.resolve() not in output.resolve().parents,"output must be outside immutable package")
 output.mkdir(parents=True,exist_ok=False)
 extract=output/"original-files" if extract_originals else None
 if extract:extract.mkdir()
 records=decode_objects(root,streams,index,aliases,selected,extract)
 results=verify_claims(records,q,index)
 if write_index:
  with (output/"ORIGINAL_FILES_INDEX.json").open("xb") as f:f.write(index_bytes)
 report={"schema":"heptatorch.af97.qualification-record-verification.v1","status":"PASS_EXACT_RECORD_RECONSTRUCTION","record_verification_only":True,"native_executed":False,"compiler_executed":False,"Torch_executed":False,"source_admission_executed":False,"historical_records_unchanged":True,"native":q["recorded_native"],"original_files":len(index["files"]),"original_bytes":streams["logical_bytes"],"distinct_contents":len(index["objects"]),"all_original_file_bytes_SHA256_and_Git_blob_SHA1_verified":True,"all_original219_and610_transport_fragments_present":True,"all_current_raw_owner_wire_and_warning_members_present":True,"scope_groups":groups,"recorded_results":results,"actual_SOURCE":None,"full_PyTorch_qualification":False,"original_index_identity":identity(index_bytes),"package_manifest_identity":lock["package_manifest"],"originals_extracted":bool(extract),"physical_identity_recreated":False}
 data=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
 with (output/"REPORT.json").open("xb") as f:f.write(data);f.flush();os.fsync(f.fileno())
 print(json.dumps({"status":report["status"],"original_files":report["original_files"],"recorded3918":3918,"recorded_six":5176,"native_executed":False,"report":{"path":str(output/"REPORT.json"),**identity(data)}},sort_keys=True),flush=True)
 return report
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",required=True,type=pathlib.Path);p.add_argument("--extract-originals",action="store_true");p.add_argument("--write-index",action="store_true");a=p.parse_args()
 return run(pathlib.Path(__file__).resolve().parent,a.output,a.extract_originals,a.write_index)
if __name__=="__main__":main()
