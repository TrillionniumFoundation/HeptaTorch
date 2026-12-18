#!/usr/bin/env python3
"""Independent source-contract review of the pure branch252 report-reader API."""
import ast,hashlib,json
from pathlib import Path
ROOT=Path("/workspace/scratch/c10d27f434b9/branch252-root-review-v1/repository/tests/typed_overlap_branch252_reference_v1")
old_path=ROOT/"read-report.py"
new_path=ROOT/"reference_reader.py"
OUT=Path("/workspace/scratch/c10d27f434b9/branch252-root-review-v1/api-source-review-v3")
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
old=old_path.read_bytes();new=new_path.read_bytes()
need(pin(old)==dict(bytes=24683,sha256="c0865e4b84e840a68cc37455d1de7ccde9ef699aa1784f7974a0ec77c31870b3"),"fixed full CLI reader")
need(pin(new)==dict(bytes=21147,sha256="985c0a94299587b298eebff93201e29beaf754370639c84947da4055f1ceb65c"),"fixed full pure API reader")
trees=[ast.parse(x)for x in(old,new)]
for tree,name in zip(trees,(old_path,new_path)):compile(tree,str(name),"exec",dont_inherit=True,optimize=0)
fs=[{n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}for tree in trees]
need(set(fs[1])==set(fs[0])-{"main"}|{"verify"},"one public API replaces only CLI")
unchanged=[]
for name,node in fs[0].items():
 if name=="main":continue
 a=ast.get_source_segment(old.decode(),node);b=ast.get_source_segment(new.decode(),fs[1][name])
 need(a==b and ast.dump(node,include_attributes=False)==ast.dump(fs[1][name],include_attributes=False),"complete unchanged validator "+name)
 unchanged.append(dict(name=name,**pin(a.encode())))
a=old.decode();b=new.decode()
prefix=a[:a.index("def main():")]
need(b.startswith(prefix),"every original pre-main byte remains")
start=a.index('        need(report["schema"]');end=a.index("        census = []",start)
header="\n".join(line[4:]if line.startswith("    ")else line for line in a[start:end].split("\n"))
need(b.count(header)==1,"every original whole report assertion transferred with indentation only")
verify=fs[1]["verify"]
need([x.arg for x in verify.args.args]==["report","population"]and not verify.args.vararg and not verify.args.kwarg,"exact pure API signature")
need(isinstance(verify.body[-1],ast.Return)and isinstance(verify.body[-1].value,ast.Name)and verify.body[-1].value.id=="rows","returns original report rows directly")
need('"044b20efc5220585f249de4209dad20ddc37e7007618a2c12cc301136fa117eb"'in b and "len(canonical_population) == 531885"in b,"fixed entire population semantic identity")
edges={name:sorted({n.func.id for n in ast.walk(node)if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id in fs[1]})for name,node in fs[1].items()}
reachable=set();todo=["verify"]
while todo:
 name=todo.pop()
 if name in reachable:continue
 reachable.add(name);todo.extend(edges[name])
need("stable"not in reachable and "read_json"not in reachable,"pure API does not reach input I/O helpers")
bad_names={"open","exec","eval","compile","__import__","input"}
bad_attrs={"read_bytes","read_text","write_bytes","write_text","open","lstat","stat","mkdir","chmod","unlink","popen","system","run","start"}
for name in reachable:
 for node in ast.walk(fs[1][name]):
  if isinstance(node,ast.Call):
   need(not(isinstance(node.func,ast.Name)and node.func.id in bad_names),"no dynamic execution or I/O")
   need(not(isinstance(node.func,ast.Attribute)and node.func.attr in bad_attrs),"no I/O or process launch in pure closure")
need(not OUT.exists(),"one new source review identity")
OUT.mkdir()
report=dict(status="PASS_COMPLETE_READER_API_SOURCE_CONTRACT_ONLY",basis=pin(old),candidate=pin(new),unchanged_full_validators=unchanged,whole_pre_main_bytes_equal=True,whole_header_assertions_preserved=True,population_canonical_bytes=531885,population_canonical_sha256="044b20efc5220585f249de4209dad20ddc37e7007618a2c12cc301136fa117eb",pure_signature="verify(report,population) -> original report['cases']",reachable_functions=sorted(reachable),reachable_edges={k:edges[k]for k in sorted(reachable)},no_file_or_process_calls_in_API_closure=True,API_executed=False,actual252_report_available=False,Torch_executed=False,HIA_executed=False,native_executed=False,outer_terminal_still_bound_by_caller=True)
(OUT/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
need(old_path.read_bytes()==old and new_path.read_bytes()==new,"entire inputs unchanged")
print(json.dumps(dict(status=report["status"],unchanged_validators=len(unchanged),pure_functions=len(reachable),candidate=report["candidate"]),sort_keys=True),flush=True)
