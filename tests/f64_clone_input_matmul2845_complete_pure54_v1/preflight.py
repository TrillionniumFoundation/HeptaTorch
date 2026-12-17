#!/usr/bin/env python3
import sys
AUDIT={"process_attempts":0,"torch_import_attempts":0}
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp") or event.startswith(("os.exec","os.spawn")):
  AUDIT["process_attempts"]+=1;raise RuntimeError("source-only preflight cannot create processes")
 if event=="import" and args and (args[0]=="torch" or str(args[0]).startswith("torch.")):
  AUDIT["torch_import_attempts"]+=1;raise RuntimeError("source-only preflight cannot import Torch")
sys.addaudithook(audit)
import ast,hashlib,json,stat
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary source")
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"unchanged source read");return b
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"true -I -S -B source process")
 here=Path(__file__).resolve().parent;out=Path(sys.argv[1]);need(not out.exists(),"new report")
 basis=read(here/"basis-tail48-pure-v2.py");body=read(here/"pure.py");inverse=json.loads(read(here/"complete-source-inverse.json"))
 need(pin(basis)=={k:inverse["basis"][k] for k in ("bytes","sha256")} and pin(body)=={k:inverse["derived"][k] for k in ("bytes","sha256")},"whole original and derived sources")
 restored=body.decode()
 for e in reversed(inverse["changes"]):
  need(restored.count(e["after"])==e["count"],"exact inverse replacement count");restored=restored.replace(e["after"],e["before"])
 need(restored.encode()==basis,"every original source byte restored")
 btree=ast.parse(basis);tree=ast.parse(body)
 bt={n.name:n for n in btree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 dt={n.name:n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
 need(set(bt)==set(dt),"complete declaration census")
 for name in bt:
  if name!="main":need(ast.get_source_segment(basis.decode(),bt[name])==ast.get_source_segment(body.decode(),dt[name]),"whole unchanged declaration "+name)
 need(ast.get_source_segment(basis.decode(),bt["Replay"])==ast.get_source_segment(body.decode(),dt["Replay"]),"whole Replay unchanged")
 index=json.loads(read(here/"original-native-source-map.json"));files=index["files"];need(len(files)==18,"exact original eighteen")
 seen=set();inputs={}
 for row in files:
  name=row["path"].split("/",2)[2];p=here/"original-native54"/name;b=read(p)
  need(pin(b)=={k:row[k] for k in ("bytes","sha256")},"complete original observer source")
  git=hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest();need(git==row["blob"],"whole original Git blob")
  if p.suffix==".py":compile(b,str(p),"exec")
  seen.add(name);inputs[str(p)]=pin(b)
 need(seen=={p.relative_to(here/"original-native54").as_posix() for p in (here/"original-native54").rglob("*") if p.is_file()},"exact observer physical source census")
 native=read(here/"original-native54/native48.py")
 scope={"__name__":"original54_source_only_literal_generator","__file__":str(here/"original-native54/native48.py")}
 exec(compile(native,str(here/"original-native54/native48.py"),"exec"),scope)
 cases=scope["literals"]()
 need(len(cases)==54 and len({c["name"] for c in cases})==54,"original54 distinct literal cases")
 need(all(c["tail_clones"]==2 and c["input_clone_depth"]==2 for c in cases),"whole original clone depths")
 need(sum(c["clone_fork"]=="leaf" for c in cases)==3 and sum(c["clone_fork"]=="clone" for c in cases)==3 and sum(c["clone_fork"]=="none" for c in cases)==48,"original common-leaf/common-clone forks")
 need(scope["SOURCE"]=="454104bf3d053f63a24ebf3604c83a5ecfe63b0385398beb0d1afac8db7b05d5" and scope["NATIVE"]=="9d7f57b6b086d03b9de2dd44fd9af6b1b399c26f2f5f03b1874bfec847c8239e","exact candidate image source")
 compile(body,str(here/"pure.py"),"exec");need(AUDIT=={"process_attempts":0,"torch_import_attempts":0},"no actual processes or Torch")
 report=dict(status="PASS_SOURCE_ONLY_WHOLE_INVERSE_AND_ORIGINAL54_LITERALS",basis=pin(basis),derived=pin(body),whole_inverse=True,complete_declarations=list(bt),all_declarations_except_main_unchanged=True,Replay_whole_unchanged=True,original_observer_files=18,original_cases=len(cases),literal_cases=cases,original_observer_inputs=inputs,audit=AUDIT,native_executed=False,Torch_executed=False,pure_replay_executed=False,physical_raw_gap_closed=False,full_pytorch_rewrite_complete=False)
 out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","original_cases","original_observer_files","whole_inverse","pure_replay_executed","physical_raw_gap_closed","audit")}),flush=True)
if __name__=="__main__":main()
