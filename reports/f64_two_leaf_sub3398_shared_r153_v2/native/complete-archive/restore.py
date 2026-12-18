#!/usr/bin/env python3
"""Restore and fully verify the existing sub36 archive; never run native or Torch."""
import argparse,base64,decimal,hashlib,io,json,lzma,os,stat,sys,tarfile,zlib
from pathlib import Path,PurePosixPath
BOUND={}
AUDIT=dict(process_attempts=0,torch_import_attempts=0,network_attempts=0)
SOURCE=dict(bytes=11133315,sha256="8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d")
NATIVE=dict(bytes=12541952,sha256="feed4de3dc2072c1a2b739df7e6eba9a6a244ced5b608f971186a54768fe3819")
OUTER=dict(bytes=95679,sha256="6684779c65812e08f74291c699a9205f59bb8bc49aff7bd6580c9b4c814e9b8c")
NR=dict(bytes=23526589,sha256="9da33f1ec384af8b20aaba68dbbea57a2823917a4a142658f1068f25ed974ee3")
PR=dict(bytes=23526606,sha256="9f1996d4dd21bec3928440191ff8aae7600c126b4ec069d19581b81b5069f222")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def stable(path):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve()==path and not path.is_symlink() and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"ordinary complete file "+str(path))
 raw=path.read_bytes();b=path.lstat()
 need(len(raw)==a.st_size and all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable full read "+str(path))
 return raw
def bind(path,wanted):
 path=Path(path).absolute();raw=stable(path)
 need(pin(raw)==wanted,"entire frozen bytes "+str(path))
 need(str(path) not in BOUND or BOUND[str(path)]==wanted,"immutable input identity")
 BOUND[str(path)]=wanted;return raw
def unique(pairs):
 result={}
 for key,value in pairs:
  need(key not in result,"duplicate JSON member "+key);result[key]=value
 return result
def constant(value):
 raise ValueError("non-finite JSON constant "+value)
def parse(raw):
 return json.loads(raw,parse_int=int,parse_float=decimal.Decimal,parse_constant=constant,object_pairs_hook=unique)
def save(path,raw,mode=None):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
 if mode is not None:os.chmod(path,mode)
 need(stable(path)==raw,"whole materialized output reread "+str(path))
 if mode is not None:need(stat.S_IMODE(path.stat().st_mode)==mode,"original file mode")
def save_json(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 save(path,raw);return pin(raw)
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp","os.fork","os.forkpty","pty.spawn") or event.startswith("os.exec"):
  AUDIT["process_attempts"]+=1;raise RuntimeError("archive reader forbids processes")
 if event=="import" and args and (str(args[0])=="torch" or str(args[0]).startswith("torch.")):
  AUDIT["torch_import_attempts"]+=1;raise RuntimeError("archive reader forbids Torch")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("archive reader forbids network")
def chunk_payload(raw):
 q=parse(raw)
 if "data_base64" in q:
  need(set(q)=={"chunk_sha256","data_base64","eof","next_offset","offset","path","size","version"},"complete original unwrapped chunk")
  return q
 need(set(q)=={"content","structuredContent","isError"} and q["isError"] is False and q["structuredContent"] is None,"complete original tool envelope")
 need(len(q["content"])==1 and set(q["content"][0])=={"type","text"} and q["content"][0]["type"]=="text","one original full text chunk")
 return chunk_payload(q["content"][0]["text"])
def archive_bytes(root,spec):
 offset=0;parts=[]
 for row in spec["chunks"]:
  q=chunk_payload(bind(root/row["name"],row["pin"]))
  part=base64.b64decode(q["data_base64"],validate=True)
  need(q["path"]==spec["path"] and q["version"]==spec["version"] and q["size"]==spec["gzip"]["bytes"] and q["offset"]==offset and q["next_offset"]==offset+len(part),"entire immutable chunk position")
  need(0<len(part)<=65536 and hashlib.sha256(part).hexdigest()==q["chunk_sha256"] and q["eof"] is (q["next_offset"]==q["size"]),"entire original chunk bytes and EOF")
  if spec["kind"]=="tar":need(len(part)==min(65536,q["size"]-offset),"original complete tar chunk width")
  offset=q["next_offset"];parts.append(part)
 compressed=b"".join(parts);need(offset==spec["gzip"]["bytes"] and pin(compressed)==spec["gzip"],"complete gzip identity")
 z=zlib.decompressobj(31);raw=z.decompress(compressed,spec["raw_limit"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and z.flush()==b"" and len(raw)<=spec["raw_limit"],"complete gzip CRC exact EOF and size bound")
 if "raw" in spec:need(pin(raw)==spec["raw"],"entire original decompressed file")
 return compressed,raw
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete archive verifier")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--config",type=Path,required=True);p.add_argument("--config-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 c_raw=stable(a.config.absolute());need(hashlib.sha256(c_raw).hexdigest()==a.config_sha256,"whole frozen configuration")
 c=parse(c_raw);bind(a.config,pin(c_raw));bind(Path(__file__).resolve(),c["reader"]);sys.addaudithook(audit)
 root=Path(c["input_root"]);out=a.output.absolute();need(root.is_absolute() and root.resolve()==root,"fixed whole input root");out.mkdir(parents=True,exist_ok=False)
 mg,m_raw=archive_bytes(root,c["manifest"]);manifest=parse(m_raw)
 need(manifest["source"]==SOURCE and manifest["native"]==NATIVE and manifest["outer_report"]==OUTER and manifest["all_inputs_reread_unchanged"] is True,"original complete source/image/outer identity")
 need((manifest["artifact_files"],manifest["artifact_bytes"],manifest["unique_owner_files"],manifest["logical_owner_bytes"])==(3288,108697571,849,554150736),"complete original artifact and Owner population")
 need(len(manifest["files"])==3288 and len(manifest["owners"])==849 and len(manifest["individual_reports"])==72,"complete original manifest tables")
 save(out/"manifest.json",m_raw);save(out/"manifest.json.gz",mg)
 gz,tar_raw=archive_bytes(root,c["archive"]);save(out/"complete-runtime.tar.gz",gz)
 got={};owners={};actual=out/"artifacts"
 with tarfile.open(fileobj=io.BytesIO(tar_raw),mode="r:") as tar:
  for member in tar:
   name=member.name;pp=PurePosixPath(name)
   need(member.isfile() and not member.linkname and not pp.is_absolute() and ".." not in pp.parts and str(pp)==name and name not in got and name in manifest["files"],"ordinary unique bounded original archive member")
   expected=manifest["files"][name]
   need(member.size==expected["bytes"] and member.size<=64*1024**2 and member.mode==expected["mode"] and member.uid==member.gid==member.mtime==0 and member.uname==member.gname=="","whole original tar metadata")
   stream=tar.extractfile(member);need(stream is not None,"complete original regular member");raw=stream.read(member.size+1)
   need(pin(raw)=={k:expected[k] for k in ("bytes","sha256")},"every original complete artifact byte")
   save(actual/name,raw,expected["mode"]);got[name]=dict(**pin(raw),mode=member.mode)
   if name in manifest["owners"]:
    need(name.endswith(".owner.xz"),"original full Owner archive name")
    d=lzma.LZMADecompressor();owner=d.decompress(raw,max_length=16*1024**2+1)
    need(d.eof and not d.unused_data and len(owner)<=16*1024**2 and pin(owner)==manifest["owners"][name] and pp.name[:-len(".owner.xz")]==hashlib.sha256(owner).hexdigest(),"entire original Owner decompression bytes CRC EOF and filename")
    owners[name]=pin(owner)
  tail=tar_raw[tar.offset:]
  need(len(tail)>=1024 and not any(tail),"only complete original tar EOF zero padding")
 need(got==manifest["files"] and owners==manifest["owners"] and sum(r["bytes"] for r in got.values())==108697571 and sum(r["bytes"] for r in owners.values())==554150736,"entire original file and Owner populations exactly equal")
 outer_raw=stable(actual/"report.json");need(pin(outer_raw)==OUTER,"entire original terminal outer report")
 outer=parse(outer_raw);need(outer["status"]=="PASS_ALL36_ACTUAL_SUBTRACTION_AND_FULL_ORIGINAL_RAW_REPLAY" and outer["source"]==SOURCE and outer["native"]==NATIVE and outer["all72_individual_case_reports_reread"],"same original completed execution")
 need((outer["cases"],outer["events"],outer["backwards"],outer["frames"],outer["owner_reads"])==(36,114,108,6987,19275),"complete original runtime population")
 n_raw=stable(actual/"native36/execution/report.json");p_raw=stable(actual/"pure36/execution/report.json");need(pin(n_raw)==NR and pin(p_raw)==PR,"entire original actual and pure reports")
 n=parse(n_raw);p=parse(p_raw);need(n["results"]==p["results"] and n["failed_cases"]==p["failed_cases"]==0,"all original numerical and metadata results equal")
 cases={}
 for phase,report in (("native36",n),("pure36",p)):
  need(len(report["results"])==report["cases"]==report["sessions"]==36,"whole original case population")
  for i,row in enumerate(report["results"]):
   name=phase+"/execution/result-%03d.json"%i;raw=stable(actual/name)
   need(pin(raw)==manifest["individual_reports"][name] and parse(raw)==row,"whole original individual case equals aggregate")
   cases[name]=pin(raw)
 for name,wanted in got.items():
  path=actual/name;need(dict(**pin(stable(path)),mode=stat.S_IMODE(path.stat().st_mode))==wanted,"every restored original file fully reread")
 need(sorted(x.relative_to(actual).as_posix() for x in actual.rglob("*") if x.is_file() or x.is_symlink())==sorted(got),"no restored artifact missing or added")
 for path,wanted in BOUND.items():need(pin(stable(path))==wanted,"every complete immutable input reread")
 need(AUDIT==dict(process_attempts=0,torch_import_attempts=0,network_attempts=0),"no runtime reference or network execution")
 result=dict(schema="heptatorch.sub36.complete-byte-archive-readback.r153.v2",status="PASS_ALL108_CHUNKS_ALL3288_ORIGINAL_FILES_ALL849_COMPLETE_OWNERS_AND_ALL72_INDIVIDUAL_REPORTS",
  original_job="1a288cd461b-774e-50a5",original_transport_job="1a288d55ee3-774e-5103",source=SOURCE,native=NATIVE,outer=OUTER,original_native_report=NR,original_pure_report=PR,
  complete_archive=pin(gz),complete_tar=pin(tar_raw),complete_manifest=pin(m_raw),files=got,owners=owners,individual_reports=cases,
  artifact_files=len(got),artifact_bytes=108697571,unique_owner_files=len(owners),logical_owner_bytes=554150736,all_original_modes_restored=True,
  native_cases=36,pure_cases=36,events=114,backwards=108,frames=6987,owner_reads=19275,all_results_equal=True,all72_individuals_equal_aggregates=True,
  all_complete_input_and_output_bytes_reread=True,inputs=BOUND,audit=AUDIT,artifacts_root=str(actual),native_executed=False,Torch_executed=False,
  private_environment_rescanned=False,whole_owner_bytes_verified=True,independent_semantic_owner_decoder_not_replaced=True,full_pytorch_rewrite_complete=False,
  scope="Complete original 8773/feed sub36 actual and Replay bytes only. No other image or population qualification is transferred.")
 save_json(out/"report.json",result)
 print(json.dumps({k:result[k] for k in ("status","artifact_files","artifact_bytes","unique_owner_files","logical_owner_bytes","frames","owner_reads","audit")}),flush=True)
if __name__=="__main__":main()
