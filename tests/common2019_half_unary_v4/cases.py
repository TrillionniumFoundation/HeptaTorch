"""Exactly eleven new outcomes for unchanged old unary-control input words."""
import copy,hashlib,json
from half_neg.cases import CASES as HALF_CASES,raw_input as half_raw
from wide_neg.cases import CASES as WIDE_CASES,raw_input as wide_raw
from typed_relu.cases import CASES as RELU_CASES,raw_input as relu_raw
OPERATIONS={11:"sqrt",12:"exp",13:"log",14:"sigmoid",15:"tanh"}
DTYPES={4:"float64",5:"float16",6:"bfloat16"}
SLOTS={4:(("wide_neg",404),("typed_relu",404)),
       5:(("half_neg",369),("typed_relu",774)),
       6:(("half_neg",370),("typed_relu",775))}
POPULATIONS={"half_neg":HALF_CASES,"wide_neg":WIDE_CASES,"typed_relu":RELU_CASES}
def require(ok,message):
    if not ok:raise ValueError(message)
def canonical(value):
    return (json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def sha(raw):return hashlib.sha256(raw).hexdigest()
require([len(HALF_CASES),len(WIDE_CASES),len(RELU_CASES)]==[371,405,776],"all original populations")
CASES=[]
for dtype,origins in SLOTS.items():
    source=copy.deepcopy(POPULATIONS[origins[0][0]][origins[0][1]]["input"])
    require(set(source)=={"dtype","shape","strides","offset","storage_count","words"}
        and source["dtype"]==dtype and source["shape"]==[2]and source["strides"]is None
        and source["offset"]==0 and source["storage_count"]==2,"exact original dense2 geometry")
    origin_rows=[]
    for group,index in origins:
        old=POPULATIONS[group][index]
        require(old["input"]==source and old.get("controls")is True
            and old["operation"]==("relu"if group=="typed_relu"else"neg"),
            "original control recipes unchanged across both groups")
        origin_rows.append(dict(group=group,index=index,name=old["name"],recipe_sha256=sha(canonical(old))))
    raw=relu_raw(source)
    require(raw==(wide_raw(source)if dtype==4 else half_raw(source)),
            "all original complete input words remain identical")
    for selector in((11,)if dtype==4 else(11,12,13,14,15)):
        CASES.append(dict(name="original-unary-control-dtype%d-op%d"%(dtype,selector),
            input=copy.deepcopy(source),opcode=3,selector=selector,operation=OPERATIONS[selector],
            origins=copy.deepcopy(origin_rows),raw_input_bytes=len(raw),raw_input_sha256=sha(raw)))
require(len(CASES)==11,"eleven actual newly implemented input-operation pairs")
CASE_SHA256=sha(canonical(CASES))
EXPECTED_LABELS={group:[(origin["index"],row["selector"])for row in CASES
    for origin in row["origins"]if origin["group"]==group]for group in POPULATIONS}
require({k:len(v)for k,v in EXPECTED_LABELS.items()}=={"half_neg":10,"wide_neg":1,"typed_relu":11},
    "exactly22 existing control positions receive new numeric successors")
def raw_input(spec):
    return relu_raw(spec)
