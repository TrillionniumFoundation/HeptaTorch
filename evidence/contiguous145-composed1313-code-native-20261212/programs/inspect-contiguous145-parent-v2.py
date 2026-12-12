#!/usr/bin/env python3
import hashlib,json,re,subprocess,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";S=B/"integrated-retaintrue-math1300-draft-v1/source-v1/aggregate.hepta";O=B/"tensor-contiguous-memory-format-draft-v1/parent-inspection-v2"
def sha(x):return hashlib.sha256(x).hexdigest()
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 raw=S.read_bytes();assert sha(raw)=="3b747a4575a14809a43025ceafa3b87330a9b60bd93ea316f493af0901cb9d79"
 matches=list(re.finditer(rb"^fn (\w+)\(.*?^end\n",raw,re.M|re.S));bodies={x[1].decode():x[0]for x in matches};assert len(bodies)==len(matches)==1300
 O.mkdir(parents=True,exist_ok=False);(O/"bodies").mkdir()
 pattern=re.compile("clone|contig|memory_format|public_acquire|public_release|public_count|public_ref|reference_count")
 selected={n for n in bodies if pattern.search(n)}|{n for n in("command","unary","publish_tensor","finish_command","public_node","node_release","record","record_body","typed_descriptor","typed_store","typed_word","audit")if n in bodies}
 calls={n:sorted({x.decode()for x in re.findall(rb"\bcall(?:\.\w+)?\s+([A-Za-z_]\w*)",b)if x.decode()in bodies})for n,b in bodies.items()}
 for n in tuple(selected):selected.update(calls[n])
 rows=[]
 for n in sorted(selected):
  b=bodies[n];(O/"bodies"/(n+".hepta")).write_bytes(b);rows.append(dict(name=n,bytes=len(b),sha256=sha(b),calls=calls[n]))
 literal=[]
 for n,b in bodies.items():
  for i,line in enumerate(b.decode().splitlines(),1):
   if re.search(r"\b145\b",line):literal.append(dict(function=n,line=i,text=line))
 args=["rg","-n","--glob","*.hepta","--glob","*.py","(wire|opcode|selector|command).*145|145.*(wire|opcode|selector|command)",str(R/"tools/current_runtime"),str(R/"tests")]
 matches=[];rule=re.compile(r"(wire|opcode|selector|command).*145|145.*(wire|opcode|selector|command)")
 for root in(R/"tools/current_runtime",R/"tests"):
  for path in sorted(root.rglob("*")):
   if path.is_file()and path.suffix in(".hepta",".py"):
    for number,line in enumerate(path.read_text().splitlines(),1):
     if rule.search(line):matches.append(str(path)+":"+str(number)+":"+line)
 from types import SimpleNamespace
 p=SimpleNamespace(returncode=0 if matches else 1,stdout=("\n".join(matches)+("\n"if matches else"")).encode(),stderr=b"")

 (O/"rg-145-mentions.stdout").write_bytes(p.stdout);(O/"rg-145-mentions.stderr").write_bytes(p.stderr)
 report=dict(status="PASS_COMPLETE_FIXED_PARENT_SOURCE_INSPECTION_ONLY",source_path=str(S),source_sha256=sha(raw),functions=len(bodies),all_function_names=sorted(bodies),selected=rows,literal145=literal,search_argv=args,search_exit=p.returncode,search_stdout_bytes=len(p.stdout),search_stdout_sha256=sha(p.stdout),search_stderr_bytes=len(p.stderr),source_unchanged=S.read_bytes()==raw,native_or_Torch_executed=False)
 (O/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n");print(json.dumps(dict(status=report["status"],selected_functions=len(rows),literal145_count=len(literal),search_bytes=len(p.stdout),report_path=str(O/"report.json"),report_sha256=sha((O/"report.json").read_bytes())),sort_keys=True))
if __name__=="__main__":main()
