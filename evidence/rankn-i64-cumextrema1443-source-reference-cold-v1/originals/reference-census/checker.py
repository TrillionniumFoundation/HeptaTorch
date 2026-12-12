#!/usr/bin/env python3
"""Read every immutable real Torch pair observation; no product, interpreter, or Torch execution."""
from pathlib import Path
import argparse,collections,hashlib,importlib.util,itertools,json,math,os,stat,struct,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_cumextrema_reference_v1"
FIELDS={"shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf","grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"}
PIN="373505a17318a986f606cc095ff5bfdfcf514f1c7b711593a683d9ee242bca0e"
CASE="e56c2a0390bbfda90cfae115d65048c5673777044d494e97ef2921d6c901f5e7"
def need(x,m):
 if not x:raise AssertionError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def js(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(path,want):
 raw=path.read_bytes();need(sha(raw)==want,"whole source/file SHA "+str(path));return raw
def snapshot_check(x):
 need(set(x)==FIELDS and x["dtype"]=="torch.int64" and x["element_width"]==8,"all17 actual I64 snapshot fields")
 need(type(x["version"])is int and x["version"]>=0,"real nonnegative integer Version")
 need(x["numel"]==math.prod(x["shape"]) and len(x["shape"])==len(x["strides"]),"complete real geometry")
 need(len(bytes.fromhex(x["physical_hex"]))==x["storage_bytes"] and len(bytes.fromhex(x["logical_hex"]))==8*x["numel"],"every physical and logical byte")
def c_strides(shape):
 result=[0]*len(shape);step=1
 for i in range(len(shape)-1,-1,-1):result[i]=step;step*=max(shape[i],1)
 return result
def expected_pair(row):
 before=row["before"];shape=before["shape"];rank=len(shape);axis=row["spec"]["dim"]["value"]
 if rank==0:return bytes.fromhex(before["logical_hex"]),struct.pack("<q",0),0
 if axis<0:axis+=rank
 need(0<=axis<rank,"successful actual axis domain")
 source=struct.unpack("<"+"q"*before["numel"],bytes.fromhex(before["logical_hex"]))
 values=[0]*len(source);indices=[0]*len(source)
 canonical=c_strides(shape)
 other=[i for i in range(rank)if i!=axis]
 ties=0
 for coordinates in itertools.product(*(range(shape[i])for i in other)):
  base=sum(position*canonical[i]for i,position in zip(other,coordinates));best=None;best_index=None
  for j in range(shape[axis]):
   at=base+j*canonical[axis];value=source[at]
   if best is not None and value==best:ties+=1
   choose=best is None or (value>=best if row["spec"]["operation"]=="cummax"else value<=best)
   if choose:best,best_index=value,j
   values[at]=best;indices[at]=best_index
 return struct.pack("<"+"q"*len(values),*values),struct.pack("<"+"q"*len(indices),*indices),ties
def main(a):
 start=time.monotonic();a.output.mkdir(parents=True,exist_ok=False)
 source_before={}
 def bind(path,want=None):
  info=path.stat();need(stat.S_ISREG(info.st_mode) and info.st_nlink==1,"regular singlelink source")
  raw=path.read_bytes()
  if want is not None:need(sha(raw)==want,"source SHA "+str(path))
  source_before[str(path)]=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(info.st_mode));return raw
 contract=json.loads(bind(Q/"reference-contract.json",PIN))
 for name,want in contract["local_inputs"].items():bind(Q/name,want)
 need({p.relative_to(Q).as_posix()for p in Q.rglob("*")if p.is_file()}==set(contract["local_inputs"])|{"reference-contract.json"},"complete41 source census")
 raw=bind(Q/"cases.py",CASE);m=importlib.util.module_from_spec(importlib.util.spec_from_loader("cumextrema_actual_census_cases",loader=None))
 exec(compile(raw,str(Q/"cases.py"),"exec",dont_inherit=True,optimize=0),m.__dict__)
 specs=m.rows();need(len(specs)==43264 and m.digest(specs)==contract["cases_sha256"],"entire frozen43264 corpus")
 report=json.loads(bind(a.reference/"report.json",a.report_sha256))
 need(report["status"]=="PASS_FIXED_REFERENCE_ONLY" and report["source_contract_sha256"]==PIN
      and report["cases"]==43264 and report["cases_sha256"]==contract["cases_sha256"],"actual independent fixed reference identity")
 need(all(report["custody"]["original_eleven_checks"].values()) and report["custody"]["installed_before_members"]==report["custody"]["installed_after_members"]==12567,"all original11+12567 custody")
 observed=a.reference/"observations.jsonl";info=observed.stat();need(info.st_nlink==1 and stat.S_ISREG(info.st_mode),"complete regular observations")
 digest=hashlib.sha256();total_bytes=0;counts=collections.Counter();by_op={x:collections.Counter()for x in m.OPERATIONS};versions=collections.Counter();versions_by_domain=collections.Counter();deltas=collections.Counter();errors=collections.Counter();samples=[]
 with observed.open("rb")as stream:
  for index,line in enumerate(stream):
   digest.update(line);total_bytes+=len(line);need(line.endswith(b"\n"),"complete observation line")
   row=json.loads(line);need(index<len(specs) and row["spec"]==specs[index],"exact frozen case order and words")
   counts["observed"]+=1;operation=row["spec"]["operation"];rank=row["spec"]["geometry"]["rank"]
   snapshot_check(row["before"]);snapshot_check(row["input_after"]);need(row["before"]==row["input_after"],"all17 unchanged input fields")
   need(row["before"]["shape"]==row["spec"]["geometry"]["shape"] and row["before"]["strides"]==row["spec"]["geometry"]["strides"]
        and row["before"]["physical_hex"]==row["spec"]["geometry"]["physical_hex"],"complete original backing/geometry")
   if row["status"]=="REJECTED":
    need(set(row)=={"spec","before","status","error_type","message","input_after"} and type(row["message"])is str,"complete actual exception record")
    counts["rejected"]+=1;by_op[operation]["rejected"]+=1;errors[row["error_type"]]+=1
    dimension=row["spec"]["dim"]["value"];extent=max(rank,1)
    need(row["error_type"]=="IndexError" and (dimension < -extent or dimension >= extent),"actual signed-axis refusal")
   else:
    need(row["status"]=="SUCCESS" and set(row)=={"spec","before","status","values","indices","input_after","same_tensor","same_storage","version_independence"},"complete actual two-output observation")
    snapshots=[row["values"],row["indices"]]
    for snap in snapshots:
     snapshot_check(snap);need(snap["shape"]==row["before"]["shape"] and snap["strides"]==c_strides(snap["shape"])
      and snap["storage_offset"]==0 and snap["storage_bytes"]==8*snap["numel"] and snap["logical_hex"]==snap["physical_hex"],"actual canonicalC fresh exact extent")
     need(snap["requires_grad"]==0 and snap["is_leaf"]is True and snap["grad_fn"]is None and snap["is_view"]is False and snap["base_is_none"]is True,"actual output noAD leaf identity")
    need(row["same_tensor"]==dict(values_input=False,indices_input=False,values_indices=False)
         and row["same_storage"]==dict(values_input=False,indices_input=False,values_indices=False),"all real pair/input independence relations")
    wanted_values,wanted_indices,ties=expected_pair(row)
    need(wanted_values.hex()==row["values"]["logical_hex"] and wanted_indices.hex()==row["indices"]["logical_hex"],"all exact prefix words and latest tie indices")
    counts["prefix_elements_checked"]+=row["values"]["numel"];counts["values_words_checked"]+=row["values"]["numel"];counts["indices_words_checked"]+=row["indices"]["numel"];counts["tied_prefix_steps"]+=ties
    vi=row["version_independence"]
    need(set(vi)=={"before","after_values_add_zero","after_indices_add_zero","all_three_complete_non_version_snapshots_unchanged","input_after_both","values_version_delta","indices_version_delta","values_mutation_changes_only_values","indices_mutation_changes_only_indices"},"complete Version witness schema")
    initial={name:snap["version"]for name,snap in zip(("input","values","indices"),[row["before"],*snapshots])}
    need(vi["before"]==initial and vi["input_after_both"]==row["before"] and vi["all_three_complete_non_version_snapshots_unchanged"]is True,"all original non-Version data/metadata conserved")
    av=vi["after_values_add_zero"];ai=vi["after_indices_add_zero"]
    need(set(av)==set(ai)==set(initial) and all(type(v)is int and v>=0 for v in [*av.values(),*ai.values()]),"all actual counter types")
    need(av["input"]==ai["input"]==initial["input"] and av["indices"]==initial["indices"] and ai["values"]==av["values"],"only the chosen result can change Version")
    need(vi["values_version_delta"]==av["values"]-initial["values"] and vi["indices_version_delta"]==ai["indices"]-av["indices"],"actual deltas from actual counters")
    need(vi["values_mutation_changes_only_values"]is (av["values"]!=initial["values"]) and vi["indices_mutation_changes_only_indices"]is (ai["indices"]!=av["indices"]),"witness booleans match observed counters")
    versions[str((initial["values"],initial["indices"]))]+=1
    domain="scalar"if rank==0 else "empty"if not row["before"]["numel"]else "nonempty"
    versions_by_domain[str((domain,initial["values"],initial["indices"]))]+=1
    deltas[str((vi["values_version_delta"],vi["indices_version_delta"]))]+=1
    if ties and len(samples)<12:samples.append(dict(index=index,operation=operation,shape=row["before"]["shape"],dim=row["spec"]["dim"]["value"],pattern=row["spec"]["geometry"].get("pattern"),prefix_ties=ties,values_sha256=sha(wanted_values),indices_sha256=sha(wanted_indices)))
    counts["success"]+=1;by_op[operation]["success"]+=1;counts["two_output_version_witnesses"]+=2
   if counts["observed"]%8192==0:print(json.dumps(dict(observed=counts["observed"],total=43264)),flush=True)
 need(counts["observed"]==43264 and counts["success"]==report["counts"]["success"] and counts["rejected"]==report["counts"]["rejected"],"all original actual denominators")
 need(total_bytes==report["observations"]["bytes"]==info.st_size and digest.hexdigest()==report["observations"]["sha256"]==a.observations_sha256,"entire actual observations bytes and SHA")
 for path,old in source_before.items():
  p=Path(path);raw=p.read_bytes();need(len(raw)==old["bytes"] and sha(raw)==old["sha256"] and stat.S_IMODE(p.stat().st_mode)==old["mode"],"original source/reference bytes/mode unchanged")
 result=dict(schema="heptatorch.cumextrema157.actual-reference-census.v1",status="PASS_COMPLETE_FIXED_REFERENCE_OBSERVATION_CENSUS_ONLY",
  cases=43264,geometries=1691,counts=dict(counts),by_operation={k:dict(v)for k,v in by_op.items()},actual_errors=dict(errors),
  initial_result_version_pairs=dict(versions),initial_versions_by_domain=dict(versions_by_domain),actual_result_version_deltas=dict(deltas),
  observed_latest_tie_samples=samples,reference_report_sha256=a.report_sha256,reference_observations=dict(bytes=total_bytes,sha256=digest.hexdigest()),
  source_contract_sha256=PIN,case_digest_sha256=contract["cases_sha256"],all_original_bytes_modes_unchanged=True,
  HIA_interpreted=False,native_executed=False,Torch_executed=False,full_upstream_contract_qualified=False,seconds=time.monotonic()-start)
 (a.output/"input-source-manifest.json").write_bytes(js(source_before));(a.output/"report.json").write_bytes(js(result))
 print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--reference",type=Path,required=True);p.add_argument("--output",type=Path,required=True);p.add_argument("--report-sha256",required=True);p.add_argument("--observations-sha256",required=True);main(p.parse_args())
