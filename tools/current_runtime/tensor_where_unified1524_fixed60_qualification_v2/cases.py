#!/usr/bin/env python3
"""Lossless original48 plus separate observed12 conversion/layout binding.

All original48 rows, recipes, projections and refusal boundaries stay unchanged.
The new12 original rows remain indexed0..11; an explicit reversible projection
uses native indices48..59. No Torch/candidate/interpreter execution occurs here.
The target1524 SOURCE/cold/native admission is separate and initially unbound.
"""
import hashlib,importlib.util,json,math,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROLES=("condition","self","other")
DTYPES={0:("torch.float32",4),1:("torch.bool",1),2:("torch.int64",8),
        4:("torch.float64",8),5:("torch.float16",2),6:("torch.bfloat16",2)}
OBS_BYTES=918723
OBS_SHA="948a2c6f7b190b8431ee4a2edee86589360caf9d4cfe9cc16dc45feb61d76ea4"
RECIPES_SHA="ea6563e7601f33dc648b4eeda953b61848ac2e79f84337e114d7ad43651324f1"
INPUTS_SHA="6f703741a6360965a9ea1f886db3c0c1025279b93f05a5dac26c1283b0e4a726"
CHECKER_SHA="e54bb5baef4aa7733e36de24819388378606233b63dbbdf4b616c7ab6f14f959"
RAW_BOOL_INDICES=tuple(range(24,32))+(43,)
PROMOTION_INDICES=(46,47)
OPERATOR_REFUSAL_INDICES=(44,45)
REFERENCE_ONLY_INDICES=(40,)
CONSTRUCTION="frombuffer bytearray -> as_strided -> detach; no clone/cast before observation"

def need(ok,message):
    if not ok:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def digest(value):return sha(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode())
def load_module(path,name,pin):
    raw=Path(path).read_bytes();need(sha(raw)==pin,"complete fixed support "+str(path))
    spec=importlib.util.spec_from_file_location(name,path);result=importlib.util.module_from_spec(spec)
    sys.modules[name]=result;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    return result

def classify(row):
    index=row["spec"]["index"]
    if index==40:
        need(row["status"]=="REJECTED"and row["stage"]=="construction:condition"
             and row["error_type"]=="RuntimeError"and row["message"]=="numel: integer multiplication overflow"
             and row["constructed_inputs"]==row["constructed_relationship"]=={},
             "exact constructor refusal before any upstream Tensor exists")
        return "REFERENCE_ONLY_CONSTRUCTOR_BOUNDARY"
    need(row["stage"]=="operator"and set(row["before"])==set(ROLES),"complete measured operator inputs")
    if index in PROMOTION_INDICES:
        need(row["status"]=="SUCCESS"and row["spec"]["domain"]=="outside_same_dtype_native_contract"
             and row["before"]["self"]["dtype"]!=row["before"]["other"]["dtype"],
             "both actual promotion successes remain successes in the reference")
        need((row["before"]["self"]["dtype"],row["before"]["other"]["dtype"],row["output"]["dtype"])
             ==(("torch.float32","torch.float64","torch.float64")if index==46
                else("torch.int64","torch.float32","torch.float32")),"exact two observed promotion pairs")
        return "PROMOTION_NUMERICAL_COMPARISON"
    if index in OPERATOR_REFUSAL_INDICES:
        need(row["status"]=="REJECTED"and row["error_type"]=="RuntimeError", "exact original broadcast refusal")
        return "MATCHED_BROADCAST_REFUSAL"
    need(row["status"]=="SUCCESS"and row["spec"]["domain"]=="bounded_candidate"
         and row["output"]["dtype"]==row["before"]["self"]["dtype"]==row["before"]["other"]["dtype"],
         "same-dtype finite numerical comparison")
    return "SAME_DTYPE_NUMERICAL_COMPARISON"

