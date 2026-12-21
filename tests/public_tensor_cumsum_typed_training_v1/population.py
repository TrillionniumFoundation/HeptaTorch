"""Exact old30 and new92 case specifications; no numerical expected values."""
import re

WIDTHS = {0:4, 4:8}
DTYPES = {0:"float32", 4:"float64"}
EXPECTED_FAILURES = {
    "mutated-saved-exp-parent":("backward",5,"RuntimeError"),
    "invalid-dimension-1":("scan",2,"IndexError"),
    "invalid-dimension--2":("scan",2,"IndexError"),
    "implicit-nonscalar":("backward",2,"RuntimeError"),
}
BASE_FIELDS = {
    "id","dtype","shape","words","parent","scans","input_stride","seed_stride",
    "seed_words","implicit_seed","retain_intermediates","release_intermediate_indexes",
    "repeats","clear_after","sum_after","mutate_saved_output","expected_reference_failure",
}
OPTIONAL_FIELDS = {"expected_native_status","required_raw_incoming_passthrough"}

def need(value,message):
    if not value:
        raise ValueError("typed cumsum population: "+message)

def count(shape):
    need(type(shape) is list and len(shape)<=4
         and all(type(x) is int and 0<=x<=16 for x in shape),"finite exact rank0..4 shape")
    value=1
    for size in shape:
        value*=size
    need(value<=128,"finite complete fixture, without raising a runtime bound")
    return value

def word_bytes(words,code):
    need(type(code) is int and code in WIDTHS and type(words) is list,
         "explicit genuine binary32 or binary64 word list")
    width=WIDTHS[code]
    need(all(type(word) is str and re.fullmatch("[0-9a-f]{"+str(2*width)+"}",word)
             for word in words),"complete unsigned IEEE word notation")
    return b"".join(int(word,16).to_bytes(width,"little") for word in words)

def physical_literal(words,shape,strides,code):
    """Index fixture words without floating conversion or tensor arithmetic."""
    logical=word_bytes(words,code);numel=count(shape);width=WIDTHS[code]
    need(len(logical)==numel*width,"all and only original logical words")
    if strides is None:
        return logical,list(shape),None
    need(type(strides) is list and len(strides)==len(shape)
         and all(type(x) is int and 0<=x<=128 for x in strides),"finite explicit element strides")
    span=0 if numel==0 else 1+sum((size-1)*stride for size,stride in zip(shape,strides))
    need(span<=128,"finite original storage span")
    raw=bytearray(span*width);seen=set()
    for linear in range(numel):
        rest=linear;offset=0
        for size,stride in reversed(list(zip(shape,strides))):
            offset+=(rest%size)*stride
            rest//=size
        need(offset not in seen,"fixture layout is nonoverlapping")
        seen.add(offset)
        raw[offset*width:(offset+1)*width]=logical[linear*width:(linear+1)*width]
    return bytes(raw),[span],list(strides)

def validate(plan):
    need(type(plan) is dict and plan["reference_executed"] is False
         and plan["native_executed"] is False and plan["original224_replaced"] is False,
         "planned population is not an observed oracle")
    rows=plan["cases"]
    need(type(rows) is list and len(rows)==92,"complete fixed92 population")
    names=[];counts={0:0,4:0};failures=[];singletons=[]
    for index,row in enumerate(rows):
        need(type(row) is dict and BASE_FIELDS<=set(row)
             and set(row)<=BASE_FIELDS|OPTIONAL_FIELDS,"whole explicit original case fields")
        name=row["id"];code=row["dtype"]
        need(type(name) is str and name and name not in names,"unique complete case ID")
        names.append(name);need(type(code) is int and code in WIDTHS,"exact dtype")
        counts[code]+=1;n=count(row["shape"])
        need(len(word_bytes(row["words"],code))==n*WIDTHS[code],"whole input population")
        need(row["parent"] in ("leaf","clone","neg","exp","square","sum")
             and type(row["scans"]) is list and 1<=len(row["scans"])<=2
             and all(type(dim) is int and -(1<<63)<=dim<(1<<63) for dim in row["scans"]),
             "source-owned existing parent and complete signed axis sequence")
        for key in ("implicit_seed","retain_intermediates","clear_after","sum_after",
                    "mutate_saved_output","expected_reference_failure"):
            need(type(row[key]) is bool,"exact bool "+key)
        need(type(row["repeats"]) is int and row["repeats"] in (1,2)
             and row["retain_intermediates"] is True and row["clear_after"] is True,
             "explicit first-order repeat and clear lifecycle")
        need(type(row["release_intermediate_indexes"]) is list
             and len(set(row["release_intermediate_indexes"]))==len(row["release_intermediate_indexes"])
             and all(type(i) is int and 0<=i<len(row["scans"])-1
                     for i in row["release_intermediate_indexes"]),
             "only an already consumed public intermediate can be released")
        expected_n=1 if row["parent"]=="sum" or row["sum_after"] else n
        if row["implicit_seed"]:
            need(row["seed_words"] is None and row["seed_stride"] is None,"explicit absent seed")
        else:
            need(len(word_bytes(row["seed_words"],code))==expected_n*WIDTHS[code],
                 "entire explicit seed matches output shape")
        physical_literal(row["words"],row["shape"],row["input_stride"],code)
        if row["seed_stride"] is not None:
            need(row["parent"]=="leaf" and not row["sum_after"],"strided seed exact output geometry")
            physical_literal(row["seed_words"],row["shape"],row["seed_stride"],code)
        if row["expected_reference_failure"]:
            need(name in EXPECTED_FAILURES and row["expected_native_status"]==EXPECTED_FAILURES[name][1],
                 "fixed actual native/reference refusal, never a fabricated successful value")
            failures.append(name)
        else:
            need("expected_native_status" not in row,"successful case has no refusal marker")
        if row.get("required_raw_incoming_passthrough",False):
            need(row["required_raw_incoming_passthrough"] is True and row["parent"]=="leaf"
                 and len(row["scans"])==1 and len(row["shape"])>0
                 and row["shape"][row["scans"][0]]==1 and not row["implicit_seed"],
                 "trivial positive-rank singleton requires original raw contribution")
            singletons.append(name)
    need(counts=={4:80,0:12} and failures==list(EXPECTED_FAILURES)
         and len(singletons)==24 and all(row["dtype"]==4 for row in rows[:80])
         and all(row["dtype"]==0 for row in rows[80:]),"complete exact ordered typed population")
    need(plan["counts"]==dict(total=92,F64=80,F32_extent_one=12,expected_reference_failures=4),
         "original declared census unchanged")
    return dict(cases=92,F64=80,F32_extent_one=12,expected_reference_failures=failures,
        singleton_raw_passthrough=singletons,names=names,
        first_order_only=True,original224_replaced=False,
        SOURCE_is_numeric_qualification=False)

def failure_contract(spec):
    return EXPECTED_FAILURES.get(spec["id"])
