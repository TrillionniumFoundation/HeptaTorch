"""Every original224 literal recipe, with complete reversible provenance and no old numeric reuse."""
import math
import re
import common as C

EXPECTED=dict(cases=224,cumsum_calls=224,accepted=212,axis_errors=12,input_elements=2364,reference_snapshots=660)
FIELDS={"dim","dtype","expected_error","index","name","requires_grad","shape","storage_elements","storage_hex","storage_offset","strides"}
RANK_COUNTS={0:30,1:106,2:32,3:26,4:12,5:12,8:6}
DTYPE_COUNTS={0:106,4:106,2:12}

def validate(rows):
    C.need(type(rows) is list and len(rows)==224,"exact complete original224 population")
    census={key:0 for key in EXPECTED};names=set();ranks={};dtypes={}
    for index,spec in enumerate(rows):
        C.need(type(spec) is dict and set(spec)==FIELDS and type(spec["index"]) is int
               and spec["index"]==index and type(spec["name"]) is str and spec["name"]
               and spec["name"] not in names,"all original case fields and unique ordered identity")
        names.add(spec["name"])
        C.need(type(spec["dtype"]) is int and spec["dtype"] in DTYPE_COUNTS
               and spec["requires_grad"] is False and type(spec["dim"]) is int
               and type(spec["expected_error"]) is bool,"exact original untracked dtype/axis contract")
        shape,strides=spec["shape"],spec["strides"]
        C.need(type(shape) is list and type(strides) is list and len(shape)==len(strides)<=8
               and all(type(v) is int and 0<=v<1<<63 for v in shape+strides),"complete original rank-N geometry")
        count=math.prod(shape);rank=len(shape);width={0:4,2:8,4:8}[spec["dtype"]]
        C.need(type(spec["storage_elements"]) is int and 1<=spec["storage_elements"]<=257
               and type(spec["storage_offset"]) is int and 0<=spec["storage_offset"]<=spec["storage_elements"]
               and type(spec["storage_hex"]) is str and re.fullmatch("[0-9a-f]*",spec["storage_hex"])
               and len(spec["storage_hex"])==2*width*spec["storage_elements"],"entire original literal storage")
        if count:
            C.need(spec["storage_offset"]+sum((n-1)*s for n,s in zip(shape,strides))<spec["storage_elements"],
                   "all strided input addresses are in the declared original storage")
        C.need(spec["expected_error"] is (not (-max(rank,1)<=spec["dim"]<max(rank,1))),
               "original twelve axis refusals, including scalar axis convention")
        census["cases"]+=1;census["cumsum_calls"]+=1;census["input_elements"]+=count
        census["axis_errors"]+=int(spec["expected_error"])
        census["accepted"]+=int(not spec["expected_error"])
        census["reference_snapshots"]+=2+int(not spec["expected_error"])
        ranks[rank]=ranks.get(rank,0)+1;dtypes[spec["dtype"]]=dtypes.get(spec["dtype"],0)+1
    C.need(census==EXPECTED and ranks==RANK_COUNTS and dtypes==DTYPE_COUNTS,
           "complete original census, ranks0/1/2/3/4/5/8 and both floats plus I64")
    return census

def read(env):
    inputs=env["inputs"];config=env["config"]
    raw=inputs.bind(C.HERE/"population.json",config["local_inputs"]["population.json"])
    inverse_raw=inputs.bind(C.HERE/"population-inverse.json",config["local_inputs"]["population-inverse.json"])
    doc=C.decode(raw);inverse=C.decode(inverse_raw)
    C.need(doc["schema"]=="heptatorch.main3908.cumsum224.exact-original-specs.v1"
           and inverse["schema"]=="heptatorch.main3908.cumsum224.literal-extraction-inverse.v1"
           and doc["provenance"]["original_outer_cases_document_recovered"] is False
           and inverse["original_outer_cases_document_recovered"] is False
           and doc["provenance"]["original_case_source"]==inverse["original_case_source"]==
               config["missing_original_outer_cases_document"]
           and doc["provenance"]["original_reference"]==inverse["original_reference"]==
               config["historical_specification_source"]
           and C.identity(raw)=={k:inverse["derived_population"][k] for k in ("bytes","sha256")},
           "explicit new envelope and fixed immutable historical provenance")
    rows=doc["cases"];census=validate(rows);spans=[]
    C.need(len(inverse["mappings"])==224,"one complete reversible span for every original recipe")
    previous_end=0
    for index,row in enumerate(inverse["mappings"]):
        a,b=row["source"],row["derived"]
        C.need(row["index"]==index and row["name"]==rows[index]["name"]
               and a["byte_offset"]==a["character_offset"] and b["byte_offset"]==b["character_offset"]
               and b["byte_offset"]>=previous_end,"literal ordered ASCII span coordinates")
        span=raw[b["byte_offset"]:b["byte_offset"]+b["bytes"]]
        C.need(C.identity(span)=={k:a[k] for k in ("bytes","sha256")}==
               {k:b[k] for k in ("bytes","sha256")} and C.decode(span)==rows[index],
               "complete original specification bytes, types and binary word lexemes")
        previous_end=b["byte_offset"]+b["bytes"];spans.append(span)
    pieces=[];at=0;seen=[]
    for part in inverse["inverse_parts"]:
        if part["kind"]=="literal":
            C.need(set(part)=={"kind","character_offset","byte_offset","complete_raw"}
                   and part["character_offset"]==part["byte_offset"]==at,"complete inverse literal boundary")
            piece=part["complete_raw"].encode("ascii")
        else:
            C.need(set(part)=={"kind","index"} and part["kind"]=="derived-spec"
                   and part["index"]==len(seen),"complete inverse original-spec order")
            index=part["index"];seen.append(index);piece=spans[index]
            C.need(inverse["mappings"][index]["source"]["byte_offset"]==at,"entire original spec position")
        pieces.append(piece);at+=len(piece)
    original=b"".join(pieces)
    C.need(seen==list(range(224)) and C.identity(original)==
           {k:config["historical_specification_source"][k] for k in ("bytes","sha256")},
           "entire original reference byte inverse, not a guessed original cases envelope")
    old=C.decode(original)
    C.need([row["spec"] for row in old["rows"]]==rows,"only original specs are imported into the new population")
    return rows,dict(population=C.identity(raw),inverse=C.identity(inverse_raw),census=census,
        original_specification_source=config["historical_specification_source"],
        original_outer_cases_document_recovered=False,all_original_spec_bytes_bound=True,
        old_numerical_results_used_for_current_comparison=False)
