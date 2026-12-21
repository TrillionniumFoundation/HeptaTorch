"""Read every exact original spec from the explicitly derived, lossless input."""
import json
from pathlib import Path
import common as C

NAMES={12:"exp",13:"log",14:"sigmoid",15:"tanh"}
EXPECTED=dict(cases=597,forward_calls=777,backward_calls=1791,input_elements=59968,
              leaf_gradient_observations=1791,retained_gradient_observations=2331)
GROUPS={"complete422-literal-inputs":422,"empty-gradient-allocation":16,
        "every-ordered-unary-pair":80,"four-and-eight-edge-chains":20,
        "preserved-2449-tanh-inputs-vector-and-tail":27,"raw-independent-gradient-seeds":32}
RANKS={"0":251,"1":202,"2":48,"3":48,"4":48}
FIELDS={"dtype","gradient_seeds","index","logical_words","name","operations","origin",
        "requires_grad","retain_each_nonleaf","retain_graph","root_layout","shape"}
OLD_POPULATION=dict(bytes=4685651,sha256="0465dbd76b18ffdf5daa22afcf86d937a4b6951931e8b6f355dadb703601d2f3")
DERIVED=dict(bytes=7900152,sha256="9545c5b2b582a8238e364786ea4abeea17b5f98bbb1ae46b6d173059688beb7d")

def uint64(value):
    return type(value) is int and 0<=value<(1<<64)

def validate(cases):
    C.need(type(cases) is list and len(cases)==597,"all original597 cases, no sampling")
    groups={};ranks={};forward=elements=0
    for index,spec in enumerate(cases):
        C.need(type(spec) is dict and set(spec)==FIELDS and type(spec["index"]) is int
               and spec["index"]==index and spec["dtype"]==4
               and spec["requires_grad"] is True and spec["retain_each_nonleaf"] is True
               and spec["root_layout"]=="independent contiguous leaf",
               "complete original F64 AD specification")
        shape=spec["shape"]
        C.need(type(shape) is list and len(shape)<=4
               and all(type(n) is int and n>=0 for n in shape),"original rank/shape")
        count=1
        for n in shape:count*=n
        C.need(type(spec["logical_words"]) is list and len(spec["logical_words"])==count
               and all(uint64(v) for v in spec["logical_words"]),"all exact binary64 input words")
        C.need(type(spec["gradient_seeds"]) is list and len(spec["gradient_seeds"])==3
               and all(type(row) is list and len(row)==count and all(uint64(v) for v in row)
                       for row in spec["gradient_seeds"])
               and spec["retain_graph"]==[True,True,False]
               and all(type(v) is bool for v in spec["retain_graph"]),
               "all three exact independent upstream seeds and original retention flags")
        C.need(type(spec["operations"]) is list and spec["operations"]
               and all(type(op) is int and op in NAMES for op in spec["operations"]),
               "every original ordered unary operation")
        C.need(type(spec["name"]) is str and spec["name"] and type(spec["origin"]) is dict
               and spec["origin"]["group"] in GROUPS,"original complete name and origin")
        group=spec["origin"]["group"];groups[group]=groups.get(group,0)+1
        rank=str(len(shape));ranks[rank]=ranks.get(rank,0)+1
        forward+=len(spec["operations"]);elements+=count
    result=dict(cases=len(cases),forward_calls=forward,backward_calls=3*len(cases),
                input_elements=elements,leaf_gradient_observations=3*len(cases),
                retained_gradient_observations=3*forward)
    C.need(result==EXPECTED and groups==GROUPS and ranks==RANKS,"entire original population census")
    return dict(**result,groups=groups,by_rank=ranks)

