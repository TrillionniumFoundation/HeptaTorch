#!/usr/bin/env python3
"""Independent stdlib audit of retained fixed48 where observations, never a Torch/HIA runner."""
import argparse,copy,hashlib,itertools,json,math,pathlib,struct
ROOT=pathlib.Path(__file__).resolve().parent
ROLES=("condition","self","other")
FIELDS={"shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf","grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"}
DTYPE={0:("torch.float32",4),1:("torch.bool",1),2:("torch.int64",8),4:("torch.float64",8),5:("torch.float16",2),6:("torch.bfloat16",2)}
WIDTH={n:w for n,w in DTYPE.values()}
FILL2={"torch.float32":"00000040","torch.bool":"01","torch.int64":"0200000000000000","torch.float64":"0000000000000040","torch.float16":"0040","torch.bfloat16":"0040"}
SUCCESS_KEYS={"before","fill_returns_same_alias","input_after","input_relationship","input_version_witnesses","inputs_after_all_witness_releases","inputs_after_output_mutation","inputs_after_output_release","inputs_unchanged_by_operation","output","output_after_mutation","output_alias_after_mutation","output_alias_before_mutation","output_alias_relationship","output_relationship","output_survivor","relationship_after","release_order","spec","stage","status"}
REJECT_KEYS={"before","error_type","input_after","input_relationship","inputs_unchanged_by_operation","message","relationship_after","spec","stage","status"}
CONSTRUCT_KEYS={"constructed_inputs","constructed_relationship","error_type","message","spec","stage","status"}
ERRORS={40:("construction:condition","numel: integer multiplication overflow"),
44:("operator","The size of tensor a (2) must match the size of tensor b (3) at non-singleton dimension 0"),
45:("operator","The size of tensor a (3) must match the size of tensor b (4) at non-singleton dimension 1")}
def need(ok,why):
 if not ok:raise ValueError(why)
def canonical(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def pin(raw):
 return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"git_blob_sha1":hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()}
def coords(shape):return itertools.product(*(range(n) for n in shape))
def cstrides(shape):
 result=[0]*len(shape);step=1
 for i in range(len(shape)-1,-1,-1):result[i]=step;step*=max(1,shape[i])
 return result
def contiguous(shape,strides):
 if math.prod(shape)==0:return True
 step=1
 for n,s in zip(reversed(shape),reversed(strides)):
  if n!=1:
   if s!=step:return False
   step*=n
 return True
def channels_last(shape,strides):
 if len(shape)!=4:return False
 step=1
 for i in (1,3,2,0):
  if shape[i]!=1:
   if strides[i]!=step:return False
   step*=shape[i]
 return True
def dense(shape,strides):
 if math.prod(shape)==0:return True
 step=1
 for s,n in sorted((s,n) for n,s in zip(shape,strides) if n>1):
  if s!=step:return False
  step*=n
 return True
def word(snapshot,coordinate):
 w=snapshot["element_width"];at=snapshot["storage_offset"]+sum(i*s for i,s in zip(coordinate,snapshot["strides"]))*w
 raw=bytes.fromhex(snapshot["physical_hex"])
 need(0<=at<=len(raw)-w,"word-bounds")
 return raw[at:at+w],at
