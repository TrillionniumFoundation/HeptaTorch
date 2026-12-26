"""Replay finite HIA source equivalence and inspect the recorded exact ELF objects."""
import argparse,ast,base64,hashlib,json,struct,types,zlib
from pathlib import Path
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p,e=None):
 assert p.is_file() and not any(x.is_symlink() for x in (p,*p.parents))
 b=p.read_bytes()
 if e:assert pin(b)=={k:e[k] for k in ("bytes","sha256")},str(p)
 return b
def mod(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--package",type=Path,default=Path(__file__).absolute().parent);a=ap.parse_args();root=a.package.absolute()
 F=json.loads(read(root/"FILES.json"));data={}
 for rel,e in F["files"].items():
  p=Path(rel);assert not p.is_absolute() and ".." not in p.parts
  data[rel]=read(root/p,e)
 assert len(data)==F["count"] and sum(map(len,data.values()))==F["bytes"]
 M=mod("fixed_build",data["proof/build.py"],root/"proof/build.py")
 V=mod("shared_expansion",data["proof/VERIFY_SHARED_EXPANSION.py"],root/"proof/VERIFY_SHARED_EXPANSION.py")
 before,after=data["owners/scan3920v1_15/before.hepta"],data["owners/scan3920v1_15/after.hepta"]
 A,B=M.parse_source(before,unit=True),M.parse_source(after,unit=True)
 for key in ("signatures","imports","exports"):assert A[key]==B[key]
 assert list(A["signatures"])==list(B["signatures"]) and list(A["imports"])==list(B["imports"])
 assert set(A["definitions"])==set(B["definitions"])
 assert [n for n in A["definitions"] if A["definitions"][n]!=B["definitions"][n]]==["sd_backward"]
 old,new=A["definitions"]["sd_backward"],B["definitions"]["sd_backward"]
 assert before.count(old)==after.count(new)==1 and before.replace(old,new)==after and after.replace(new,old)==before
 proof=V.verify(old.decode(),new.decode())
 assert proof==json.loads(data["evidence/STATIC_REVIEW.json"])
 inverse=json.loads(data["proof/WHOLE_FUNCTION_FORWARD_INVERSE.json"])
 assert old==inverse["whole_before"].encode() and new==inverse["whole_after"].encode()
 scope=json.loads(data["SOURCE_SCOPE.json"]);report=json.loads(data["evidence/REPORT.json"])
 assert M.LIMITS==scope["original14_limits"]==report["original14_limits"]
 source=data["evidence/ORIGINAL_MEASUREMENT_CONTROLLER.py"].decode();tree=ast.parse(source)
 node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="elf_section_symbols")
 ns={"struct":struct};exec(compile(ast.Module(body=[node],type_ignores=[]),"<original-ELF-reader>","exec"),ns)
 metrics={};objects={}
 for label in ("before","after"):
  e=json.loads(data["objects/"+label+".elf.zlib.json"]);compressed=base64.b64decode(e["zlib_base64"],validate=True)
  assert pin(compressed)==e["compressed"]
  obj=zlib.decompress(compressed);assert pin(obj)==e["uncompressed"]=={k:report["products"][label]["object"][k] for k in ("bytes","sha256")}
  assert len(obj)<=M.LIMITS["object_bytes"] and obj[:6]==b"\x7fELF\x02\x01"
  objects[label]=obj;metrics[label]=ns["elf_section_symbols"](obj,sorted(A["definitions"]))
  assert metrics[label]==report["products"][label]["elf"]
 assert metrics["after"]["text_bytes"]-metrics["before"]["text_bytes"]==report["text_bytes_delta"]==-2865
 assert len(objects["after"])-len(objects["before"])==report["object_bytes_delta"]==-2936
 original=json.loads(data["runtime/request.json"]);stdin=json.loads(data["runtime/stdin.bin"]);status=json.loads(data["runtime/status.json"])
 assert original["args"][-1]==stdin["controller_utf8"]==data["evidence/MEASUREMENT_CONTROLLER.py"].decode()
 assert original["timeout_seconds"]==330 and original["memory_max_bytes"]==4294967296
 assert status["job_id"]==original["job_id"] and status["launch_nonce"]==original["launch_nonce"]
 assert status["exit_code"]==0 and not status["timed_out"] and not status["cancelled"]
 assert all(status[k] for k in ("output_complete","output_durable","terminal_publication_confirmed"))
 assert not data["runtime/stderr.log"]
 for stream in ("stdout","stderr"):
  assert len(data["runtime/"+stream+".log"])==status["log_bytes"][stream]["seen"]==status["log_bytes"][stream]["stored"]
  assert not status["log_truncated"][stream] and status["log_synced"][stream]
 assert len(report["processes"])==2 and all(p["started"] and p["exit_code"]==0 and p["stdout_EOF"] and p["stderr_EOF"] and p["stderr_bytes"]==0 for p in report["processes"])
 for label,process in zip(("before","after"),report["processes"]):
  assert process["name"]==label and process["stdout_sha256"]==pin(objects[label])["sha256"]
 assert pin(objects["before"])==stdin["recorded_baseline_object"]
 assert report["whole_runtime_capacity_closed"] is False and report["numeric_behavior_execution"] is False
 print(json.dumps(dict(status="PASS_PORTABLE_SHARED_BACKWARD_STATIC_AND_RECORDED_OBJECT_REPLAY_ONLY",original_block_projections=len(proof["checks"]),recorded_text_delta=-2865,recorded_object_delta=-2936,new_compiler_execution=False,native_behavior_execution=False,whole_runtime_capacity_closed=False),sort_keys=True))
if __name__=="__main__":main()