def read(env):
    config=env["config"]["derived_population"];inputs=env["inputs"];producer=env["producer"]
    manifest=C.decode(inputs.bind(producer/config["manifest"]["path"],config["manifest"]["identity"]))
    proof=C.decode(inputs.bind(producer/config["proof"]["path"],config["proof"]["identity"]))
    C.need(manifest["schema"]=="heptatorch.original597.extracted-input-storage.v1"
           and manifest["old_population_identity_recreated"] is False,
           "new derived population does not claim the old missing wrapper")
    C.need(proof["schema"]=="heptatorch.original597.complete-verbatim-case-extraction.v1"
           and proof["status"]=="PASS_ALL_597_ORIGINAL_SPEC_BYTES_EXTRACTED_ONLY"
           and proof["historical_population"]==OLD_POPULATION
           and proof["historical_population_identity_recreated"] is False
           and proof["whole_original_report_inverse_verified"] is True
           and proof["all_597_original_spec_bytes_unchanged"] is True,
           "complete separately bound extraction and original report inverse")
    C.need(manifest["parts"]==config["parts"] and len(manifest["parts"])==9
           and manifest["logical_blob_created"] is False
           and {k:manifest["logical_identity"][k] for k in ("bytes","sha256")}==DERIVED,
           "all nine bounded derived input pieces")
    parts=[];offset=0
    for i,pin in enumerate(manifest["parts"]):
        C.need(pin["ordinal"]==i and pin["byte_offset"]==pin["character_offset"]==offset
               and 0<pin["bytes"]<=900000,"contiguous original ASCII fragment ranges")
        raw=inputs.bind(env["G"].relative(producer,pin["path"]),{k:pin[k] for k in ("bytes","sha256")})
        C.need(raw.isascii(),"exact source byte/character correspondence")
        parts.append(raw);offset+=len(raw)
    raw=b"".join(parts);parts.clear()
    C.need(C.identity(raw)==DERIVED and offset==DERIVED["bytes"],"complete exact derived population bytes/EOF")
    unsafe=0
    def integer(token):
        nonlocal unsafe
        value=int(token)
        if abs(value)>9007199254740991:unsafe+=1
        return value
    def pairs(items):
        value={}
        for key,item in items:
            C.need(key not in value,"no duplicate original population field")
            value[key]=item
        return value
    def reject(token):raise ValueError("non-integer numerical token in literal spec: "+token)
    value=json.loads(raw,parse_int=integer,parse_float=reject,parse_constant=reject,object_pairs_hook=pairs)
    C.need(set(value)=={"schema","historical_population_identity_recreated","cases"}
           and value["schema"]=="heptatorch.current3908.original597-extracted-cases.v1"
           and value["historical_population_identity_recreated"] is False and unsafe==216851,
           "explicit derived schema and every exact unsafe integer lexeme")
    census=validate(value["cases"]);cursor=len(proof["prefix"].encode("ascii"))
    C.need(raw[:cursor]==proof["prefix"].encode("ascii") and len(proof["mapping"])==597,
           "only the explicitly declared new wrapper")
    for index,(row,spec) in enumerate(zip(proof["mapping"],value["cases"],strict=True)):
        if index:
            separator=proof["separator"].encode("ascii")
            C.need(raw[cursor:cursor+len(separator)]==separator,"exact new separator");cursor+=len(separator)
        C.need(row["index"]==index and row["derived_byte_offset"]==row["derived_character_offset"]==cursor,
               "each complete original case location")
        selected=raw[cursor:cursor+row["bytes"]]
        C.need(C.identity(selected)==row["identity"] and C.decode(selected)==spec,
               "whole original spec bytes and exact Python integer interpretation")
        cursor+=row["bytes"]
    C.need(raw[cursor:]==proof["suffix"].encode("ascii"),"complete explicit suffix and EOF")
    C.need({k:census[k] for k in ("cases","forward_calls","backward_calls","input_elements","groups","by_rank")}==
           proof["census"],"all recovered original group/rank/count fields")
    receipt=dict(schema="heptatorch.main3908.original597.derived-population-binding.v1",
        derived_identity=DERIVED,original_reference=proof["original_reference"],
        original_suite=proof["original_suite"],historical_population_expected=OLD_POPULATION,
        historical_population_identity_recreated=False,complete_extraction_proof=config["proof"]["identity"],
        unsafe_integer_lexemes=unsafe,census=census)
    return value["cases"],receipt