def validate_snapshot(s,path,counters):
 need(type(s)is dict and set(s)==FIELDS,"snapshot-fields:"+path)
 shape=s["shape"];strides=s["strides"]
 need(type(shape)is list and type(strides)is list and len(shape)==len(strides)<=64,"snapshot-rank:"+path)
 need(all(type(x)is int and x>=0 for x in shape+strides),"snapshot-geometry:"+path)
 need(s["dtype"] in WIDTH and type(s["element_width"])is int and s["element_width"]==WIDTH[s["dtype"]],"snapshot-dtype-width:"+path)
 w=s["element_width"];raw=bytes.fromhex(s["physical_hex"]);logical=bytes.fromhex(s["logical_hex"])
 need(raw.hex()==s["physical_hex"] and logical.hex()==s["logical_hex"],"snapshot-hex-canonical:"+path)
 need(type(s["storage_bytes"])is int and s["storage_bytes"]==len(raw),"snapshot-storage-bytes:"+path)
 need(type(s["storage_offset"])is int and s["storage_offset"]>=0 and s["storage_offset"]%w==0,"snapshot-byte-offset:"+path)
 need(type(s["numel"])is int and s["numel"]==math.prod(shape),"snapshot-numel:"+path)
 need(type(s["version"])is int and s["version"]>=0,"snapshot-version-type:"+path)
 need(type(s["requires_grad"])is int and s["requires_grad"]==0 and s["is_leaf"]is True and s["grad_fn"]is None and s["is_view"]is False and s["base_is_none"]is True,"snapshot-noAD-leaf:"+path)
 need(s["contiguous"]is contiguous(shape,strides) and s["channels_last"]is channels_last(shape,strides),"snapshot-layout-flags:"+path)
 actual=b"".join(word(s,ix)[0] for ix in coords(shape))
 need(actual==logical and len(logical)==s["numel"]*w,"snapshot-logical-physical:"+path)
 counters["snapshots"]+=1;counters["snapshot_fields"]+=17
def snapshot_walk(value,path,counters):
 if isinstance(value,dict):
  if "physical_hex" in value or "logical_hex" in value:validate_snapshot(value,path,counters)
  else:
   for k,v in value.items():snapshot_walk(v,path+"."+k,counters)
 elif isinstance(value,list):
  for i,v in enumerate(value):snapshot_walk(v,path+"["+str(i)+"]",counters)
def identities(spec):
 ids={}
 for name in ROLES:
  g=spec[name]
  if "identity_of" in g:
   need(set(g)=={"identity_of"} and g["identity_of"] in ids,"recipe-identity")
   ids[name]=ids[g["identity_of"]]
  else:ids[name]=name
 return ids
def relations(ids,versions):
 return {a+"--"+b:{"same_tensor":ids[a]==ids[b],"same_storage":ids[a]==ids[b],"left_version":versions[a],"right_version":versions[b]} for a,b in itertools.combinations(ROLES,2)}
def resolved(spec,name):
 g=spec[name]
 return resolved(spec,g["identity_of"]) if "identity_of" in g else g
def validate_before(spec,before):
 need(set(before)==set(ROLES),"before-roles")
 for role in ROLES:
  g=resolved(spec,role);s=before[role];dtype,width=DTYPE[g["dtype"]]
  raw=bytes.fromhex(g["backing_hex"])
  need(len(raw)==g["backing_bytes"] and hashlib.sha256(raw).hexdigest()==g["backing_sha256"],"recipe-backing:"+role)
  need(s["dtype"]==dtype and s["element_width"]==width and s["shape"]==g["shape"] and s["strides"]==g["strides"] and s["storage_offset"]==g["storage_offset_elements"]*width,"initial-recipe-geometry:"+role)
  need(s["physical_hex"]==g["backing_hex"] and s["version"]==0,"initial-recipe-backing-version:"+role)
def broadcast(shapes):
 rank=max(map(len,shapes));out=[1]*rank
 for shape in shapes:
  for i,n in enumerate(shape,len(out)-len(shape)):
   if out[i]==n:continue
   if out[i]==1:out[i]=n
   elif n!=1:raise ValueError("broadcast-incompatible")
 return out
def source_coordinate(shape,out_coordinate):
 tail=out_coordinate[len(out_coordinate)-len(shape):] if shape else ()
 return tuple(0 if n==1 else i for n,i in zip(shape,tail))
