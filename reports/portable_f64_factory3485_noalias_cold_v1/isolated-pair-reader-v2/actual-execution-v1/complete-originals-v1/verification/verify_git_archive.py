"""Whole Git-part and ZIP readback of original failed pair633f; no reader execution."""
import argparse,hashlib,importlib.util,json,stat,zipfile
from pathlib import Path
ZIP=(39624671,"892619a3c8200f3b829bab113d8add9f06890ac470aca75563e91ce62c69bd3f")
MANIFEST=(90787,"257cbf7c0d471e977c72bff74031425e022b181d14fe7cf68c79f4a263e09a86")
HELPER=(10402,"b4a90773aff8f7a765fb3ede1043db034b1b7af29dc31a3334d5322400cc6ef6")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(ok,text):
 if not ok:raise ValueError("complete633f readback: "+text)
def sha(b):return hashlib.sha256(b).hexdigest()
def stable(path):
 path=Path(path);s=path.lstat()
 need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary input")
 before={k:getattr(s,k)for k in FIELDS};b=path.read_bytes()
 need({k:getattr(path.lstat(),k)for k in FIELDS}==before and len(b)==s.st_size,"whole stable read")
 return b,before
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ("transport-report","parts","archive-helper","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();out=a.output.absolute();need(not out.exists(),"fresh output");out.mkdir(parents=True)
 rb,ri=stable(a.transport_report.resolve());r=json.loads(rb)
 need(r["status"]=="PASS_COMPLETE_EXISTING_ZIP_PARTS_AND_METADATA_PRESERVED"and (r["source_bytes"],r["source_sha256"])==ZIP and r["original_pair_qualified"]is False and r["binding_reader_executed"]is False and r["whole_remote_byte_postread"]is True,"original ZIP and pure successful transport")
 parts=r["parts"];need(len(parts)==76,"all76 parts")
 directory=a.parts.resolve();need(set(x.name for x in directory.iterdir())=={x["name"]+".bin"for x in parts},"exact full part census")
 offset=0;digest=hashlib.sha256();inputs={};joined=out/"complete-originals.zip"
 with joined.open("xb")as stream:
  for i,row in enumerate(parts):
   need(row["name"]=="zip-part-%03d"%i and row["offset"]==offset and row["whole_remote_byte_postread"]is True,"contiguous whole original parts")
   path=directory/(row["name"]+".bin");b,identity=stable(path)
   need((len(b),sha(b))==(row["bytes"],row["sha256"])and len(b)==min(512*1024,ZIP[0]-offset),"complete part bytes")
   need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"],"complete Git blob")
   stream.write(b);digest.update(b);offset+=len(b);inputs[str(path)]=dict(bytes=len(b),sha256=sha(b),physical_identity=identity)
 need((offset,digest.hexdigest())==ZIP,"complete ZIP whole join")
 hb,hi=stable(a.archive_helper.resolve());need((len(hb),sha(hb))==HELPER,"whole controlled archive helper")
 spec=importlib.util.spec_from_file_location("fixed633f_archive_reader",a.archive_helper.resolve());m=importlib.util.module_from_spec(spec)
 exec(compile(hb,str(a.archive_helper.resolve()),"exec"),m.__dict__)
 raw,ji=stable(joined);need((len(raw),sha(raw))==ZIP,"whole independent joined-file read")
 result=m.verify_zip(raw,MANIFEST,(104,99,866373443));del raw
 with zipfile.ZipFile(joined)as z:
  mb=z.read("_archive/complete-file-manifest.json");need((len(mb),sha(mb))==MANIFEST,"complete manifest")
  manifest=json.loads(mb);files=manifest["source_before"]["files"]
  failure=z.read("execution/report.json")
  need((len(failure),sha(failure))==(1825,"e991b50c0259f2fd647f49fa41f7b4dc3853588a7a07b3e414f7c9ac24c83db4"),"whole original failure")
  original=json.loads(failure)
  need(original["status"]=="FAIL_FOUR_ISOLATED_ORIGINAL_BINDINGS"and original["aggregate_timeout_seconds"]==1200 and original["aggregate_address_space_bytes"]==4<<30,"original failure and budget unchanged")
  plan_raw=z.read("execution/plan.json");need((len(plan_raw),sha(plan_raw))==(51738,"8818fb13f5390ab7d71dd646f4756ee55e471e154fa586e82884d5b984e1a5e6"),"whole original plan")
  plan=json.loads(plan_raw);bound=0
  for role in ("reader_inputs_before","complete_original_consumer_inputs_before"):
   for name,row in plan[role].items():
    key="declared-source/"+role+"/"+(Path(row["path"]).name if role=="reader_inputs_before"else name)
    need(all(files[key][k]==row[k]for k in ("path","bytes","sha256","mode","physical_identity")),"original whole declared source identity")
    bound+=1
  child={}
  for label in ("first-before","second-before","first-after","second-after"):
   t=json.loads(z.read("execution/"+label+"/terminal.json"))
   need(t["stdout_eof"]is True and t["stderr_eof"]is True and t["output_complete"]is True,"original child dual EOF")
   need((t["returncode"],t["timed_out"])==((-15,True)if label=="second-after"else(0,False)),"original outcomes")
   child[label]=dict(returncode=t["returncode"],timed_out=t["timed_out"],elapsed_seconds=t["elapsed_seconds"])
 for name,row in inputs.items():
  b,s=stable(Path(name));need((len(b),sha(b))==(row["bytes"],row["sha256"])and s==row["physical_identity"],"all downloaded parts unchanged")
 need(stable(a.transport_report.resolve())==(rb,ri)and stable(a.archive_helper.resolve())==(hb,hi),"reader and transport bytes unchanged")
 b,s=stable(joined);need((len(b),sha(b))==ZIP and s==ji,"whole joined ZIP unchanged")
 report=dict(status="PASS_COMPLETE_FAILED_PAIR_ORIGINALS_GIT_READBACK",archive=dict(bytes=ZIP[0],sha256=ZIP[1]),full_archive_check=result,
  parts=len(parts),complete_declared_sources=bound,original_execution_files=sum(n.startswith("execution/")for n in files),
  original_pair_status=original["status"],original_pair_qualified=False,original_children=child,downloaded_part_inputs=inputs,
  original_physical_identity_not_transferred=True,binding_reader_executed=False,compiler_executed=False,HIA_executed=False,Torch_executed=False)
 data=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(out/"report.json").write_bytes(data)
 need((out/"report.json").read_bytes()==data,"whole output readback")
 print(json.dumps(dict(status=report["status"],archive=report["archive"],report_bytes=len(data),report_sha256=sha(data))))
if __name__=="__main__":main()
