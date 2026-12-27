"""Apply the single scan no-grad HIA delta to exact2604 and verify recorded evidence."""
import argparse,hashlib,json,lzma,os,pathlib,stat,struct,sys,types,zlib,base64
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def rel(s):
 p=pathlib.PurePosixPath(s);need(not p.is_absolute()and ".."not in p.parts and str(p)==s,"safe normalized path");return p
def file_read(p):
 p=pathlib.Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"no symbolic links")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 need(stat.S_ISREG(a.st_mode)and all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"complete stable file")
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(file_read(p)==b,"whole output readback")
def loadmod(raw,name,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def main(argv=None):
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--base-assembly",type=pathlib.Path,required=True);p.add_argument("--output",type=pathlib.Path,required=True);args=p.parse_args(argv)
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"use python -I -S -B")
 here=pathlib.Path(__file__).resolve().parent;L=json.loads(file_read(here/"LOCK.json"));manifest_raw=file_read(here/"PACKAGE_MANIFEST.json");need(pin(manifest_raw)==L["manifest"],"exact package manifest")
 M=json.loads(manifest_raw);need(M["schema"]=="heptatorch.scan-nograd.package-manifest.v1","package schema")
 expected=set(M["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"}
 need({str(x.relative_to(here))for x in here.rglob("*")if x.is_file()}==expected,"complete declared physical package")
 for name,e in M["files"].items():need(pin(file_read(here/rel(name)))==e,"complete package member "+name)
 delta=json.loads(file_read(here/"SOURCE_DELTA.json"));index=json.loads(file_read(here/"records"/"INDEX.json"))
 need(index["schema"]=="heptatorch.exact-record-reader.v2","record reader schema")
 base=args.base_assembly.resolve(strict=True);out=args.output.resolve();need(not out.exists()and not any(x.is_symlink()for x in(out,*out.parents)),"new output only")
 groups={"source82":"source82","client14":"client14","canonical_client14":"canonical-client14"}
 old={}
 for group,directory in groups.items():
  root=base/directory;need(root.is_dir(),"complete base group "+group)
  need({str(x.relative_to(root))for x in root.rglob("*")if x.is_file()}==set(delta["before"][group]),"exact base member set")
  old[group]={}
  for name,e in delta["before"][group].items():
   raw=file_read(root/rel(name));need(pin(raw)==e,"exact2604 base "+name);old[group][name]=raw
 need([len(old[g])for g in groups]==[82,14,14],"complete original 82 plus both14")
 T=loadmod(file_read(here/"TRANSFORM.py"),"fixed_scan_transform",here/"TRANSFORM.py");V=loadmod(file_read(here/"INDEPENDENT_VERIFIER.py"),"fixed_scan_verifier",here/"INDEPENDENT_VERIFIER.py")
 spec=delta["function"];b=spec["whole_before"].encode();a=spec["whole_after"].encode();need(T.transform(b,spec)==a and T.inverse(a,spec)==b,"whole function forward/inverse");V.verify(b,a,spec)
 source=dict(old["source82"]);runtime="tools/current_runtime/source/runtime.hepta";manifest="tools/current_runtime/source/manifest.json";owner=spec["owner"]
 for name in(runtime,owner):
  need(source[name].count(b)==1,"unique original complete function");source[name]=source[name].replace(b,a,1)
  need(source[name].count(a)==1 and source[name].replace(a,b,1)==old["source82"][name],"complete exact inverse")
 mi=delta["manifest"];need(old["source82"][manifest].decode()==mi["whole_before"],"complete original manifest")
 source[manifest]=mi["whole_after"].encode()
 new={**old,"source82":source}
 for group in groups:
  need(new[group].keys()==delta["after"][group].keys(),"complete candidate members")
  for name,raw in new[group].items():need(pin(raw)==delta["after"][group][name],"exact candidate member "+name)
 need(sorted(n for n in source if source[n]!=old["source82"][n])==delta["changed_source_files"],"one owner/runtime/manifest only")
 out.mkdir(parents=True)
 for group,directory in groups.items():
  for name,raw in new[group].items():put(out/directory/rel(name),raw)
 builder_path=out/"source82"/"tools/current_runtime/build.py";B=loadmod(file_read(builder_path),"unchanged_typed_builder",builder_path)
 def bind(path,digest):
  raw=file_read(path);need(hashlib.sha256(raw).hexdigest()==digest,"fixed typed source binding");return raw
 _,_,checked=B.check_sources(json.loads(source[manifest]),out/"source82"/"tools/current_runtime/source",bind)
 need(B.LIMITS==delta["limits"]and len(B.LIMITS)==14 and checked["units_planned"]==64 and checked["functions"]==4431,"original64 ABI/DAG and all14limits")
 before_parsed=B.parse_source(old["source82"][runtime]);after_parsed=B.parse_source(source[runtime])
 need(before_parsed["signatures"]==after_parsed["signatures"]and len(after_parsed["definitions"])==4431,"all function ABI")
 need([n for n in after_parsed["definitions"]if after_parsed["definitions"][n]!=before_parsed["definitions"][n]]==[spec["function"]],"other4430 functions exact")
 for field in("imports","exports","signatures"):need(B.parse_source(old["source82"][owner],unit=True)[field]==B.parse_source(source[owner],unit=True)[field],"owner ABI "+field)
 archive=json.loads(file_read(here/"records"/"ARCHIVE.json"));parts=[]
 for part in archive["parts"]:
  rawpart=file_read(here/rel(part["path"]));need(pin(rawpart)=={k:part[k]for k in("bytes","sha256")},"solid archive fragment");parts.append(rawpart)
 compressed=base64.b64decode(b"".join(parts),validate=True);need(pin(compressed)==archive["compressed"],"whole solid XZ stream")
 dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=268435456);pool=dec.decompress(compressed,max_length=archive["decompressed"]["bytes"]+1)
 need(dec.eof and not dec.unused_data and pin(pool)==archive["decompressed"],"complete solid archive inverse")
 magic=b"HEPTASCAN_RECORDS_V2\0";need(pool.startswith(magic),"solid archive magic");cursor=len(magic)
 for digest,ob in sorted(archive["objects"].items(),key=lambda kv:kv[1]["offset"]):
  need(pool[cursor:cursor+32].hex()==digest and struct.unpack_from("<Q",pool,cursor+32)[0]==ob["bytes"] and cursor+40==ob["offset"],"complete ordered archive extent")
  value=pool[ob["offset"]:ob["offset"]+ob["bytes"]];need(pin(value)=={"bytes":ob["bytes"],"sha256":digest},"complete archived object")
  cursor=ob["offset"]+ob["bytes"]
 need(cursor==len(pool),"no unbound archive tail")
 def solid(e):
  ob=archive["objects"].get(e["sha256"]);need(ob is not None and ob["bytes"]==e["bytes"],"exact solid object binding")
  raw=pool[ob["offset"]:ob["offset"]+ob["bytes"]];need(pin(raw)=={k:e[k]for k in("bytes","sha256")},"whole restored original record");return raw
 format_inverse=json.loads(file_read(here/"FORMAT_DERIVATION.json"));historical={k:json.loads(solid(e))for k,e in format_inverse["historical_metadata"].items()}
 oi=historical["record_index"];need(set(oi["records"])==set(index["records"]) and len(index["records"])==format_inverse["logical_records"],"all original logical paths retained")
 needed={e["sha256"]for e in format_inverse["historical_metadata"].values()}
 for path,row in index["records"].items():
  prev=oi["records"][path];need(row["original"]==prev["original"] and row["storage"]=={"kind":"solid-xz","sha256":row["original"]["sha256"]},"explicit complete storage mapping inverse")
  value=solid(row["original"]);needed.add(row["original"]["sha256"]);st=prev["storage"]
  if st["kind"]in("base","after"):
   table=old if st["kind"]=="base"else new;need(value==table[st["group"]][st["relative"]],"original base/after alias byte identity")
  else:
   need(st["kind"]=="zlib-base64"and oi["objects"][st["sha256"]]["logical"]==pin(value),"original compressed logical identity")
 need(needed==set(archive["objects"]),"exact complete archive membership")
 old_pf=historical["package_files"];old_manifest=historical["manifest"];old_lock=historical["lock"]
 need(old_pf["file_count"]==format_inverse["original_physical_files"] and old_pf["total_bytes"]==format_inverse["original_physical_bytes"],"original frozen physical counts")
 need(pin(solid(format_inverse["historical_metadata"]["manifest"]))==old_lock["manifest"],"historical package manifest and lock")
 need({x["repository_path"].removeprefix(old_pf["namespace"]+"/")for x in old_pf["files"]}==set(old_manifest["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"historical complete physical member set")
 ri=json.loads(file_read(here/"COMPLETE_READER_FORWARD_INVERSE.json"));text=ri["whole_before"]
 need(pin(text.encode())==ri["before"],"original reader identity")
 for edit in ri["edits"]:
  need(text.count(edit["before"])==1,"reader forward occurrence");text=text.replace(edit["before"],edit["after"],1)
 need(text==ri["whole_after"] and text.encode()==file_read(here/"apply.py")and pin(text.encode())==ri["after"],"complete actual reader forward")
 for edit in reversed(ri["edits"]):
  need(text.count(edit["after"])==1,"reader reverse occurrence");text=text.replace(edit["after"],edit["before"],1)
 need(text==ri["whole_before"],"complete original reader inverse")
 def recorded(e):
  row=index["records"].get(e["path"]);need(row is not None and row["original"]==e,"exact explicit record mapping")
  need(row["storage"]=={"kind":"solid-xz","sha256":e["sha256"]},"exact single solid source")
  return solid(e)
 for row in index["records"].values():recorded(row["original"])
 verification=json.loads(file_read(here/"records"/"VERIFICATION.json"))
 verifier=loadmod(file_read(here/"verify_records.py"),"fixed_record_verifier",here/"verify_records.py")
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("portable source and record replay executes no native/Torch/build")
 sys.addaudithook(audit)
 verified=verifier.verify(recorded,verification)
 original_report=recorded(delta["actual_collection_report"]);need(enc(verified)==original_report,"exact actual finite report replay")
 for e in delta["control_inverses"]:
  inv=json.loads(recorded(e))
  if "edits"in inv:
   forward=inv["whole_before"]
   for edit in inv["edits"]:
    need(forward.count(edit["before"])==edit.get("occurrences",1),"control forward occurrence")
    forward=forward.replace(edit["before"],edit["after"])
   need(forward==inv["whole_after"],"complete cold controller forward")
   for edit in reversed(inv["edits"]):
    need(forward.count(edit["after"])==edit.get("occurrences",1),"control reverse occurrence")
    forward=forward.replace(edit["after"],edit["before"])
   need(forward==inv["whole_before"],"complete cold controller inverse")
  elif "request"in inv and "launch"in inv:
   for field in("request","launch"):
    part=inv[field];before=json.loads(part["whole_before"]);after=json.loads(part["whole_after"])
    def change(value,edits,reverse=False):
     x=json.loads(json.dumps(value))
     for edit in(reversed(edits)if reverse else edits):
      here=x
      for component in edit["path"][:-1]:here=here[component]
      old=edit["after"]if reverse else edit["before"];newvalue=edit["before"]if reverse else edit["after"]
      need(here[edit["path"][-1]]==old,"control JSON old value");here[edit["path"][-1]]=newvalue
     return x
    need(change(before,part["changes"])==after and change(after,part["changes"],True)==before,"entire request/launch inverse")
   need(inv["controller"]["before"]==inv["controller"]["after"]and inv["controller"]["whole_before"]==inv["controller"]["whole_after"],"original finite test controller unchanged")
  else:
   need(pin(inv["whole_before"].encode())=={k:inv["before"][k]for k in("bytes","sha256")}and pin(inv["whole_after"].encode())=={k:inv["after"][k]for k in("bytes","sha256")},"explicit complete static context endpoints")
   n=inv["preserved_prefix_bytes"];need(inv["whole_before"][:n]==inv["whole_after"][:n],"static original input reader")
 for group,directory in groups.items():
  for name,raw in new[group].items():
   need(file_read(out/directory/rel(name))==raw and file_read(base/directory/rel(name))==old[group][name],"complete final output and unchanged base")
 put(out/"ASSEMBLED_FILES.json",enc({g:{n:pin(b)for n,b in new[g].items()}for g in groups}))
 report={"status":"PASS_STATIC_APPLY_AND_RECORDED_FINITE_EVIDENCE","base_native":delta["base_native"],"candidate_native":delta["candidate_native"],"counts":delta["counts"],"source_files":82,"canonical_client_files":14,"matching_client_files":14,"changed_source_files":delta["changed_source_files"],"changed_functions":[spec["function"]],"unchanged_clients":28,"original14limits":delta["limits"],"recorded_evidence":verified,"complete_logical_records":len(index["records"]),"compiler_executed":False,"native_executed":False,"Torch_executed":False,"full_SOURCE":None,"full_3918":None,"full_PyTorch_qualification":False}
 raw=enc(report);put(out/"REPORT.json",raw)
 print(json.dumps({"status":report["status"],"report":{"path":str(out/"REPORT.json"),**pin(raw)},"source_files":82,"client_files":28,"recorded_baseline_failures_each":4,"recorded_candidate_passes_each":32}),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