def output_layout(shape,before,width):
 """Finite fixed48 integer translation of pinned TensorIterator allocation; no HIA execution."""
 inputs=[before[n] for n in ROLES];rank=len(shape)
 if all(s["shape"]==shape for s in inputs):
  if all(contiguous(s["shape"],s["strides"]) for s in inputs):
   return cstrides(shape),{"branch":"all-same-shape-contiguous","permutation":list(reversed(range(rank)))}
  if all(channels_last(s["shape"],s["strides"]) for s in inputs):
   need(rank==4,"channels-rank")
   out=[0]*4;step=1
   for axis in (1,3,2,0):out[axis]=step;step*=shape[axis]
   return out,{"branch":"all-channels-last","permutation":[1,3,2,0]}
  if all(dense(s["shape"],s["strides"]) for s in inputs) and all(s["strides"]==inputs[0]["strides"] for s in inputs):
   return inputs[-1]["strides"][:],{"branch":"same-strides-dense","permutation":None}
 stride_rows=[]
 for s in inputs:
  pad=rank-len(s["shape"]);ss=[0]*pad
  for i,(n,stride) in enumerate(zip(s["shape"],s["strides"]),pad):
   byte_stride=0 if n==1 and shape[i]!=1 else stride*s["element_width"]
   need(0<=byte_stride<2**63,"fixed48-layout-byte-stride-range")
   ss.append(byte_stride)
  stride_rows.append(ss)
 def compare(a,b):
  for ss in stride_rows:
   x,y=ss[a],ss[b]
   if x==0 or y==0:continue
   if x<y:return -1
   if x>y:return 1
   if shape[a]>shape[b]:return 1
  return 0
 perm=list(reversed(range(rank)))
 for i in range(1,rank):
  dim1=i
  for dim0 in range(i-1,-1,-1):
   comparison=compare(perm[dim0],perm[dim1])
   if comparison>0:perm[dim0],perm[dim1]=perm[dim1],perm[dim0];dim1=dim0
   elif comparison<0:break
 if perm==list(reversed(range(rank))):
  return cstrides(shape),{"branch":"generic-reversed-C","permutation":perm,"operand_stride_bytes":stride_rows}
 out=[0]*rank;step=width
 for axis in perm:
  need(0<=step<2**63 and step%width==0,"fixed48-compatible-stride-no-overflow")
  out[axis]=step//width;step*=shape[axis]
 return out,{"branch":"generic-explicit-permutation","permutation":perm,"operand_stride_bytes":stride_rows}
def convert_characterization(raw,from_dtype,to_dtype,index):
 if from_dtype==to_dtype:return raw
 if index==46 and from_dtype=="torch.float32" and to_dtype=="torch.float64":
  value=struct.unpack("<f",raw)[0]
  need(not math.isnan(value),"promotion46-selected-NaN-not-covered")
  return struct.pack("<d",value)
 if index==47 and from_dtype=="torch.int64" and to_dtype=="torch.float32":
  value=int.from_bytes(raw,"little",signed=True)
  need(value in (1,-1,-2**63),"promotion47-only-actual-selected-exact-integers")
  return struct.pack("<f",value)
 raise ValueError("outside-two-promotion-characterizations")
def expected_words(row):
 spec=row["spec"];before=row["before"];out=row["output"];shape=broadcast([before[n]["shape"] for n in ROLES])
 need(out["shape"]==shape,"where-output-shape")
 chosen=[];ledger=[]
 for coordinate in coords(shape):
  cs=source_coordinate(before["condition"]["shape"],coordinate);condition,cat=word(before["condition"],cs)
  role="self" if condition[0]!=0 else "other";src=before[role]
  sc=source_coordinate(src["shape"],coordinate);raw,at=word(src,sc)
  expected=convert_characterization(raw,src["dtype"],out["dtype"],spec["index"])
  chosen.append(expected)
  ledger.append({"output_coordinate":list(coordinate),"condition_byte":condition[0],"condition_byte_offset":cat,"selected_role":role,"source_coordinate":list(sc),"source_byte_offset":at,"source_raw_hex":raw.hex(),"expected_output_raw_hex":expected.hex()})
 return b"".join(chosen),ledger
def dense_physical(shape,strides,width,logical):
 count=math.prod(shape);result=bytearray(count*width);seen=set()
 for ordinal,coordinate in enumerate(coords(shape)):
  at=sum(i*s for i,s in zip(coordinate,strides))*width
  need(0<=at<=len(result)-width and at not in seen,"fresh-output-nonoverlap-dense")
  seen.add(at);result[at:at+width]=logical[ordinal*width:(ordinal+1)*width]
 need(len(seen)==count,"fresh-output-all-elements")
 return bytes(result)
