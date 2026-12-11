#!/usr/bin/env python3
"""Exact block union of frozen Softmax NaN and LogSoftmax SLEEF branches."""
import argparse,hashlib,importlib.util,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
PRIMARY="f4334d2e6b31432bfbfbc0dc0c72f7afd6a88798da5e5e8ecf3f633ed8c95e59"
SECONDARY="50b085028e6877705089bb4a8fcb8f76bd174fb7d4efbf1689cd5cde1bffb50b"
COMMON="4a4b3690548c4d838e5a06f5c18bc4754c21516858ce217931dcd6200fcaf0bf"
LOGSUM="5e83785215e51c75a44b20941acd4c4903513cca2bcbeaa2d61e5622df067ea2"
FUNCTIONS=1242
CHANGED=("softmax_group","softmax_forward_group")
ADDED=("native_logsoftmax_log_positive",)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def need(ok,message):
 if not ok:raise ValueError(message)
def read(path,pin=None):
 path=Path(path);a=path.stat();raw=path.read_bytes();b=path.stat()
 need(path.is_file() and not path.is_symlink() and a.st_nlink==1,"regular complete input")
 need((a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_ino,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"stable complete input")
 need(pin is None or sha(raw)==pin,"bound identity "+str(path));return raw
def bodies(raw):
 entries=list(re.finditer(rb"(?ms)^fn ([A-Za-z_]\w*)\(.*?^end\n",raw));need(entries and raw[:entries[0].start()]==b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n","whole source envelope")
 result={}
 for i,m in enumerate(entries):
  name=m[1].decode();gap=raw[m.end():entries[i+1].start() if i+1<len(entries) else len(raw)]
  need(name not in result and not gap.strip(b"\n"),"unique complete function");result[name]=m[0]
 need(len(entries)==len(re.findall(rb"(?m)^fn ",raw)),"every function parsed");return result
def blocks(body):
 entries=list(re.finditer(rb"(?ms)^block ([A-Za-z_]\w*)\(.*?(?=^block |^end\n)",body))
 need(entries and body[entries[-1].end():]==b"end\n","complete block envelope")
 result={m[1].decode():m[0] for m in entries};need(len(result)==len(entries),"unique blocks");return body[:entries[0].start()],result
def merge_body(common,primary,secondary):
 ch,cb=blocks(common);ph,pb=blocks(primary);sh,sb=blocks(secondary)
 need(ch==ph==sh and set(pb)==set(cb),"same function interface and primary block domain")
 need(set(sb)-set(cb)=={"log_recompute","log_existing"} and set(cb)<=set(sb),"exact added LogSoftmax blocks")
 need({n for n in cb if sb[n]!=cb[n]}=={"b7"},"secondary changes only op21 entry")
 need({n for n in cb if pb[n]!=cb[n]}=={"b2","b5","norm_reciprocal","norm_multiply"},"primary changes only proven Softmax sites")
 need(primary.count(cb["b7"])==1,"one untouched common b7")
 result=primary.replace(cb["b7"],sb["b7"],1)
 extra=b"".join(block for name,block in sb.items() if name not in cb)
 need(result.endswith(b"end\n"),"complete primary body")
 result=result[:-4]+extra+b"end\n"
 _,actual=blocks(result)
 need(all(actual[n]==(sb[n] if n=="b7" else pb[n]) for n in pb),"all primary blocks retained outside b7")
 return result
def contract():
 c=json.loads(read(HERE/"source-contract.json"))
 need(c["primary_source_sha256"]==PRIMARY and c["secondary_source_sha256"]==SECONDARY and c["common_source_sha256"]==COMMON and c["functions"]==FUNCTIONS,"fixed branch identities")
 for name,pin in c["source_files"].items():read(HERE/name,pin)
 return c
def modules(c):
 out={}
 for key,row in c["parent_modules"].items():
  directory=HERE.parent/row["directory"];read(directory/"source-contract.json",row["contract_sha256"])
  path=directory/"project.py";raw=read(path,row["project_sha256"])
  spec=importlib.util.spec_from_file_location("forward_union_"+key,path);m=importlib.util.module_from_spec(spec)
  exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);out[key]=m
 return out
def branch_sources(primary,secondary=None):
 c=contract();m=modules(c);need(sha(primary)==PRIMARY,"complete primary parent")
 common=m["softmax_nan"].recover_parent(primary);need(sha(common)==COMMON,"primary entire common inverse")
 logsum=m["logsum"].construct(common);need(sha(logsum)==LOGSUM,"complete log-sum branch")
 reproduced=m["sleef"].construct(logsum);need(sha(reproduced)==SECONDARY,"complete secondary reconstruction")
 need(m["sleef"].recover_parent(reproduced)==logsum and m["logsum"].recover_parent(logsum)==common,"secondary entire common inverse")
 need(secondary is None or reproduced==secondary,"both entire supplied branch parents")
 return dict(primary=primary,secondary=reproduced,common=common,logsum=logsum)
def construct(primary,secondary):
 c=contract();sources=branch_sources(primary,secondary)
 p=bodies(primary);s=bodies(secondary);o=bodies(sources["common"])
 need(len(p)==1241 and len(s)==1236 and len(o)==1235 and set(s)-set(o)==set(ADDED),"full function domains")
 result=primary
 for name in CHANGED:
  before=read(HERE/"origin"/(name+".hepta"));after=read(HERE/(name+".hepta"))
  need(p[name]==before and after==merge_body(o[name],p[name],s[name]),"exact merged caller blocks")
  need(result.count(before)==1,"one entire caller");result=result.replace(before,after,1)
 suffix=b"".join(read(HERE/(name+".hepta")) for name in ADDED)
 need(all(read(HERE/(n+".hepta"))==s[n] for n in ADDED),"exact secondary helper")
 result+=suffix;actual=bodies(result)
 need(len(actual)==FUNCTIONS and list(actual)==list(p)+list(ADDED),"exact complete union domain")
 need({n for n in p if p[n]!=actual[n]}==set(CHANGED),"only two original union callers change")
 need(sha(result)==c["source_sha256"],"complete union identity");return result
def recover_parent(candidate):
 c=contract();need(sha(candidate)==c["source_sha256"],"whole union identity")
 suffix=b"".join(read(HERE/(n+".hepta")) for n in ADDED);need(candidate.endswith(suffix),"whole helper suffix")
 result=candidate[:-len(suffix)]
 for name in reversed(CHANGED):
  after=read(HERE/(name+".hepta"));before=read(HERE/"origin"/(name+".hepta"))
  need(result.count(after)==1,"one entire merged body");result=result.replace(after,before,1)
 need(sha(result)==PRIMARY,"entire primary byte inverse");return result
def recover_branches(candidate):
 sources=branch_sources(recover_parent(candidate))
 need(construct(sources["primary"],sources["secondary"])==candidate,"union exact round trip")
 return sources
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--primary-source",type=Path,required=True);p.add_argument("--secondary-source",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 primary=read(a.primary_source,PRIMARY);secondary=read(a.secondary_source,SECONDARY);candidate=construct(primary,secondary);sources=recover_branches(candidate)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(candidate)
 report=dict(status="PASS_EXACT_DUAL_PARENT_BLOCK_UNION_SOURCE_ONLY",source_sha256=sha(candidate),functions=FUNCTIONS,branch_sha256={k:sha(v) for k,v in sources.items()},full_dual_parent_inverse=True,full_common_parent_inverse=True,native_executed=False,source800_complete_inverse_rerun=False,full_pytorch_rewrite_complete=False)
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":main()
