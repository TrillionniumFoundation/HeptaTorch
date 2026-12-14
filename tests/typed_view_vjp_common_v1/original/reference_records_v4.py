#!/usr/bin/env python3
"""Fixed24 reference/output subchecks, never a replacement for native admission."""
import hashlib,itertools,json
from integer_geometry_v2 import SNAPSHOT_KEYS,DTYPE_NAMES,need,project,validate_snapshot
RECIPE_ID=dict(bytes=27982,sha256="01877cf6c6dd3958fff3cc48efe7d483c382a037448e6e788c3c9022f6ac7655")
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def source_identity(raw):
 return dict(**identity(raw),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def canonical(value):return json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def frozen_recipes(raw):
 need(identity(raw)==RECIPE_ID,"complete original24 input bytes, never regenerated")
 lines=raw.splitlines(keepends=True);need(len(lines)==24 and all(x.endswith(b"\n")for x in lines),"whole24 lines")
 rows=[json.loads(x)for x in lines]
 need([x["index"]for x in rows]==list(range(24))and sum(x["implementation_domain"]=="supported"for x in rows)==12 and sum(x["implementation_domain"]=="unsupported"for x in rows)==12,"exact order and implementation labels")
 for row,line in zip(rows,lines):need(canonical(row)+b"\n"==line,"canonical original input")
 return rows
def snapshot_tree(value,label):
 found=[]
 def visit(x,path):
  if isinstance(x,dict):
   if "physical_hex"in x and"logical_hex"in x:found.append(dict(path=path,**validate_snapshot(x,path)))
   for k,v in x.items():visit(v,path+"."+str(k))
  elif isinstance(x,list):
   for i,v in enumerate(x):visit(v,path+"["+str(i)+"]")
 visit(value,label);return found
def diff(a,b):return {k:dict(left=a.get(k),right=b.get(k))for k in sorted(set(a)|set(b))if canonical(a.get(k))!=canonical(b.get(k))}
def alias_relations(images,relations,label):
 order=[n for n in("base","view","seed","raw_grad","export_grad")if n in images]
 need(set(order)==set(images),label+" exact observed roles")
 pairs=list(itertools.combinations(order,2))
 need(set(relations)=={a+"--"+b for a,b in pairs},label+" whole ordered pair set")
 for a,b in pairs:
  row=relations[a+"--"+b];left,right=images[a],images[b]
  need(set(row)=={"same_tensor","same_storage","left_version","right_version"}and type(row["same_tensor"])is bool and type(row["same_storage"])is bool,label+" complete relation")
  need(type(row["left_version"])is int and type(row["right_version"])is int and row["left_version"]==left["version"]and row["right_version"]==right["version"],label+" pair Versions match images")
  if row["same_storage"]:need(left["storage_bytes"]==right["storage_bytes"]and left["physical_hex"]==right["physical_hex"],label+" whole shared storage bytes")
  if row["same_tensor"]:need(row["same_storage"]and canonical(left)==canonical(right),label+" identical Tensor17")
def inputs(record,spec):
 before=record.get("before");after=record.get("after",record.get("after_error"))
 if before is None:return dict(complete_before=False,unchanged=None,differences=None)
 need(set(before)=={"base","view","seed"}and isinstance(after,dict)and set(before)<=set(after),"all original three input roles")
 for role in("base","seed"):
  g=spec[role];x=before[role]
  need(x["shape"]==g["shape"]and x["strides"]==g["strides"]and x["storage_offset"]==2*g["storage_offset_elements"]and x["physical_hex"]==g["physical_hex"]and x["dtype"]==DTYPE_NAMES[g["dtype"]],"whole "+role+" input bytes and geometry")
 g=spec["view"];x=before["view"]
 need(x["shape"]==g["shape"]and x["strides"]==g["strides"]and x["storage_offset"]==2*g["storage_offset_elements"]and x["physical_hex"]==spec["base"]["physical_hex"]and x["dtype"]==DTYPE_NAMES[spec["base"]["dtype"]],"absolute view byte offset and whole base storage")
 alias_relations(before,record["relations_before"],"before")
 alias_relations(after,record.get("relations_after",record.get("relations_after_error")),"after")
 need(record["relations_before"]["base--view"]["same_storage"]is True and all(record["relations_before"][pair]["same_tensor"]is False for pair in("base--view","base--seed","view--seed")),"distinct original Tensor identities")
 need(record["relations_before"]["base--seed"]["same_storage"]is spec["seed_alias"]and record["relations_before"]["view--seed"]["same_storage"]is spec["seed_alias"],"original seed alias domain")
 need(record["base_grad_before_is_none"]is True and record["base_grad_after_is_none"]is True,"no .grad accumulation substituted")
 changes={k:diff(before[k],after[k])for k in before}
 return dict(complete_before=True,unchanged=not any(changes.values()),differences=changes)
def releases(record,spec):
 r=record["release"];need(set(r)=={"steps","final_weak_liveness"}and isinstance(r["steps"],list),"complete release record")
 after=record.get("after",record.get("after_error",{}));live=set(after);created=set(live)
 expected=["export_grad","raw_grad","seed"]+(["view","base"]if spec["release_order"]=="view_then_base"else["base","view"])
 expected=[n for n in expected if n in live]
 need([x["released"]for x in r["steps"]]==expected,"original interleaved release order")
 for row in r["steps"]:
  need(set(row)=={"released","weak_liveness","survivors","relations"}and row["released"]in live,"complete one-release step")
  live.remove(row["released"])
  need(set(row["survivors"])==live and set(row["weak_liveness"])==created and all(type(x)is bool for x in row["weak_liveness"].values()),"all surviving images and weak witnesses")
  alias_relations(row["survivors"],row["relations"],"release-"+row["released"])
 need(not live and set(r["final_weak_liveness"])==created and all(type(x)is bool for x in r["final_weak_liveness"].values()),"complete final weak observation")
 return dict(order=expected,final_weak_liveness=r["final_weak_liveness"],physical_Owner_credit=False)
def expected_export(p):
 raw=p["numerical_expected"];size=len(bytes.fromhex(raw))
 return dict(shape=p["expected_shape"],strides=p["normalized_export_strides"],numel=size//2,storage_offset=0,storage_bytes=size,version=0,requires_grad=0,is_leaf=True,grad_fn=None,physical_hex=raw,logical_hex=raw,contiguous=True,channels_last=False,dtype=p["expected_dtype"],element_width=2,is_view=False,base_is_none=True)
def comparison(record,spec):
 p=project(spec)
 if spec["implementation_domain"]=="unsupported":
  return dict(projection=p,raw_math_compared=False,export17_compared=False,numerical_qualification=False,oracle_status=record["status"],oracle_stage=record["stage"],implementation_refusal_is_not_Torch_refusal=True)
 if record["status"]!="ok":
  return dict(projection=p,raw_math_compared=False,export17_compared=False,numerical_qualification=False,actual_reference_error=record.get("error"),oracle_stage=record["stage"])
 raw=record["raw_gradient17"];export=record["export_gradient17"]
 matched=raw["shape"]==p["expected_shape"]and raw["dtype"]==p["expected_dtype"]and raw["element_width"]==2 and raw["logical_hex"]==p["numerical_expected"]
 mismatch=diff(expected_export(p),export)
 return dict(projection=p,raw_math_compared=True,raw_math_matches=matched,raw_gradient17_retained=raw,raw_layout_not_normalized_in_place=True,export17_compared=True,export17_mismatches=mismatch,math_and_export_consistent=matched and not mismatch,native_qualification=False,Owner_qualification=False)
def inspect_reference(observations_raw,report,recipes_raw):
 specs=frozen_recipes(recipes_raw)
 need(report["schema"]=="heptatorch.typed-vjp166.fixed24-reference-report.v2"and report["status"]=="PASS_REFERENCE_CAPTURE_FIXED24"and report["cases"]==24,"actual fixed24 capture report")
 need(report["observations"]==source_identity(observations_raw)and report["recipes"]==source_identity(recipes_raw),"whole observed bytes and original recipes")
 lines=observations_raw.splitlines(keepends=True);need(len(lines)==24 and all(x.endswith(b"\n")for x in lines)and len(report["rows"])==24,"all24 complete records and ledger")
 observed=[json.loads(x)for x in lines];records=[];count=0
 for i,(row,spec,line,ledger)in enumerate(zip(observed,specs,lines,report["rows"])):
  need(canonical(row["spec"])==canonical(spec)and row["implementation_domain"]==spec["implementation_domain"]and row["forward_reference_credit"]is False,"complete original recipe")
  need(row["status"]in("ok","error")and"release"in row,"whole observation or error")
  if row["status"]=="ok":need(row["stage"]=="complete"and set(row["raw_gradient17"])==SNAPSHOT_KEYS and set(row["export_gradient17"])==SNAPSHOT_KEYS,"two separate gradient17 observations")
  else:need(set(row["error"])=={"type","message","traceback"}and row["stage"]in("construction","backward","gradient_export"),"exact retained error")
  expected=dict(index=i,status=row["status"],stage=row["stage"],implementation_domain=spec["implementation_domain"],record=source_identity(line))
  need(canonical(ledger)==canonical(expected),"complete original observation ledger")
  images=snapshot_tree(row,"case-"+str(i));count+=len(images)
  records.append(dict(index=i,domain=spec["implementation_domain"],snapshots=images,input_images=inputs(row,spec),release=releases(row,spec),comparison=comparison(row,spec),original_record=identity(line)))
 need(count==report["snapshot_count"]and count*17==report["observed_fields"],"full snapshot/field census")
 need(sum(x["status"]=="ok"for x in observed)==report["observed_successes"]and sum(x["status"]=="error"for x in observed)==report["observed_errors"],"actual split never assumed")
 supported=[x for x in records if x["domain"]=="supported"]
 return dict(status="COMPLETE_REFERENCE_BYTE_COMPARISON_ONLY",observations=identity(observations_raw),recipes=identity(recipes_raw),cases=24,declared_supported=12,declared_unsupported=12,snapshots=count,fields=count*17,records=records,all12_math_and_export_consistent=all(x["comparison"].get("math_and_export_consistent",False)for x in supported),all_complete_input_images_unchanged=all(x["input_images"]["complete_before"]and x["input_images"]["unchanged"]for x in records),native_qualified=False,Owner_qualified=False,old_forward_credit=False)
def compare_normalized_native_output(decoded17,actual_reference_record,frozen_spec):
 """Output subcheck only, after complete independently admitted evidence decode."""
 need(frozen_spec["implementation_domain"]=="supported"and actual_reference_record["status"]=="ok"and canonical(actual_reference_record["spec"])==canonical(frozen_spec),"actually observed supported recipe")
 validate_snapshot(decoded17,"decoded-native-output")
 p=project(frozen_spec);c=comparison(actual_reference_record,frozen_spec)
 need(c["math_and_export_consistent"],"retain every reference/HIA semantic discrepancy")
 mismatch=diff(actual_reference_record["export_gradient17"],decoded17)
 need(not mismatch,"all17 normalized output fields: "+",".join(mismatch))
 need(decoded17["logical_hex"]==p["numerical_expected"],"independent exact-word VJP mapping")
 return dict(status="PASS_OUTPUT_SUBCHECK_ONLY",index=frozen_spec["index"],fields=17,output=identity(bytes.fromhex(decoded17["physical_hex"])),complete_native_replay=False,physical_Owner_qualified=False)
if __name__=="__main__":
 raise SystemExit("UNBOUND: a future fully admitted replay entry and actual records are required.")