def with_version(snapshot,version):
 result=copy.deepcopy(snapshot);result["version"]=version;return result
def validate_rows(rows,recipes,details=False):
 need(type(rows)is list and len(rows)==48,"fixed48-row-count")
 need(len(recipes)==48,"fixed48-recipe-count")
 counts={"cases":48,"success":0,"operator_rejections":0,"constructor_rejections":0,"snapshots":0,"snapshot_fields":0,"same_dtype_opaque_cases":0,"outside_promotion_characterizations":0,"initial_version_zero":0,"input_version_witnesses":0,"fresh_output_relationships":0,"output_then_alias":0,"alias_then_output":0,"empty_outputs":0,"same_dtype_elements":0,"outside_promotion_elements":0,"raw_bool_cases":0,"raw_bool_noncanonical_output_bytes":0}
 entries=[]
 for index,(row,spec) in enumerate(zip(rows,recipes)):
  need(type(row)is dict and row.get("spec")==spec and spec["index"]==index,"fixed48-original-spec-order")
  known=index in ERRORS
  need(row.get("status")==("REJECTED" if known else "SUCCESS"),"fixed48-observed-status")
  keys=CONSTRUCT_KEYS if index==40 else REJECT_KEYS if known else SUCCESS_KEYS
  need(set(row)==keys,"fixed48-row-fields:"+str(index))
  snapshot_walk(row,"row"+str(index),counts)
  entry={"index":index,"label":spec["label"],"domain":spec["domain"],"status":row["status"],"stage":row["stage"],"source_row_canonical_sha256":hashlib.sha256(canonical(row)).hexdigest()}
  if index==40:
   need(row["stage"]==ERRORS[index][0] and row["message"]==ERRORS[index][1] and row["error_type"]=="RuntimeError","construction-refusal-exact")
   need(row["constructed_inputs"]=={} and row["constructed_relationship"]=={},"construction-refused-before-any-input")
   entry.update(error_type=row["error_type"],message=row["message"],candidate_operation_rejection=False)
   counts["constructor_rejections"]+=1;entries.append(entry);continue
  before=row["before"];validate_before(spec,before);ids=identities(spec)
  versions={n:0 for n in ROLES};initial_rel=relations(ids,versions)
  need(row["input_relationship"]==initial_rel and row["relationship_after"]==initial_rel,"initial-input-identity-version")
  need(row["input_after"]==before and row["inputs_unchanged_by_operation"]is True,"operation-input-whole-unchanged")
  if known:
   need(row["stage"]==ERRORS[index][0] and row["message"]==ERRORS[index][1] and row["error_type"]=="RuntimeError","operator-refusal-exact")
   incompatible=False
   try:broadcast([before[n]["shape"] for n in ROLES])
   except ValueError as error:need(str(error)=="broadcast-incompatible","broadcast-unexpected-exception");incompatible=True
   need(incompatible,"operator-refusal-broadcast-confirmed")
   counts["operator_rejections"]+=1;entry.update(error_type=row["error_type"],message=row["message"],input_unchanged=True);entries.append(entry);continue
  counts["success"]+=1;out=row["output"]
  need(row["stage"]=="operator" and out["version"]==0,"initial-output-version-zero")
  counts["initial_version_zero"]+=1
  need(before["condition"]["dtype"]=="torch.bool","condition-bool")
  if spec["domain"]=="bounded_candidate":
   need(out["dtype"]==before["self"]["dtype"]==before["other"]["dtype"],"bounded-same-dtype")
   counts["same_dtype_opaque_cases"]+=1;counts["same_dtype_elements"]+=out["numel"]
  else:
   need(index in (46,47) and spec["domain"]=="outside_same_dtype_native_contract","only-two-promotion-characterizations")
   need(out["dtype"]==("torch.float64" if index==46 else "torch.float32"),"promotion-observed-dtype")
   counts["outside_promotion_characterizations"]+=1;counts["outside_promotion_elements"]+=out["numel"]
  logical,selection=expected_words(row)
  need(out["logical_hex"]==logical.hex(),"where-selected-raw-word-bytes")
  strides,layout=output_layout(out["shape"],before,out["element_width"])
  need(out["strides"]==strides,"where-TensorIterator-output-strides")
  need(out["storage_offset"]==0 and out["storage_bytes"]==out["numel"]*out["element_width"],"fresh-output-offset-extent")
  physical=dense_physical(out["shape"],strides,out["element_width"],logical)
  need(out["physical_hex"]==physical.hex(),"where-complete-output-physical-bytes")
  fresh={n:{"same_storage":False,"same_tensor":False} for n in ROLES}
  need(row["output_relationship"]==fresh,"fresh-output-three-relations")
  counts["fresh_output_relationships"]+=3
  need(row["output_alias_relationship"]=={"same_storage":True,"same_tensor":False},"output-detached-alias-relation")
  need(row["output_alias_before_mutation"]==out,"output-alias-whole-before")
  mutated=copy.deepcopy(out);fill=bytes.fromhex(FILL2[out["dtype"]])*out["numel"]
  mutated.update(version=1,physical_hex=fill.hex(),logical_hex=fill.hex())
  need(row["fill_returns_same_alias"]is True,"output-fill-identity")
  need(row["output_after_mutation"]==mutated and row["output_alias_after_mutation"]==mutated,"output-alias-whole-mutation")
  need(row["output_survivor"]==mutated,"output-release-survivor")
  release="alias_then_output" if index%2 else "output_then_alias"
  need(row["release_order"]==release,"interleaved-release-order")
  counts[release]+=1
  need(row["inputs_after_output_mutation"]==before and row["inputs_after_output_release"]==before,"output-mutation-release-input-whole-unchanged")
  witnesses=row["input_version_witnesses"]
  need(type(witnesses)is list and len(witnesses)==3,"three-independent-input-witnesses")
  witness_ledger=[]
  for role,witness in zip(ROLES,witnesses):
   need(set(witness)=={"alias_after","alias_before","fill_returns_same_tensor","inputs_after","relationship_after","target"} and witness["target"]==role,"input-witness-fields-and-order")
   prior=copy.deepcopy(before[role]);prior.update(shape=[0],strides=[1],numel=0,storage_offset=0,logical_hex="",contiguous=True,channels_last=False,version=versions[role])
   need(witness["alias_before"]==prior,"input-empty-alias-whole-before")
   post=with_version(prior,prior["version"]+1)
   need(witness["alias_after"]==post and witness["fill_returns_same_tensor"]is True,"input-empty-alias-version-increment")
   old=versions.copy()
   for name in ROLES:
    if ids[name]==ids[role]:versions[name]+=1
   after={name:with_version(before[name],versions[name]) for name in ROLES}
   need(witness["inputs_after"]==after,"input-whole-data-and-shared-Version")
   need(witness["relationship_after"]==relations(ids,versions),"input-witness-complete-relations")
   counts["input_version_witnesses"]+=1
   witness_ledger.append({"target":role,"versions_before":old,"versions_after":versions.copy(),"physical_and_logical_unchanged":True,"released_empty_alias":True})
  need(row["inputs_after_all_witness_releases"]=={n:with_version(before[n],versions[n]) for n in ROLES},"input-final-release-whole-snapshot")
  if out["numel"]==0:counts["empty_outputs"]+=1
  noncanonical=sum(x>1 for x in physical) if out["dtype"]=="torch.bool" else None
  if spec["label"].startswith("rawBool") or spec["label"]=="scalar/rawBool":
   counts["raw_bool_cases"]+=1;counts["raw_bool_noncanonical_output_bytes"]+=noncanonical
  entry.update(output_shape=out["shape"],output_strides=out["strides"],output_dtype=out["dtype"],output_initial_version=0,output_storage_bytes=out["storage_bytes"],output_storage_offset_bytes=0,layout=layout,selected_words=len(selection),raw_bool_noncanonical_output_bytes=noncanonical,fresh_output_all_three=True,input_identities=ids,input_version_witnesses=witness_ledger,release_order=release,surviving_alias_matches_whole_mutation=True,initial_output=out)
  if details:entry["coordinate_selection"]=selection
  entries.append(entry)
 return {"counts":counts,"cases":entries}
