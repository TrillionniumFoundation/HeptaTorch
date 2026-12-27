"""Materialize the complete frozen HIA source and verify its original 64-unit contract."""
import argparse,base64,hashlib,json,lzma,os,pathlib,re,stat,struct,sys,types
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 p=pathlib.Path(p);need(not any(x.is_symlink()for x in(p,*p.parents)),"symbolic link")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link file");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable file")
 return b
def relative(n):
 p=pathlib.PurePosixPath(n);need(n and str(p)==n and not p.is_absolute()and ".."not in p.parts,"normalized relative path");return p
def dump(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete output readback")
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=pathlib.Path,required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"use python3 -I -S -B")
 here=pathlib.Path(__file__).resolve().parent;lock=json.loads(read(here/"LOCK.json"));mb=read(here/"PACKAGE_MANIFEST.json")
 need(pin(mb)==lock["manifest"],"manifest identity");manifest=json.loads(mb)
 need(manifest["schema"]=="heptatorch.cast-graph-source.package.v1","package schema")
 need({str(p.relative_to(here))for p in here.rglob("*")if p.is_file()}==set(manifest["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"complete package membership")
 for n,e in manifest["files"].items():need(pin(read(here/relative(n)))==e,"whole package file "+n)
 spec=json.loads(read(here/"SOURCE_INDEX.json"));archive=json.loads(read(here/"ARCHIVE.json"));parts=[]
 for e in archive["parts"]:
  b=read(here/relative(e["path"]));need(pin(b)=={k:e[k]for k in("bytes","sha256")},"archive part identity");parts.append(b)
 compressed=base64.b64decode(b"".join(parts),validate=True);need(pin(compressed)==archive["compressed"],"whole compressed stream")
 dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=268435456);pool=dec.decompress(compressed,max_length=archive["decompressed"]["bytes"]+1)
 need(dec.eof and not dec.unused_data and pin(pool)==archive["decompressed"],"whole decoded archive")
 magic=b"HEPTATORCH_CAST_GRAPH_SOURCE_V1\0";need(pool.startswith(magic),"archive schema");cursor=len(magic);members={}
 for name,e in sorted(spec["members"].items()):
  need(cursor+44<=len(pool),"complete record header");nl,sz=struct.unpack_from("<IQ",pool,cursor);digest=pool[cursor+12:cursor+44].hex();cursor+=44
  rawname=pool[cursor:cursor+nl];cursor+=nl;body=pool[cursor:cursor+sz];cursor+=sz
  need(rawname.decode()==name and digest==e["sha256"]and sz==e["bytes"]and pin(body)==e,"whole ordered member "+name);relative(name);members[name]=body
 need(cursor==len(pool),"no unbound archive tail")
 need(sum(n.startswith("source82/")for n in members)==82 and sum(n.startswith("client14/")for n in members)==14 and sum(n.startswith("canonical-client14/")for n in members)==14,"complete82 and both14")
 out=a.output.absolute();need(not out.exists()and not any(x.is_symlink()for x in(out,*out.parents)),"fresh output without symbolic links")
 out.mkdir(parents=True)
 for n,b in members.items():dump(out/relative(n),b)
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("source materialization never executes native, compiler, or Torch")
 sys.addaudithook(audit)
 root=out/"source82"/"tools/current_runtime/source";bp=out/"source82"/"tools/current_runtime/build.py";builder=types.ModuleType("frozen_cast_graph_builder");builder.__file__=str(bp);sys.modules[builder.__name__]=builder
 need(pin(read(bp))==spec["builder"],"frozen original builder");exec(compile(read(bp),str(bp),"exec"),builder.__dict__)
 def bind(path,digest):
  b=read(path);need(pin(b)["sha256"]==digest,"complete typed source binding");return b
 raw,units,checked=builder.check_sources(json.loads(read(root/"manifest.json")),root,bind)
 need(builder.LIMITS==spec["limits"]and len(builder.LIMITS)==14 and len(units)==64,"original64 and all14 limits")
 need(all(checked[k]==spec["counts"][k]for k in("functions","blocks","instructions")),"complete runtime counts")
 external=sum(sum(x.decode()not in u["definitions"]for x in re.findall(rb'"function"\s*:\s*"([^"]+)"',b))for _,b,u in units)
 need(external==spec["counts"]["external_calls"],"complete external call count")
 base=builder.parse_source(read(out/"evidence"/"v5_runtime.hepta"));candidate=builder.parse_source(raw);delta=json.loads(read(out/"evidence"/"FUNCTION_CHANGES.json"))
 need(set(candidate["definitions"])-set(base["definitions"])==set(delta["added"])and set(base["definitions"])<=set(candidate["definitions"]),"exact new helper membership")
 need({n for n in base["definitions"]if base["definitions"][n]!=candidate["definitions"][n]}==set(delta["changed"]),"complete changed-body membership")
 need(len(delta["changed"])==17 and len(delta["added"])==3,"seventeen changed and three added functions")
 for n,e in delta["changed"].items():
  need(base["definitions"][n]==e["before_utf8"].encode()and candidate["definitions"][n]==e["after_utf8"].encode(),"whole function endpoints "+n)
  need(read(here/"functions"/"before"/(n+".hepta"))==base["definitions"][n]and read(here/"functions"/"after"/(n+".hepta"))==candidate["definitions"][n],"review files equal actual runtime")
 for n,e in delta["added"].items():need(candidate["definitions"][n]==e["after_utf8"].encode()==read(here/"functions"/"after"/(n+".hepta")),"whole helper "+n)
 for n in base["signatures"]:need(base["signatures"][n]==candidate["signatures"][n],"original runtime ABI")
 graph=json.loads(read(out/"evidence"/"GRAPH_REQUEST.json"));cp=graph["client_patch"];client=read(out/"client14"/relative(cp["relative_path"]))
 need(client==cp["after_utf8"].encode()and pin(client)==cp["after"],"whole matching client")
 inverse=client
 for e in reversed(graph["client_fragments"]):
  a=e["after"].encode();b=e["before"].encode();need(inverse.count(a)==1,"exact client fragment inverse");inverse=inverse.replace(a,b,1)
 need(inverse==cp["before_utf8"].encode()and pin(inverse)==cp["before"]and len(graph["client_fragments"])==7,"all seven client transport fragments")
 import ast
 for group in("client14","canonical_client14"):
  directory="client14"if group=="client14"else"canonical-client14"
  need(len(spec["clients"][group])==14,"complete client population")
  for n,e in spec["clients"][group].items():
   b=read(out/directory/relative(n));ast.parse(b,n);need(pin(b)==e,"whole client identity")
   if group!="client14"or n!=cp["relative_path"]:need(e==spec["v5_clients"][group][n],"other27 clients unchanged")
 R=json.loads(read(out/"evidence"/"COLD_REPORT.json"));J=json.loads(read(out/"evidence"/"ORIGINAL65.json"));sx={n:read(out/"evidence"/"cold"/n)for n in("exit.json","exit.witness.json","request.json","stdin.bin","stdout.log","stderr.log")}
 ex=json.loads(sx["exit.json"]);w=json.loads(sx["exit.witness.json"]);request=json.loads(sx["request.json"])
 for x in(ex,w,request):need(x["job_id"]==spec["actual_job"]["job_id"]and x["launch_nonce"]==spec["actual_job"]["nonce"],"original actual job nonce")
 need(ex["exit_code"]==0 and ex["output_complete"]and ex["output_durable"]and not ex["timed_out"]and not ex["cancelled"]and sx["stderr.log"]==b""and w["exit_sha256"]==pin(sx["exit.json"])["sha256"],"complete original cold0")
 need(request["args"]==["-I","-S","-B","-c",read(out/"evidence"/"COLD_CONTROLLER.py").decode()]and request["timeout_seconds"]==600 and request["memory_max_bytes"]==4294967296 and request["env"]=={},"original cold controls")
 need(J["status"]=="PASS_NATIVE_BUILD_ONLY"and J["all_inputs_unchanged"]and J["objects_reused"]is False and len(J["processes"])==65 and len(J["units"])==64 and J["limits"]==builder.LIMITS,"recorded original64 build")
 need(all(x["started"]and x["exit_code"]==0 and x["stdout_EOF"]and x["stderr_EOF"]and x["stderr_bytes"]==0 for x in J["processes"]),"all original65 complete0")
 for row,process in zip(J["units"],J["processes"][:64]):
  b=read(root/"units"/(row["name"]+".hepta"));need(row["name"]==process["name"]and pin(b)=={"bytes":process["input_bytes"],"sha256":process["input_sha256"]}and row["source_sha256"]==pin(b)["sha256"],"actual compiled source identity")
 need(R["native"]==spec["recorded_native"]and J["native_sha256"]==R["native"]["sha256"]and J["native_bytes"]==R["native"]["bytes"],"recorded native identity")
 for n,b in members.items():need(read(out/relative(n))==b,"final complete output")
 result={"status":"PASS_COMPLETE_SOURCE_MATERIALIZATION_AND_RECORDED_COLD_METADATA","counts":spec["counts"],"source_files":82,"client_files":28,"original_limits":builder.LIMITS,"recorded_native":spec["recorded_native"],"compiler_executed":False,"native_executed":False,"Torch_executed":False,"behavioral_qualification":None,"full_SOURCE_admission":None,"full_PyTorch_qualification":None}
 dump(out/"MATERIALIZATION_REPORT.json",(json.dumps(result,sort_keys=True,indent=2)+"\n").encode());print(json.dumps(result,sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
