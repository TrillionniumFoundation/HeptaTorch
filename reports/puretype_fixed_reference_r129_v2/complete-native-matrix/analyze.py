#!/usr/bin/env python3
"""Prove complete actual enum/public coverage; preserve every observed exception."""
from pathlib import Path
import argparse,hashlib,json,stat
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def read(p,wanted=None):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary single-link input")
 b=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),"stable whole input")
 need(wanted is None or pin(b)==wanted,"complete input pin "+str(p));return b
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--root",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 root=a.root.resolve(strict=True);out=a.output.absolute();need(not out.exists(),"fresh output")
 inputs={}
 def get(path,wanted=None):
  raw=read(path,wanted);inputs[str(path)]=pin(raw);return raw
 rraw=get(root/"actual-v2/actual-provenance/native-reference.json",dict(bytes=7002470,sha256="5e686e5c46edf78a1f883c61cf3ebad5dbb61c6d455ec95ad25b4e068d0baff3"));r=json.loads(rraw)
 outer=json.loads(get(root/"actual-v2/report.json",dict(bytes=18308,sha256="72b51588336d50c3ffbe7ff96174565bb3e0642b77192aeedd176555551073b7")))
 data=json.loads(get(root/"actual-v2/actual-provenance/types-report.json",outer["actual_type_report"]))
 original=json.loads(get(root/"actual-v2/actual-provenance/report.json",outer["actual_eleven_report"]))
 need(outer["status"]=="PASS_COMPLETE_SCALARTYPE_FIXED_TORCH_AND_FULL_CUSTODY" and outer["cases"]==16554 and outer["entire_before_after_custody_equal"],"complete actual supervisor")
 need(original["status"]=="PASS_ALL_ELEVEN_UNCHANGED_ORIGINAL_FIXED_TORCH_PREDICATES","unchanged eleven")
 need(all(original["actual_process"][k]==data["actual_process"][k]==r["actual_process"][k] for k in ("pid","argv","cwd","flags")),"same real provenance process")
 need(r["rows"]==data["rows"] and len(r["rows"])==r["cases"]==16554 and r["native_enum_values"]==list(range(48)),"whole normalized reference")
 need(data["rng_unchanged"] and data["audit"]==data["original_audit"]=={"process_attempts":0} and data["all_inputs_unchanged"],"unchanged child state")
 before=get(Path(outer["before"]["path"]),{k:outer["before"][k] for k in ("bytes","sha256")})
 after=get(Path(outer["after"]["path"]),{k:outer["after"][k] for k in ("bytes","sha256")});need(before==after,"whole custody bytes equal")
 idxraw=get(root/"source/source-index.json",dict(bytes=2350,sha256="c5c8b387558f024d27efa26bce1adf382db6ea86acb2f7983b16e63cf6ca362a"));idx=json.loads(idxraw)
 source={n:get(root/"source"/n,wanted) for n,wanted in idx["files"].items()};plan=json.loads(source["type-plan.json"]);ops=plan["operations"]
 need(ops==["can_cast","promote_types"],"fixed operations")
 rows=r["rows"];pid=r["actual_process"]["pid"];need(all(x["actual_pid"]==pid for x in rows),"all actual rows same PID")
 native={};dtype={};public={};boundary={}
 for x in rows:
  op=x["operation"];need(op in ops and x["status"] in ("RETURNED","RAISED"),"known operation and result")
  ident=x["identity"];surface=x["surface"]
  if surface in ("aten.native-enum","aten.default"):
   key=(op,ident["left"],ident["right"]);target=native if surface=="aten.native-enum" else dtype
  elif surface=="torch.public":
   key=(op,ident["left"]["kind"],ident["left"]["argument"],ident["right"]["kind"],ident["right"]["argument"]);target=public
  elif surface=="python.boundary":key=(op,ident["case"]);target=boundary
  else:raise ValueError("unknown actual surface")
  need(key not in target,"unique actual call identity");target[key]=x
 need(set(native)=={(op,i,j) for op in ops for i in range(48) for j in range(48)},"complete 4608 native calls")
 need(set(dtype)=={(op,i,j) for op in ops for i in range(47) for j in range(47)},"complete 4418 dtype calls")
 need(set(public)=={(op,x["kind"],x["argument"],y["kind"],y["argument"]) for op in ops for x in plan["public_arguments"] for y in plan["public_arguments"]},"complete 7442 public calls")
 need(len(boundary)==86,"complete public boundary count")
 def outcome(x):
  if x["status"]=="RAISED":return ("RAISED",x["exception"]["module"],x["exception"]["type"],x["exception"]["message"])
  q=x["result"]
  if x["operation"]=="can_cast":
   need(q["kind"]=="bool" and type(q["value"]) is bool,"actual boolean");v=q["value"]
  else:
   need(q["kind"] in ("int","dtype"),"actual enum result");v=q["scalar_type"] if q["kind"]=="dtype" else q["value"]
   need(type(v)is int and 0<=v<47,"actual returned non-Undefined enum")
  return ("RETURNED",v)
 mismatches=[]
 for key,x in dtype.items():
  if outcome(x)!=outcome(native[key]):mismatches.append(dict(surface="dtype-vs-enum",identity=key,left=outcome(x),right=outcome(native[key])))
 for x in public.values():
  key=(x["operation"],x["identity"]["left"]["scalar_type"],x["identity"]["right"]["scalar_type"])
  if outcome(x)!=outcome(native[key]):mismatches.append(dict(surface="public-vs-enum",identity=x["identity"],left=outcome(x),right=outcome(native[key])))
 need(not mismatches,"all public/dtype outcomes including exact exception text agree with native enum")
 exceptions=[];exception_ids={};cells=[];counts={};undefined=[]
 def error_id(x):
  key=json.dumps(x["exception"],sort_keys=True,separators=(",",":"))
  if key not in exception_ids:exception_ids[key]=len(exceptions);exceptions.append(x["exception"])
  return exception_ids[key]
 for op in ops:
  for i in range(48):
   for j in range(48):
    x=native[op,i,j];q=outcome(x)
    row=[ops.index(op),i,j,0,q[1]] if q[0]=="RETURNED" else [ops.index(op),i,j,1,error_id(x)]
    cells.append(row);key=op+"/"+q[0];counts[key]=counts.get(key,0)+1
    if i==47 or j==47:undefined.append(row)
 for op,i,j,status,value in cells:
  x=native[ops[op],i,j]
  need((status==0 and outcome(x)==("RETURNED",value)) or (status==1 and x["status"]=="RAISED" and x["exception"]==exceptions[value]),"every derived cell reverses to the full actual outcome")
 need(len(undefined)==190,"all Undefined pairs exactly once per operator")
 output=dict(schema="heptatorch.puretype.actual-native-matrix.r129.v1",status="PASS_REFERENCE_EXTRACTION_ONLY",operations=ops,enum_values=list(range(48)),Undefined=47,NumOptions=48,row_format=["operation_index","left","right","outcome_0_return_1_exception","returned_value_or_exception_index"],rows=cells,exceptions=exceptions,actual_reference=dict(path=str(root/"actual-v2/actual-provenance/native-reference.json"),**pin(rraw)),source_index=pin(idxraw),actual_process=r["actual_process"],schemas=r["schemas"],full_contract_qualified=False,native_executed=False)
 out.mkdir(parents=True)
 b=(json.dumps(output,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode();(out/"native-matrix.json").write_bytes(b)
 summary=dict(schema="heptatorch.puretype.reference-analysis.r129.v1",status="PASS_ACTUAL_COMPLETE_NATIVE_ENUM_AND_PUBLIC_CROSSCHECK",source=dict(path=str(Path(__file__).resolve()),**pin(read(Path(__file__).resolve()))),inputs=inputs,cases=len(rows),native_cases=len(native),dtype_cases=len(dtype),public_cases=len(public),boundary_cases=len(boundary),native_counts=counts,unique_native_exceptions=len(exceptions),whole_alias_outcome_mismatches=0,derived_cells_complete_inverse=True,Undefined_cases_per_operator=95,NumOptions_executed=False,native_matrix=dict(path=str(out/"native-matrix.json"),**pin(b)),native_executed=False,full_contract_qualified=False,global_counts_changed=False)
 for path,wanted in inputs.items():read(Path(path),wanted)
 summary["all_inputs_unchanged"]=True
 raw=(json.dumps(summary,sort_keys=True,indent=2)+"\n").encode();(out/"report.json").write_bytes(raw)
 print(json.dumps(dict(status=summary["status"],cases=len(rows),native_counts=counts,report=pin(raw),matrix=pin(b)),sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