def set_output_bytes(row,raw):
 out=row["output"];out["physical_hex"]=raw.hex()
 out["logical_hex"]=b"".join(word(out,ix)[0] for ix in coords(out["shape"])).hex()
def controls(base,recipes):
 definitions=[]
 def add(name,edit):definitions.append((name,edit))
 add("missing_original_case",lambda rs:rs.pop())
 add("reordered_original_cases",lambda rs:rs.__setitem__(slice(0,2),[rs[1],rs[0]]))
 add("changed_original_recipe",lambda rs:rs[0]["spec"].__setitem__("label","changed"))
 add("missing_snapshot_field",lambda rs:rs[0]["output"].pop("base_is_none"))
 add("extra_snapshot_field",lambda rs:rs[0]["output"].__setitem__("extra",0))
 add("normalized_selected_raw_Bool",lambda rs:set_output_bytes(rs[24],bytes(1 if x else 0 for x in bytes.fromhex(rs[24]["output"]["physical_hex"]))))
 def wrong_truth(rs):
  row=rs[25];parts=[]
  for ix in coords(row["output"]["shape"]):
   cond=word(row["before"]["condition"],ix)[0][0]
   parts.append(word(row["before"]["self" if cond==1 else "other"],ix)[0])
  set_output_bytes(row,b"".join(parts))
 add("condition_nonzero_incorrectly_equals_one",wrong_truth)
 add("NaN_payload_changed",lambda rs:set_output_bytes(rs[41],bytes.fromhex("3512c07f")))
 def c_layout(rs):
  out=rs[1]["output"];logical=bytes.fromhex(out["logical_hex"]);out["strides"]=cstrides(out["shape"]);out["contiguous"]=True
  set_output_bytes(rs[1],dense_physical(out["shape"],out["strides"],out["element_width"],logical))
 add("transposed_dense_output_forced_C",c_layout)
 add("empty_permutation_output_forced_C",lambda rs:rs[39]["output"].__setitem__("strides",[6,3,1]))
 add("initial_output_Version_one",lambda rs:rs[0]["output"].__setitem__("version",1))
 add("output_aliases_an_input_Storage",lambda rs:rs[0]["output_relationship"]["self"].__setitem__("same_storage",True))
 add("input_changed_after_operation",lambda rs:rs[0]["input_after"]["self"].__setitem__("version",1))
 add("empty_output_fill_fails_to_advance_Version",lambda rs:rs[37]["output_after_mutation"].__setitem__("version",0))
 add("output_alias_different_Storage",lambda rs:rs[0]["output_alias_relationship"].__setitem__("same_storage",False))
 add("output_alias_same_Tensor",lambda rs:rs[0]["output_alias_relationship"].__setitem__("same_tensor",True))
 add("empty_input_fill_fails_to_advance_Version",lambda rs:rs[0]["input_version_witnesses"][0]["alias_after"].__setitem__("version",0))
 add("shared_input_Version_does_not_propagate",lambda rs:rs[31]["input_version_witnesses"][0]["inputs_after"]["self"].__setitem__("version",0))
 add("input_final_release_changed_Version",lambda rs:rs[0]["inputs_after_all_witness_releases"]["self"].__setitem__("version",2))
 add("output_survivor_changed_Version",lambda rs:rs[0]["output_survivor"].__setitem__("version",0))
 add("release_order_reversed",lambda rs:rs[0].__setitem__("release_order","alias_then_output"))
 add("constructor_refusal_relabelled_operator",lambda rs:rs[40].__setitem__("stage","operator"))
 add("operator_refusal_message_changed",lambda rs:rs[44].__setitem__("message","changed"))
 add("input_relationship_wrong_identity",lambda rs:rs[30]["input_relationship"]["condition--self"].__setitem__("same_tensor",False))
 add("logical_bytes_not_from_physical",lambda rs:rs[0]["output"].__setitem__("logical_hex","00"*rs[0]["output"]["storage_bytes"]))
 add("dtype_element_width_wrong",lambda rs:rs[0]["output"].__setitem__("element_width",8))
 add("storage_byte_length_wrong",lambda rs:rs[0]["output"].__setitem__("storage_bytes",25))
 add("input_snapshot_offset_in_elements_not_bytes",lambda rs:rs[3]["before"]["other"].__setitem__("storage_offset",2))
 add("noncanonical_source_Bool_canonicalized",lambda rs:rs[24]["before"]["self"].__setitem__("physical_hex","01"*65))
 add("input_witness_target_order_wrong",lambda rs:rs[0]["input_version_witnesses"][0].__setitem__("target","self"))
 add("output_fill_return_identity_false",lambda rs:rs[0].__setitem__("fill_returns_same_alias",False))
 add("input_fill_return_identity_false",lambda rs:rs[0]["input_version_witnesses"][0].__setitem__("fill_returns_same_tensor",False))
 results=[]
 for name,edit in definitions:
  mutated=copy.deepcopy(base);edit(mutated)
  need(mutated!=base,"control-did-not-mutate:"+name)
  try:validate_rows(mutated,recipes)
  except ValueError as error:results.append({"name":name,"status":"REJECTED","reason":str(error),"mutated_rows_sha256":hashlib.sha256(canonical(mutated)).hexdigest()})
  else:raise ValueError("control-was-not-rejected:"+name)
 return results
