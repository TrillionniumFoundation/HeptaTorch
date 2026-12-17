#!/usr/bin/env python3
"""Compose a native rank-N nonzero gradient binding on the exact unified 3227 source."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10640117,sha256="629078674e236094125daee352f51151400bcf5bfafa52deb987951295a48a39")
FUNCTIONS=3227
NEW=("rankngrad3227_public_optional","rankngrad3227_assign_plain","rankngrad3227_previous_gradient_assign")
REPLACED=("gradient_assign","gradient_object_command")
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary single-link full input")
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")),"whole stable input")
 return raw
def save(p,q):
 with p.open("x") as f:f.write(json.dumps(q,sort_keys=True,indent=2,allow_nan=False)+"\n")
def module(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated actual source composer")
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
 a=p.parse_args();index_raw=read(HERE/"source-index.json");index=json.loads(index_raw)
 need(set(x.name for x in HERE.iterdir())==set(index["files"])|{"source-index.json"},"complete exact producer source")
 for n,w in index["files"].items():need(pin(read(HERE/n))==w,"whole producer source "+n)
 S=module(HERE/"basis-source-checker.py","gradassign_whole_ssa")
 C=module(HERE/"basis-call-checker.py","gradassign_whole_calls")
 raw=read(a.parent);need(pin(raw)==PARENT,"exact whole unified 3227 source")
 before=S.functions(raw);need(len(before)==FUNCTIONS and not set(NEW)&set(before),"complete unique original function inventory")
 kernels=read(HERE/"kernels.hepta");authored=S.functions(kernels)
 need(tuple(authored)==("rankngrad3227_public_optional","rankngrad3227_assign_plain","gradient_assign") and b"".join(authored.values())==kernels,"complete authored HIA without hidden bytes")
 old_assign=before["gradient_assign"]
 previous=old_assign.replace(b"fn gradient_assign(",b"fn rankngrad3227_previous_gradient_assign(",1)
 need(previous.replace(b"fn rankngrad3227_previous_gradient_assign(",b"fn gradient_assign(",1)==old_assign,"complete unchanged old fallback inverse")
 old_command=before["gradient_object_command"]
 old=b'"function":"public_optional"';new=b'"function":"rankngrad3227_public_optional"'
 need(old_command.count(old)==1 and new not in old_command,"one exact optional gradient resolver call")
 command=old_command.replace(old,new)
 need(command.replace(new,old)==old_command,"all original opcode, padding, completion and output handling unchanged")
 suffix=authored[NEW[0]]+authored[NEW[1]]+previous
 source=raw.replace(old_assign,authored["gradient_assign"],1).replace(old_command,command,1)+suffix
 after=S.functions(source)
 need(set(after)==set(before)|set(NEW) and len(after)==3230,"only three added native functions")
 need({n for n in before if before[n]!=after[n]}==set(REPLACED),"only two original functions changed")
 for n in (*NEW,*REPLACED):S.check_function(n,after[n])
 need(S.external(before)==S.external(after),"no new external runtime dependencies")
 C.check_calls({n:b.decode() for n,b in before.items()},{n:b.decode() for n,b in after.items()})
 restored=source[:-len(suffix)].replace(authored["gradient_assign"],old_assign,1).replace(command,old_command,1)
 need(restored==raw,"entire unified 3227 inverse")
 need(read(a.parent)==raw and read(HERE/"source-index.json")==index_raw,"complete parent and index unchanged")
 for n,w in index["files"].items():need(pin(read(HERE/n))==w,"entire final producer source "+n)
 a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").write_bytes(source)
 report=dict(schema="heptatorch.rankn-grad-assignment.source.r127.v1",status="PASS_COMPLETE_SOURCE_ONLY",parent=PARENT,source=pin(source),functions=3230,added=list(NEW),changed=list(REPLACED),whole_parent_inverse=True,original_clear_and_low_rank_fallback_unchanged=True,all_original_3225_other_functions_unchanged=True,entire_source_index=pin(index_raw),inputs=index["files"],complete_originals={n:before[n].decode() for n in REPLACED},actual_native_executed=False,full_pytorch_rewrite_complete=False)
 save(a.output/"report.json",report)
 print(json.dumps({k:report[k] for k in ("status","parent","source","functions","added","changed")}),flush=True)
if __name__=="__main__":main()
