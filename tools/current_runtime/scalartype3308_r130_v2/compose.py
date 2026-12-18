#!/usr/bin/env python3
"""Native ScalarType operations on the exact joint3294 source."""
import argparse,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=dict(bytes=10815705,sha256="3b2556395ae1c4d8c032ad79805ade8920a5815e5d909fe5eac31af8444805a3")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"whole ordinary source")
 raw=p.read_bytes();b=p.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"whole stable source");return raw
def module(p,n):
 sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated source composer")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 index_raw=read(HERE/"source-index.json");index=json.loads(index_raw)
 need(set(x.name for x in HERE.iterdir())==set(index["files"])|{"source-index.json"},"whole producer file census")
 for n,w in index["files"].items():need(pin(read(HERE/n))==w,"entire producer source "+n)
 S=module(HERE/"basis-source-checker.py","scalartype_whole_source");C=module(HERE/"basis-call-checker.py","scalartype_whole_calls")
 raw=read(a.parent);need(pin(raw)==PARENT,"whole exact joint3294 parent");before=S.functions(raw);need(len(before)==3294,"complete parent population")
 contracts=json.loads(read(HERE/"original-dispatch.json"))
 for n,b in contracts.items():need(before[n]==b.encode(),"whole original dispatch body "+n)
 need(not re.search(rb'"value"\s*:\s*6110[01](?:\s*[,}])',raw),"both new opcodes unused")
 kernel_raw=read(HERE/"kernels.hepta");authored=S.functions(kernel_raw)
 need(len(authored)==14 and b"".join(authored.values())==kernel_raw and "command" in authored,"entire authored inventory")
 new={n:b for n,b in authored.items() if n!="command"}
 need(all(n.startswith("scalartype3294_") for n in new) and not set(new)&set(before),"isolated complete new namespace")
 old=before["command"];alias=old.replace(b"fn command(",b"fn scalartype3294_previous_command(",1)
 need(alias.replace(b"fn scalartype3294_previous_command(",b"fn command(",1)==old,"whole old dispatcher alias inverse")
 new["scalartype3294_previous_command"]=alias;suffix=b"".join(new.values())
 need(raw.count(old)==1,"one complete original command");source=raw.replace(old,authored["command"],1)+suffix
 after=S.functions(source);need(len(after)==3308 and set(after)==set(before)|set(new),"entire 3308 function inventory")
 need({n for n in before if before[n]!=after[n]}=={"command"},"only outer command replaced")
 restored=source[:-len(suffix)].replace(authored["command"],old,1);need(restored==raw,"entire joint3294 byte inverse")
 for n in (*new,"command"):S.check_function(n,after[n])
 need(S.external(before)==S.external(after),"unchanged external runtime dependencies")
 C.check_calls({n:b.decode() for n,b in before.items()},{n:b.decode() for n,b in after.items()})
 closures={}
 for root in ("scalartype3294_can_cast","scalartype3294_promote_types"):
  seen=set()
  def visit(n):
   if n in seen:return
   need(n in after and n.startswith("scalartype3294_"),"complete pure native type callee")
   body=after[n];seen.add(n)
   need(b"mutbuf" not in body and b"readbuf" not in body and not re.search(rb"\b(?:buffer\.|owner\.|syscall|memory\.)",body),"no state, storage or host access in type semantics")
   for callee in re.findall(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"',body):visit(callee.decode())
  visit(root);closures[root]={n:pin(after[n]) for n in sorted(seen)}
 policy=json.loads(read(HERE/"semantics.json"))
 need(policy["valid_native_enum_domain"]==[0,47] and policy["undefined"]==47 and policy["num_options"]==48 and not policy["reference_outputs_used_for_implementation"],"native enum domain and source-derived semantics")
 need(len(policy["dense_axes"])==14 and all(len(r)==14 for r in policy["table_dense_indices"]),"complete original promotion table")
 for row,word in zip(policy["table_dense_indices"],policy["table_packed_rows"]):
  need(int(word)==sum(value<<(4*i) for i,value in enumerate(row)) and str(word).encode() in after["scalartype3294_promote_table"],"every packed HIA table row")
 need(read(a.parent)==raw and read(HERE/"source-index.json")==index_raw,"whole parent and index unchanged")
 for n,w in index["files"].items():need(pin(read(HERE/n))==w,"entire final producer "+n)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/"aggregate.hepta").write_bytes(source)
 report=dict(schema="heptatorch.scalartype3308.complete-source.r130.v1",status="PASS_COMPLETE_SOURCE_ONLY",
  parent=PARENT,source=pin(source),functions=3308,added=list(new),changed=["command"],whole_parent_inverse=True,
  all_other_3293_original_functions_unchanged=True,complete_original_command_fallback_preserved=True,
  original_frame_valid_family_entry_and_Owner_code_unchanged=True,pure_semantic_closures=closures,
  valid_native_enum_domain=[0,47],opcodes=dict(can_cast=61100,promote_types=61101),
  semantic_errors=policy["encoded_errors"],source_index=pin(index_raw),inputs=index["files"],
  actual_native_executed=False,actual_Torch_executed=False,complete_declaration_closed=False,full_pytorch_rewrite_complete=False)
 (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","source","functions","added","changed")}),flush=True)
if __name__=="__main__":main()