def main():
 manifest=json.loads((ROOT/"input-manifest.json").read_bytes())
 for entry in manifest["files"]:
  raw=(ROOT/entry["path"]).read_bytes();need(pin(raw)=={k:entry[k] for k in ("bytes","sha256","git_blob_sha1")},"input-full-pin:"+entry["path"])
 recipe_raw=(ROOT/"frozen_recipes.py").read_bytes()
 namespace={"__name__":"_where162_fixed48_deterministic_recipes"}
 exec(compile(recipe_raw,"frozen_recipes.py","exec"),namespace)
 recipes=namespace["rows"]()
 observation_raw=(ROOT/"observations.jsonl").read_bytes()
 need(observation_raw.endswith(b"\n"),"original-observation-final-LF")
 rows=[json.loads(line) for line in observation_raw.splitlines()]
 result=validate_rows(rows,recipes,True)
 negatives=controls(rows,recipes)
 report={"schema":"heptatorch.where162.fixed48.actual-retained-observations-independent-analysis.v1","status":"PASS","qualification":"Local stdlib checks of existing fixed-wheel observations only; no candidate/HIA/compiler/SOURCE/native/Torch execution.","original_job_id":"1a26e90ee43-10ced-1296b","input_manifest":pin((ROOT/"input-manifest.json").read_bytes()),"observations":pin(observation_raw),"checker":pin(pathlib.Path(__file__).read_bytes()),"counts":result["counts"],"negative_record_controls":negatives,"negative_record_controls_count":len(negatives),"cases":result["cases"],"scope_boundaries":{"bounded_same_dtype_native_recipe_count":43,"outside_native_promotion_characterizations":2,"incompatible_broadcast_operator_refusals":2,"huge_empty_constructor_refusal_before_where":1,"all_reference_cases_preserved":48,"no_native_qualification":True,"no_SOURCE_qualification":True,"full_upstream_schema_closures":0,"channels_last_recipe_in_small48":False,"large_overflow_layout_formula_not_executed_by_this_checker":True,"HIA_36_parse_fixtures_are_not_semantic_kills":True,"native_Owner_trial_rollback_not_executed":True},"input_version_and_alias_scope":"135 real empty-alias mutation witnesses and 45 real output detach/fill/survivor sequences are verified by all recorded snapshots; no physical Owner instrumentation or arbitrary undisclosed alias graph is claimed."}
 raw=canonical(report);(ROOT/"analysis-report.json").write_bytes(raw)
 print(json.dumps({"status":"PASS","report":pin(raw),"counts":report["counts"],"negative_record_controls":len(negatives),"candidate_executed":False,"torch_executed":False,"source_executed":False},sort_keys=True))
if __name__=="__main__":main()
