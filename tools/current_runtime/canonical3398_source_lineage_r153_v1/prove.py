"""Complete source-only 3398/canonical800 inheritance and original static checks."""
import argparse,ast,base64,gzip,hashlib,json,re,stat,sys,types,zlib
from pathlib import Path
AUDIT={"process_attempts":0,"network_attempts":0}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.posix_spawn","os.posix_spawnp"):
  AUDIT["process_attempts"]+=1;raise RuntimeError("pure source proof forbids child execution")
 if event.startswith("socket."):
  AUDIT["network_attempts"]+=1;raise RuntimeError("pure source proof forbids network execution")
def function(raw,name):
 t=ast.parse(raw);n=next(n for n in t.body if isinstance(n,ast.FunctionDef) and n.name==name)
 return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
def prove(root,freeze_sha256,output):
 root=Path(root).resolve(strict=True);output=Path(output).absolute()
 need(not output.exists(),"fresh separate proof output")
 frozen=(root/"freeze.json").read_bytes()
 need(pin(frozen)["sha256"]==freeze_sha256,"entire immutable input census")
 freeze=json.loads(frozen);observed={}
 def read(name):
  need(name in freeze["files"] and not Path(name).is_absolute() and ".." not in Path(name).parts,"declared relative input")
  path=root/name;before=path.lstat()
  need(path.resolve(strict=True)==path and stat.S_ISREG(before.st_mode),"regular immutable complete input")
  raw=path.read_bytes();after=path.lstat()
  fields=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")
  need(all(getattr(before,k)==getattr(after,k) for k in fields),"stable full input read")
  need(pin(raw)==freeze["files"][name],"entire frozen input identity: "+name)
  observed[name]=pin(raw);return raw
 for name in freeze["files"]:read(name)
 def obj(name):return json.loads(read(name))
 def load(name):
  raw=read(name);key="owner153_lineage_"+hashlib.sha256(name.encode()).hexdigest()
  m=types.ModuleType(key);m.__file__=str(root/name);sys.modules[key]=m
  exec(compile(raw,m.__file__,"exec",dont_inherit=True,optimize=0),m.__dict__);return m
 sys.addaudithook(audit)
 archives=obj("inputs/source-archives.json")
 def source(name):
  spec=archives[name];text=b"".join(read("inputs/"+x["path"]) for x in spec["parts"])
  need(pin(text)==spec["base64"],"complete source archive encoding")
  packed=base64.b64decode(text.strip(),validate=True);need(pin(packed)==spec["gzip"],"complete source archive")
  z=zlib.decompressobj(16+zlib.MAX_WBITS);raw=z.decompress(packed,spec["source"]["bytes"]+1)
  need(z.eof and not z.unused_data and not z.unconsumed_tail,"whole single source gzip EOF")
  raw+=z.flush();need(pin(raw)==spec["source"],"every original source byte");return raw
 current=source("actual3398.hepta");a38=source("actual3397.hepta");canonical=source("canonical800.hepta")
 original=load("inputs/transition.py");previous=load("inputs/transition-a38-prepare.py");T=load("transition3398.py")
 original_raw=read("inputs/transition.py");previous_raw=read("inputs/transition-a38-prepare.py");effective_raw=read("transition3398.py")
 restore_body=function(original_raw,"restore")
 need(restore_body==function(previous_raw,"restore")==function(effective_raw,"restore"),"all original restore function bytes unchanged")
 helper=obj("whole-helper-inverse.json")
 need(helper["previous29"]==pin(previous_raw) and helper["effective"]==pin(effective_raw),"whole current helper lineage")
 restored=effective_raw.decode()
 for edit in reversed(helper["edits"]):
  need(restored.count(edit["after"])==edit["count"],"exact new helper inverse replacement")
  restored=restored.replace(edit["after"],edit["before"],edit["count"])
 need(restored.encode()==previous_raw,"whole effective helper inverse")
 old_helper=obj("inputs/a38-transition-a38-prepare-inverse.json")
 restored=previous_raw.decode()
 for edit in reversed(old_helper["replacements"]):
  need(restored.count(edit["after"])==edit["count"],"exact original17/29 inverse replacement")
  restored=restored.replace(edit["after"],edit["before"],edit["count"])
 need(restored.encode()==original_raw,"every original17 helper byte restored")
 bridge=load("source_bridge.py");extract=obj("bridge-extraction.json");basis=read("inputs/basis-audit13-run.py")
 need(pin(basis)==extract["basis"],"whole original source-bridge producer")
 for name,wanted in extract["functions"].items():
  need(pin(function(basis,name))==wanted
       and function(basis,name)==function(read("source_bridge.py"),name),"unchanged complete source bridge function "+name)
 chain=bridge.whole_source_bridge(current,a38)
 old,new=T.bodies(a38,3397),T.bodies(current,3398)
 component=obj("inputs/new-source-admission.json")
 direct_raw=read("inputs/direct3398-a38-inverses.json");direct=json.loads(direct_raw)
 need(pin(direct_raw)==component["whole_function_inverses"],"entire actual direct parent inverse")
 need(set(direct)=={"binary","f64binaryad_backward","f64binaryad_node_valid","f64binaryad_saved_check","f64subad_negate_seed"},"complete direct inverse body census")
 backward=dict(new)
 for name,row in direct.items():
  before=row["original_text"].encode();after=row["effective_text"].encode()
  need(pin(before)==row["original"] and pin(after)==row["effective"] and new[name]==after and row["complete_inverse"] is True,"entire direct body relation")
  undo=after;redo=before
  for edit in reversed(row["edits"]):
   need(undo.count(edit["after"].encode())==edit["count"],"each direct inverse replacement")
   undo=undo.replace(edit["after"].encode(),edit["before"].encode(),edit["count"])
  for edit in row["edits"]:
   need(redo.count(edit["before"].encode())==edit["count"],"each direct forward replacement")
   redo=redo.replace(edit["before"].encode(),edit["after"].encode(),edit["count"])
  need(undo==before and redo==after,"whole direct body inverse and forward equality")
  if row["added"]:
   need(name=="f64subad_negate_seed" and before==old["wide_neg_tensor"],"complete original helper template")
   del backward[name]
  else:
   need(before==old[name],"complete original a38 body");backward[name]=before
 need(list(backward)==list(old) and T.HEADER+b"".join(backward.values())==a38,"entire direct parent order and bytes")
 S=load("inputs/gates/basis-source-checker.py");V=load("inputs/gates/basis-ssa-slot-checker.py")
 P=load("inputs/gates/basis-dense-parser.py");A=load("inputs/gates/basis-call-checker.py")
 provenance=[]
 for name,body in new.items():
  S.check_function(name,body);highest=V.highest_slot(body);need(highest<=2047,"original SSA bound: "+name)
  provenance.append(dict(function=name,before=pin(old[name]) if name in old else None,after=pin(body),changed=name not in old or body!=old[name],highest_ssa_slot=highest))
 parsed=P.parse_source(current)
 need(parsed["definitions"]==new and not parsed["imports"] and not parsed["exports"],"complete original dense parser")
 calls=A.check_calls({n:b.decode() for n,b in old.items()},{n:b.decode() for n,b in new.items()})
 metrics={k:parsed[k] for k in ("functions","blocks","instructions")}
 need(metrics==component["strict_original_parser"] and calls==component["original_call_ABI_and_DAG"],"all actual original parser/call ABI/DAG results")
 need(len(provenance)==component["all_original_SSA_function_checks"]==3398
      and max(r["highest_ssa_slot"] for r in provenance)==component["highest_SSA_slot"],"every actual original SSA check")
 need(pin(encoded(provenance))==component["function_provenance"],"whole original per-function provenance bytes")
 helper_calls=set(x.decode() for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',new["f64subad_negate_seed"]))
 need(helper_calls<=set(old) and all(new[n]==old[n] for n in helper_calls),"all new-helper callees unchanged")
 for name in ("record_body","ranknmmad3128_previous_tensor_row_release","ranknmmad3128_previous_dtype_original_graph_node_release"):
  need(new[name]==old[name],"original recording/release body unchanged")
 first_raw=read("inputs/actual-H-native-first-build.json");second_raw=read("inputs/h-paired-native-second-build.json")
 first,second=json.loads(first_raw),json.loads(second_raw);pair_raw=read("inputs/h-paired-report.json");pair=json.loads(pair_raw)
 need(pair["status"]=="PASS_COMPLETE_PAIRED_COLD_BUILD" and pair["source"]==pin(current)
      and pair["partition_units"]==29 and pair["product_count"]==94 and pair["complete_products_identical"] is True,"original whole paired build metadata")
 for label,raw,build in (("native-first",first_raw,first),("native-second",second_raw,second)):
  need(pair["builds"][label]["build"]==pin(raw) and build["status"]=="PASS_NATIVE_BUILD_ONLY"
       and build["source_sha256"]==pin(current)["sha256"] and build["functions"]==3398
       and build["units_planned"]==len(build["units"])==29 and build["link_exit"]==0
       and build["native_sha256"]==pair["native"]["sha256"] and build["native_bytes"]==pair["native"]["bytes"],
       "complete actual successful H build")
  need(all(row["compiler_exit"]==row["compiler_stderr_bytes"]==0 for row in build["units"]),"all29 successful object records")
 need(first["units"]==second["units"],"all29 complete unit records agree across original builds")
 order=[x["name"] for x in first["units"]];need(len(set(order))==29,"all29 unique original objects")
 hroot="/data/heptatorch-ng6-sub3398-shared-h-cold-r153-v2/paired"
 manifest_raw=read("inputs/h-paired-partition-manifest.json");partition_raw=read("inputs/h-paired-partition-partition.json")
 need(pin(manifest_raw)["sha256"]==first["manifest_sha256"]==second["manifest_sha256"],"whole original cold source manifest")
 profile=dict(schema="heptatorch.source-lineage.actual-paired-H-build-profile.r153.v1",
  source_sha256=pin(current)["sha256"],functions=3398,units=29,
  native_sha256=pair["native"]["sha256"],object_order=order,object_sha256={x["name"]:x["object_sha256"] for x in first["units"]},
  build_directory=hroot+"/native-first",second_build_directory=hroot+"/native-second",
  build_sha256=pin(first_raw)["sha256"],second_build_sha256=pin(second_raw)["sha256"],
  source_manifest=hroot+"/partition/manifest.json",manifest_sha256=pin(manifest_raw)["sha256"],
  source_partition_proof_path=hroot+"/partition/partition.json",source_partition_proof_sha256=pin(partition_raw)["sha256"],
  paired_native_report_sha256=pin(pair_raw)["sha256"],source_inverse_sha256=pin(read("inputs/new-source-admission.json"))["sha256"],
  historical_native_PASS_transferred=False,numerical_qualification_granted=False,
  physical_build_products_reverified_here=False)
 old_contract=obj("inputs/a38-source-transition.json")
 old_delta=T.HEADER+b"".join(old[n] for n in old if n in set(old_contract["changed"])|set(old_contract["added"]))
 old_restored,old_proof=original.restore(a38,canonical,old_delta,old_contract)
 need(old_restored==canonical and old_proof==obj("inputs/a38-complete-canonical800-a38-inverse.json"),"whole original a38 canonical inverse actually replayed")
 contract,delta,inverse=T.create(canonical,current,profile,component)
 restored,original_inverse=original.restore(current,canonical,delta,contract)
 need(restored==canonical and inverse==original_inverse,"complete unchanged original restore actually executed")
 for name,expected in list(observed.items()):need(pin(read(name))==expected,"all complete inputs reread")
 need(AUDIT=={"process_attempts":0,"network_attempts":0},"pure source proof isolation")
 output.mkdir(parents=True,exist_ok=False);products={}
 def save(name,raw):
  path=output/name;path.write_bytes(raw);need(path.read_bytes()==raw,"whole proof output readback")
  products[name]=pin(raw)
 save("source-transition.json",encoded(contract));save("complete-canonical800-inverse.json",encoded(inverse))
 save("source-delta.hepta.gz.b64",base64.b64encode(gzip.compress(delta,compresslevel=9,mtime=0))+b"\n")
 save("complete-source-chain.json",encoded(chain));save("original-function-provenance.json",encoded(provenance));save("actual-build-profile.json",encoded(profile))
 report=dict(inverse,status="PASS_CANONICAL3398_FULL_SOURCE_LINEAGE_AND_ORIGINAL_STATIC_GATES",
  original_restore_source=pin(restore_body),whole_original_helper_inverse=True,
  original_a38_canonical_inverse_reexecuted=True,whole_8773_4dd_a38_bridge_reexecuted=True,
  whole_direct_parent_inverse_and_forward_exact=True,all_original_SSA_function_checks=len(provenance),
  strict_original_parser=metrics,original_call_ABI_and_DAG=calls,highest_SSA_slot=max(x["highest_ssa_slot"] for x in provenance),
  complete_original_component_admission=pin(read("inputs/new-source-admission.json")),
  frozen_inputs=pin(frozen),all_complete_inputs=observed,all_inputs_reread_unchanged=True,
  actual_cold_metadata_only=True,physical_cold_products_reverified_here=False,
  outputs=dict(products),audit=dict(AUDIT),Torch_executed=False,native_compilation_or_execution_performed=False)
 save("report.json",encoded(report));save("output-index.json",encoded(products))
 return report
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated checked pure source execution")
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--freeze-sha256",required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 r=prove(Path(__file__).resolve().parent,a.freeze_sha256,a.output)
 print(json.dumps({k:r[k] for k in ("status","source_sha256","functions","canonical_functions","unchanged_functions","all_original_SSA_function_checks","strict_original_parser","audit")},sort_keys=True))
if __name__=="__main__":main()

