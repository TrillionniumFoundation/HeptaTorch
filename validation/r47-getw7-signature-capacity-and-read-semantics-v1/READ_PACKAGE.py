"""Read the complete archived source inverses and original bounded model records.
No semantic model, compiler, linker, native process, or Torch is executed.
"""
import argparse,pathlib,json,hashlib,base64,zlib,types,os,stat,time,resource,signal
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(60)
P=pathlib.Path
MANIFEST_PIN={"bytes":6113,"sha256":"8f377b4718d4bb379bbdef8cb9a9ca58ab2cf4f23d2d27719ea81a50041a78f5"}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k]for k in("bytes","sha256")}
def read(p,expected=None):
 need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"regular absolute package path")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single regular file");raw=f.read();b=os.fstat(f.fileno())
 fields=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
 need(all(getattr(a,k)==getattr(b,k)==getattr(p.stat(),k)for k in fields),"stable input read")
 if expected is not None:need(pin(raw)==ident(expected),"complete package input pin "+str(p))
 return raw
def decode(raw,compressed,decoded):
 need(raw.endswith(b"\n")and b"\n"not in raw[:-1],"one canonical base64 line")
 z=base64.b64decode(raw[:-1],validate=True);need(base64.b64encode(z)+b"\n"==raw and pin(z)==ident(compressed),"complete compressed bytes")
 d=zlib.decompressobj();out=d.decompress(z,decoded["bytes"]+1);out+=d.flush()
 need(len(out)==decoded["bytes"]and d.eof and not d.unused_data and not d.unconsumed_tail and pin(out)==ident(decoded),"one complete bounded zlib stream")
 return out
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--root",default=str(P(__file__).absolute().parent));ap.add_argument("--report",required=False);a=ap.parse_args();root=P(a.root).absolute();start=time.monotonic()
 manifest=json.loads(read(root/"INPUT_MANIFEST.json",MANIFEST_PIN));need(manifest["schema"]=="r47.getw7.package-original-inputs.v1"and len(manifest["files"])==37,"complete frozen 37 original inputs")
 raw={};seen=set()
 for e in manifest["files"]:
  p=pathlib.PurePosixPath(e["path"]);need(str(p)==e["path"]and not p.is_absolute()and ".."not in p.parts and "\\"not in e["path"]and str(p)not in seen,"unique relative input")
  seen.add(str(p));raw[str(p)]=read(root/p,e)
 inv=json.loads(raw["COMPLETE_CENSUS_CONTROL_INVERSE.json"])
 need(inv["whole_before"].encode()==raw["census-v1/CENSUS.py"]and inv["whole_after"].encode()==raw["census-v2/CENSUS.py"]and pin(raw["census-v1/CENSUS.py"])==inv["before"]and pin(raw["census-v2/CENSUS.py"])==inv["after"],"complete census control endpoints")
 M=types.ModuleType("_original_getw7_builder");M.__file__=str(root/"ORIGINAL_BUILDER.py");exec(compile(raw["ORIGINAL_BUILDER.py"],M.__file__,"exec"),M.__dict__)
 I=json.loads(raw["PARENT_SOURCE_INDEX.json"]);need(M.LIMITS==I["limits"]and len(M.LIMITS)==14 and M.LIMITS["functions"]==256,"original fourteen limits")
 counts={}
 for prefix,number in(("census-v1",2),("census-v2",7)):
  S=json.loads(raw[prefix+"/SPEC.json"]);R=json.loads(raw[prefix+"/REPORT.json"]);proof=R["proof"]
  need(S["parent_source_index"]==pin(raw["PARENT_SOURCE_INDEX.json"])and S["original_limits"]==I["limits"],"exact source-only parent")
  need(pin(raw[prefix+"/COMPLETE_OWNER_INVERSE.json.zlib.b64"])==ident(proof["transport"]),"full inverse transport")
  owners=json.loads(decode(raw[prefix+"/COMPLETE_OWNER_INVERSE.json.zlib.b64"],proof["compressed"],proof["decoded"]))["owners"]
  need(len(S["functions"])==len(owners)==number and set(owners)=={v["owner"]for v in S["functions"].values()},"all complete changed owners")
  for name,e in S["functions"].items():
   owner=owners[e["owner"]];before=owner["before"]["whole_utf8"].encode();after=owner["after"]["whole_utf8"].encode()
   need(pin(before)==e["before_owner"]==ident(owner["before"])==ident(I["source82"][owner["member"]])and pin(after)==e["after_owner"]==ident(owner["after"]),"whole unit endpoints")
   old=e["before"]["whole_utf8"].encode();new=e["after"]["whole_utf8"].encode();need(pin(old)==ident(e["before"])and pin(new)==ident(e["after"])and before.count(old)==1,"complete function endpoints")
   forward=before.replace(old,new,1)
   if e["removed_import"]is not None:
    oldimp=e["removed_import"]["whole_utf8"].encode();newimp=e["added_import"]["whole_utf8"].encode();need(forward.count(oldimp)==1,"unique import");forward=forward.replace(oldimp,newimp,1)
   need(forward==after,"whole unit forward")
   back=after
   if e["removed_import"]is not None:back=back.replace(newimp,oldimp,1)
   need(back.replace(new,old,1)==before,"whole unit inverse")
   oldp=M.parse_source(before,unit=True);newp=M.parse_source(after,unit=True)
   need(len(oldp["signatures"])==len(newp["signatures"])==256 and oldp["exports"]==newp["exports"]and set(oldp["definitions"])==set(newp["definitions"]),"exact original signature limit and exports")
   need(all(newp["definitions"][n]==(new if n==name else v)for n,v in oldp["definitions"].items()),"all other complete function bytes preserved")
  counts[prefix]=number
 AR=json.loads(raw["controls-archive/REPORT.json"]);entry=AR["files"]["COMPLETE_CONTROLS.json"];transport=raw["controls-archive/COMPLETE_CONTROLS.json.zlib.b64"]
 need(pin(transport)==ident(entry["transport"]),"whole controls transport")
 controls_raw=decode(transport,entry["compressed"],entry["original"]);MR=json.loads(raw["model/REPORT.json"]);controls=json.loads(controls_raw)
 need(MR["status"]=="PASS_SEVEN_FULL_BODY_READ_MODELS"and MR["total_controls"]==1302 and MR["mutation_controls"]==8 and pin(controls_raw)==ident(MR["controls"]),"exact successful actual finite model record")
 rows=controls["controls"];need(len(rows)==1302 and len(controls["mutation_controls"])==8 and all(e["detected"]is True for e in controls["mutation_controls"]),"all original controls and mutants")
 functions=json.loads(raw["census-v2/SPEC.json"])["functions"];populations={n:set()for n in functions}
 for r in rows:
  name=r["function"];need(name in functions,"exact modeled function");key=(r["live_slots_decimal"],r["pointer_decimal"]);need(key not in populations[name],"unique actual model control");populations[name].add(key)
  need(r["reads"]==len(r["byte_read_addresses"])and r["candidate_steps"]==r["baseline_steps"]+1,"full observed read count and explicit block cost")
  expected=dict(r["baseline_calls"]);callee="getw"if functions[name]["kind"]=="canonical_getw_forwarder"else"so_uget";expected[callee]=expected.get(callee,0)+1
  need(r["candidate_calls"]==expected,"explicit complete call accounting")
 need(all(len(s)==186 for s in populations.values())and all(s==next(iter(populations.values()))for s in populations.values()),"same full186 population for all seven functions")
 for prefix,controller in(("census-v1","CENSUS.py"),("census-v2","CENSUS.py"),("model","MODEL.py"),("controls-archive","ARCHIVE.py")):
  q=json.loads(raw[prefix+"/process/request.json"]);s=json.loads(raw[prefix+"/process/started.json"]);x=json.loads(raw[prefix+"/process/exit.json"]);out=raw[prefix+"/process/output.log"]
  need(q["executable"]=="/usr/bin/python3"and q["args"]==["-I","-S","-B","-c",raw[prefix+"/"+controller].decode(),raw[prefix+"/INPUTS.json"].decode(),raw[prefix+"/"+controller].decode()],"complete original executed arguments")
  need(x["exit_code"]==0 and x["output_complete"]is True and x["capture_error"]is None and x["pid"]==s["pid"]and x["owner_pid"]==s["owner_pid"]and x["boot"]==s["boot"]and x["bytes_seen"]==x["bytes_stored"]==len(out),"complete original process lineage")
  handoff=json.loads(out);need(ident(handoff["report"])==pin(raw[prefix+"/REPORT.json"]),"original output binds exact report")
 result=dict(schema="r47.getw7.offline-complete-record-reader.v1",status="PASS_COMPLETE_ORIGINAL_GETW7_RECORDS",original_files=37,complete_owner_inverses=counts,full_model_controls=1302,mutation_controls=8,original_process_lineages=4,models_reexecuted=False,compiler_executed=False,native_executed=False,new_machine_or_stack_qualification=False,elapsed_seconds=time.monotonic()-start)
 out=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
 if a.report:
  path=P(a.report);need(not path.exists(),"new reader receipt")
  with path.open("xb")as f:f.write(out);f.flush();os.fsync(f.fileno())
  need(path.read_bytes()==out,"whole reader receipt")
 print(out.decode(),end="",flush=True)
if __name__=="__main__":main()