def project_spec(spec):
    need(type(spec)is dict and set(spec)=={"index","label","condition","self","other","domain",
         "operation","observations_only"}and spec["operation"]=="where.self"and spec["observations_only"]is True,
         "entire frozen original recipe schema")
    result=dict(index=spec["index"],operation="where.self",
      category="rawBool_layout_tail_cross"if spec["index"]in RAW_BOOL_INDICES else spec["label"],
      bindings={},construction={},details=dict(original_spec_sha256=digest(spec),
      original_label=spec["label"],original_domain=spec["domain"]))
    for role in ROLES:
        g=spec[role]
        if set(g)=={"identity_of"}:
            parent=g["identity_of"]
            need(parent in ROLES[:ROLES.index(role)]and parent in result,
                 "same Tensor references an already constructed original role")
            result[role]=dict(result[parent]);result["bindings"][role]={"kind":"same","of":parent}
        else:
            need(set(g)=={"dtype","shape","strides","storage_offset_elements","requires_grad",
                 "backing_hex","backing_bytes","backing_sha256","construction"}
                 and g["dtype"]in DTYPES and g["requires_grad"]is False and g["construction"]==CONSTRUCTION,
                 "original physical constructor fields; no cast or normalization")
            raw=bytes.fromhex(g["backing_hex"]);width=DTYPES[g["dtype"]][1]
            need(raw.hex()==g["backing_hex"]and len(raw)==g["backing_bytes"]and sha(raw)==g["backing_sha256"]
                 and len(raw)%width==0,"entire original physical backing")
            shape=g["shape"];strides=g["strides"];offset=g["storage_offset_elements"]
            need(type(shape)is list and type(strides)is list and len(shape)==len(strides)<=64
                 and all(type(n)is int and 0<=n<=262144 for n in shape)
                 and all(type(n)is int and 0<=n<2**63 for n in strides)
                 and type(offset)is int and 0<=offset<2**63,"exact public geometry domain")
            count=math.prod(shape);need(count<=16777216 and offset*width<=1073741824,"original bounded geometry")
            if count:
                end=offset+sum((n-1)*s for n,s in zip(shape,strides))+1
                need(end*width<=len(raw),"all original addressed input bytes exist")
            result[role]=dict(dtype=g["dtype"],shape=list(shape),strides=list(strides),offset=offset,
                              storage_elements=len(raw)//width,physical_hex=raw.hex())
            result["bindings"][role]={"kind":"new"}
        result["construction"][role]="as_strided"
    return result

def project_row(original,line_sha256):
    scope=classify(original)
    if scope=="REFERENCE_ONLY_CONSTRUCTOR_BOUNDARY":return None
    projected=dict(original,spec=project_spec(original["spec"]),original_spec=original["spec"],
      original_record_line_sha256=line_sha256,qualification_scope=scope)
    for role in ROLES:
        g=projected["spec"][role];s=original["before"][role];name,width=DTYPES[g["dtype"]]
        need(s["dtype"]==name and s["element_width"]==width and s["shape"]==g["shape"]
             and s["strides"]==g["strides"]and s["storage_offset"]==g["offset"]*width
             and s["physical_hex"]==g["physical_hex"]and s["storage_bytes"]==g["storage_elements"]*width,
             "wire projection matches actual complete original input without changing any word")
    need(recover_row(projected)==original,"entire original observation restored after reversible projection")
    return projected

def recover_previous_row(projected):
    need(set(projected)>=set(("original_spec","original_record_line_sha256","qualification_scope","spec")),
         "explicit original/projection fields")
    need(projected["spec"]==project_spec(projected["original_spec"]),"exact reversible geometry projection")
    result={k:v for k,v in projected.items()if k not in("original_spec","original_record_line_sha256","qualification_scope")}
    result["spec"]=projected["original_spec"]
    need(classify(result)==projected["qualification_scope"],"scope classification cannot be relabelled")
    return result

def bind_previous48(raw,*,verify_observation=True):
    need(type(raw)is bytes and len(raw)==OBS_BYTES and sha(raw)==OBS_SHA and raw.endswith(b"\n"),
         "entire original actual fixed48 observation bytes")
    lines=raw.splitlines(keepends=True);need(len(lines)==48 and all(line.endswith(b"\n")for line in lines),
         "all48 complete original rows in order")
    original=[json.loads(line)for line in lines]
    recipes=load_module(HERE/"reference/frozen-recipes.py","where48_original_recipes",RECIPES_SHA).rows()
    inputs_raw=(HERE/"reference/original-inputs.json").read_bytes()
    need(sha(inputs_raw)==INPUTS_SHA and json.loads(inputs_raw)["cases"]==recipes
         and len(recipes)==48 and [r["spec"]for r in original]==recipes,"entire frozen recipe denominator/order")
    measured=None
    if verify_observation:
        checker=load_module(HERE/"reference/record_checker.py","where48_original_positive_checker",CHECKER_SHA)
        # Positive binding only. The original32 negative records are history,
        # not rerun or inherited as new qualification.
        measured=checker.validate_rows(original,recipes,details=False)["counts"]
    entries=[];projected=[]
    for index,(row,line)in enumerate(zip(original,lines)):
        need(row["spec"]["index"]==index,"exact frozen case index")
        current=project_row(row,sha(line));projected.append(current)
        entries.append(dict(index=index,reference_status=row["status"],reference_stage=row["stage"],
          original_record_line_sha256=sha(line),original_spec_sha256=digest(row["spec"]),
          qualification_scope=classify(row),projected_spec_sha256=None if current is None else digest(current["spec"])))
    counts={name:sum(e["qualification_scope"]==name for e in entries)for name in(
      "SAME_DTYPE_NUMERICAL_COMPARISON","MATCHED_BROADCAST_REFUSAL","PROMOTION_NUMERICAL_COMPARISON",
      "REFERENCE_ONLY_CONSTRUCTOR_BOUNDARY")}
    need(list(counts.values())==[43,2,2,1],"explicit43 same-dtype+2 broadcast+2 promotion+1 constructor; original reference unchanged")
    successful=[p for p in projected if p is not None and p["qualification_scope"]in("SAME_DTYPE_NUMERICAL_COMPARISON","PROMOTION_NUMERICAL_COMPARISON")]
    plan=dict(reference_cases=48,reference_success=45,reference_rejected=3,native_case_processes=47,
      numerical_success_cases=45,same_dtype_numerical_success_cases=43,promotion_numerical_success_cases=2,
      matching_broadcast_refusals=2,unsupported_promotion_refusals=0,
      reference_only_constructor_cases=1,protocol_processes=1,planned_native_processes=48,
      output_elements=sum(p["output"]["numel"]for p in successful),
      maximum_output_numel=max(p["output"]["numel"]for p in successful),
      non_C_numerical_outputs=sum(not p["output"]["contiguous"]for p in successful),
      empty_numerical_outputs=sum(p["output"]["numel"]==0 for p in successful),
      input_public_references=sum(sum(g["kind"]=="new"for g in p["spec"]["bindings"].values())for p in projected if p is not None),
      by_bindings={},release_orders={name:sum(p["release_order"]==name for p in successful)
        for name in("alias_then_output","output_then_alias")},reference_snapshot_count=1587,
      planned_native_snapshot_comparisons=45*43+2*9,planned_counts_are_actual_results=False)
    for p in projected:
        if p is not None:
            key=json.dumps(p["spec"]["bindings"],sort_keys=True,separators=(",",":"))
            plan["by_bindings"][key]=plan["by_bindings"].get(key,0)+1
    need(plan["output_elements"]==932 and plan["maximum_output_numel"]==130
         and plan["non_C_numerical_outputs"]==12 and plan["empty_numerical_outputs"]==3
         and plan["input_public_references"]==138 and plan["planned_native_snapshot_comparisons"]==1953,
         "complete fixed reference finite census")
    return dict(original=original,projected=projected,entries=entries,plan=plan,measured_reference_counts=measured)


# The original fixed48 binder above is retained whole as bind_previous48.
# The next12 rows are a separate immutable observation corpus. Their original
# case indices remain 0..11 inside original_spec; only the public execution
# projection uses consecutive indices48..59. Recovery restores each whole row.
CONVERSION_OBS_BYTES=231498
CONVERSION_OBS_SHA="d176c422deb67d8a79ebf4683165010f14ea0d4835f3c9dd0a59ec8e7429dad6"
CONVERSION_RECIPES_SHA="91b0f1e5c5ce065dfebc98b19bb3b11fcd215d4d1f6ff1ca70c0da3c2754f519"
CONVERSION_INPUTS_SHA="8da243269f55ec159887db094d9cd7f3a55eb311571c05d9eb996dfdaff1c928"
CONVERSION_CANONICAL_BYTES=15530
CONVERSION_CANONICAL_SHA="01453e41618e1bade5d4811e9feab49499b62b9de6175cc2dfe7a134e52b96ca"
CONVERSION_DOMAIN="new_conversion_layout_observation_only"
CONVERSION_NATIVE_INDICES=tuple(range(48,60))
CONVERSION_PROJECTION_FIELDS=("original_spec","original_record_line_sha256",
    "qualification_scope","reference_corpus","reference_case_index")

def conversion_classify(row):
    spec=row["spec"];index=spec["index"]
    need(type(index)is int and 0<=index<12 and spec["domain"]==CONVERSION_DOMAIN
         and spec["operation"]=="where.self"and spec["observations_only"]is True,
         "entire measured conversion12 recipe domain and original local index")
    need(row["status"]=="SUCCESS"and row["stage"]=="operator"
         and set(row["before"])==set(ROLES),"all12 are actual upstream operator successes")
    source,target=("torch.float32","torch.float64")if index<6 else("torch.int64","torch.float32")
    expected=(target,source,target)if index%6==2 else(source,target,target)
    need((row["before"]["self"]["dtype"],row["before"]["other"]["dtype"],row["output"]["dtype"])==expected,
         "exact measured conversion pair and selected converted operand")
    need(row["output"]["version"]==0 and type(row["output"]["requires_grad"])is int
         and row["output"]["requires_grad"]==0,
         "actual initial Version0 and noAD in the fixed12 observations")
    need(row["release_order"]==("alias_then_output"if index%2 else"output_then_alias"),
         "all original12 release orders remain unchanged")
    return "PROMOTION_NUMERICAL_COMPARISON"

def recover_row(projected):
    if "reference_corpus"not in projected:
        return recover_previous_row(projected)
    need(projected["reference_corpus"]=="conversion12"
         and all(k in projected for k in CONVERSION_PROJECTION_FIELDS),"explicit separate conversion12 origin")
    original_spec=projected["original_spec"];index=original_spec["index"]
    need(type(index)is int and 0<=index<12
         and projected["reference_case_index"]==index,"exact original local case index")
    expected=project_spec(original_spec);expected["index"]=48+index
    need(projected["spec"]==expected,"only the explicit native index offset changes the projection")
    result={k:v for k,v in projected.items()if k not in CONVERSION_PROJECTION_FIELDS}
    result["spec"]=original_spec
    need(conversion_classify(result)==projected["qualification_scope"],
         "new promotion scope cannot be relabelled as same-dtype or refusal")
    return result

def project_conversion_row(original,line_sha256):
    scope=conversion_classify(original);index=original["spec"]["index"]
    spec=project_spec(original["spec"]);spec["index"]=48+index
    projected=dict(original,spec=spec,original_spec=original["spec"],
        original_record_line_sha256=line_sha256,qualification_scope=scope,
        reference_corpus="conversion12",reference_case_index=index)
    for role in ROLES:
        g=spec[role];s=original["before"][role];name,width=DTYPES[g["dtype"]]
        need(s["dtype"]==name and s["element_width"]==width and s["shape"]==g["shape"]
             and s["strides"]==g["strides"]and s["storage_offset"]==g["offset"]*width
             and s["physical_hex"]==g["physical_hex"]and s["storage_bytes"]==g["storage_elements"]*width,
             "every new projected original input retains all physical bytes/offsets/strides")
    need(recover_row(projected)==original,"whole new observation including all17-field snapshots restored")
    return projected

def bind(raw,conversion_raw=None,*,verify_observation=True):
    previous=bind_previous48(raw,verify_observation=verify_observation)
    need(type(conversion_raw)is bytes and len(conversion_raw)==CONVERSION_OBS_BYTES
         and sha(conversion_raw)==CONVERSION_OBS_SHA and conversion_raw.endswith(b"\n"),
         "entire separate actual12 observation stream; original48 not replaced or concatenated on disk")
    lines=conversion_raw.splitlines(keepends=True)
    need(len(lines)==12 and all(line.endswith(b"\n")for line in lines),"all12 full original records in original order")
    additional=[json.loads(line)for line in lines]
    recipes=load_module(HERE/"reference/conversion12/frozen-recipes.py",
        "where60_original_conversion12_recipes",CONVERSION_RECIPES_SHA).rows()
    inputs_raw=(HERE/"reference/conversion12/original-inputs.json").read_bytes()
    canonical=(json.dumps(recipes,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False)+"\n").encode()
    need(sha(inputs_raw)==CONVERSION_INPUTS_SHA and json.loads(inputs_raw)["cases"]==recipes
         and len(recipes)==12 and [r["spec"]for r in additional]==recipes
         and len(canonical)==CONVERSION_CANONICAL_BYTES and sha(canonical)==CONVERSION_CANONICAL_SHA,
         "complete independent premeasurement12 recipe bytes and order")
    original=list(previous["original"]);projected=list(previous["projected"]);entries=list(previous["entries"])
    origins=[dict(corpus="fixed48",reference_case_index=i,native_case_index=i,
        observations_sha256=OBS_SHA)for i in range(48)]
    for local,(row,line)in enumerate(zip(additional,lines)):
        need(row["spec"]["index"]==local,"all12 exact source indices")
        current=project_conversion_row(row,sha(line));native_index=48+local
        original.append(row);projected.append(current)
        entries.append(dict(index=native_index,reference_status=row["status"],reference_stage=row["stage"],
            original_record_line_sha256=sha(line),original_spec_sha256=digest(row["spec"]),
            qualification_scope=conversion_classify(row),projected_spec_sha256=digest(current["spec"]),
            reference_corpus="conversion12",reference_case_index=local))
        origins.append(dict(corpus="conversion12",reference_case_index=local,native_case_index=native_index,
            observations_sha256=CONVERSION_OBS_SHA))
    need(original[:48]==previous["original"]and projected[:48]==previous["projected"]
         and entries[:48]==previous["entries"],"complete original48 adapter prefix remains byte-equivalent")
    need(len(original)==len(projected)==len(entries)==len(origins)==60
         and [p["spec"]["index"]for p in projected if p is not None]==[i for i in range(60)if i!=40],
         "all60 explicit origins; only original constructor40 is reference-only")
    successful=[p for p in projected if p is not None and p["qualification_scope"]in(
        "SAME_DTYPE_NUMERICAL_COMPARISON","PROMOTION_NUMERICAL_COMPARISON")]
    plan=dict(reference_cases=60,reference_success=57,reference_rejected=3,native_case_processes=59,
        numerical_success_cases=57,same_dtype_numerical_success_cases=43,promotion_numerical_success_cases=14,
        matching_broadcast_refusals=2,unsupported_promotion_refusals=0,
        reference_only_constructor_cases=1,protocol_processes=1,planned_native_processes=60,
        output_elements=sum(p["output"]["numel"]for p in successful),
        maximum_output_numel=max(p["output"]["numel"]for p in successful),
        non_C_numerical_outputs=sum(not p["output"]["contiguous"]for p in successful),
        empty_numerical_outputs=sum(p["output"]["numel"]==0 for p in successful),
        input_public_references=sum(sum(g["kind"]=="new"for g in p["spec"]["bindings"].values())for p in projected if p is not None),
        by_bindings={},release_orders={name:sum(p["release_order"]==name for p in successful)
            for name in("alias_then_output","output_then_alias")},
        reference_snapshot_count=2007,original48_reference_snapshot_count=1587,
        additional12_reference_snapshot_count=420,planned_native_snapshot_comparisons=57*43+2*9,
        planned_counts_are_actual_results=False,original48_cases=48,additional_conversion_cases=12,
        original48_plan=previous["plan"],new_conversion_native_indices=list(CONVERSION_NATIVE_INDICES),
        original_reference_files_unchanged=True)
    for p in projected:
        if p is not None:
            key=json.dumps(p["spec"]["bindings"],sort_keys=True,separators=(",",":"))
            plan["by_bindings"][key]=plan["by_bindings"].get(key,0)+1
    need(plan["output_elements"]==1004 and plan["maximum_output_numel"]==130
         and plan["non_C_numerical_outputs"]==18 and plan["empty_numerical_outputs"]==5
         and plan["input_public_references"]==174 and plan["planned_native_snapshot_comparisons"]==2469
         and plan["release_orders"]=={"alias_then_output":29,"output_then_alias":28},
         "exact retained48 plus observed12 finite census; no extra optional cases")
    need(sum(p["qualification_scope"]=="SAME_DTYPE_NUMERICAL_COMPARISON"for p in successful)==43
         and sum(p["qualification_scope"]=="PROMOTION_NUMERICAL_COMPARISON"for p in successful)==14,
         "43 unchanged same-dtype plus2 original and12 newly observed promotions")
    return dict(original=original,projected=projected,entries=entries,plan=plan,origins=origins,
        measured_reference_counts=previous["measured_reference_counts"],
        original48_plan=previous["plan"],separate_conversion_observations_sha256=CONVERSION_OBS_SHA)

def original_only_record(bound,index):
    row=bound["original"][index];entry=bound["entries"][index]
    need(entry["qualification_scope"]=="REFERENCE_ONLY_CONSTRUCTOR_BOUNDARY", "one explicit reference-only row")
    return dict(index=index,reference_status=row["status"],reference_stage=row["stage"],
      qualification_scope=entry["qualification_scope"],native_executed=False,native_status=None,
      reference_error_type=row["error_type"],reference_message=row["message"],
      original_record_line_sha256=entry["original_record_line_sha256"],
      original_spec_sha256=entry["original_spec_sha256"],process=None,status="REFERENCE_ONLY_NOT_QUALIFIED")
