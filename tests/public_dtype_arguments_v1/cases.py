#!/usr/bin/env python3
"""Full actual-reference argument populations and independent raw scalar ABI controls."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import struct

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / "tests/public_dtype_reference_v1/cases.py"
REFERENCE_PIN = dict(bytes=20424,sha256="b0ef84cc68f1a32cdf3cdb70f81759591d931d8d6195718f22aa3c70dc83bf40")
SCALAR = ROOT / "tests/public_dtype_sysv_v1/cases.py"
SCALAR_PIN = dict(bytes=3968,sha256="98ce32bc73e77c9e62b7ba3f8f0c2bb9e242ef4059834b8b25ffb209114fbc1f")
SYMBOLS = ("heptatorch_can_cast","heptatorch_promote_types","heptatorch_dtype_bind",
           "heptatorch_dtype_keyword","heptatorch_dtype_finish")
ARITIES = (2,2,7,2,3)
MISSING, BAD, DISPATCH = 130,128,129
U64 = (1 << 64)-1


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def module(path,name,pin):
    raw = path.read_bytes()
    need(identity(raw) == pin,"entire original fixture source: "+str(path))
    spec = importlib.util.spec_from_file_location(name,path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    need(path.read_bytes() == raw,"entire original fixture source remains unchanged")
    return result


def originals():
    return (module(REFERENCE,"argument_original_public_recipes",REFERENCE_PIN),
            module(SCALAR,"argument_original_raw_recipes",SCALAR_PIN))


def tag(value):
    kind = value["kind"]
    if kind == "dtype":
        return value["id"]
    if kind == "builtin-type":
        return {"int":64,"float":65,"bool":66,"complex":67}[value["name"]]
    if kind == "object" and value["module"] == "public_dtype_observation_cases":
        name = value["name"]
        if name in {"actual.<locals>."+part for part in
                ("DtypeOverride","DtypeOverrideSubclass","DtypeNotImplemented","DtypeRaises")}:
            return DISPATCH
    return BAD


def normal(value):
    if 0 <= value < 47 or value in (BAD,DISPATCH,MISSING):
        return value
    return {64:4,65:7,66:11,67:10}.get(value,131)


def binding_expected(request):
    """Independent abstract public argument contract, never a type-promotion oracle."""
    api,npos,nkw,pos0,pos1,kw0,kw1 = request
    if api not in (0,1):
        return 255 << 32
    if npos > 2:
        return 16 << 32
    left = normal(pos0 if npos else kw0)
    if left == MISSING:
        return 17 << 32
    if left == 131:
        return 255 << 32
    if left == BAD:
        return (19 if npos else 20) << 32
    right = normal(pos1 if npos == 2 else kw1)
    if right == MISSING:
        return 18 << 32
    if right == 131:
        return 255 << 32
    if right == BAD:
        return (21 if npos == 2 else 22) << 32
    need(left < 47 or left == DISPATCH,"complete known normalized left argument")
    need(right < 47 or right == DISPATCH,"complete known normalized right argument")
    if nkw < 2-npos:
        return 255 << 32
    low = left | (right << 8) | (api << 16) | (npos << 17)
    return low | ((8 if nkw > 2-npos else 0) << 32)


def keyword_expected(npos,kind):
    if npos not in (0,1,2) or kind not in (1,2,3,4):
        return 255 << 32
    code = ((23 if npos else 0) if kind == 1 else
            (24 if npos == 2 else 0) if kind == 2 else 25 if kind == 3 else 26)
    return code << 32


def type_name(encoded):
    kind = encoded["kind"]
    if kind == "none":
        return "NoneType"
    if kind in ("type","builtin-type"):
        return "type"
    if kind == "object":
        return encoded["name"].rsplit(".",1)[-1]
    if kind == "dtype":
        return "torch.dtype"
    return kind


def actual_parse_refusal(row,code,key=None):
    recipe = row["recipe"]
    name = recipe["function"]
    names = ("from_","to") if name == "can_cast" else ("type1","type2")
    args,kwargs = row["arguments"]["args"],row["arguments"]["kwargs"]
    if code == 16:
        message = name+"() takes 2 positional arguments but "+str(len(args))+" were given"
    elif code == 17:
        message = name+'() missing 2 required positional argument: "'+names[0]+'", "'+names[1]+'"'
    elif code == 18:
        message = name+'() missing 1 required positional arguments: "'+names[1]+'"'
    elif code in (19,20,21,22):
        which = 0 if code in (19,20) else 1
        positional = code in (19,21)
        value = args[which] if positional else next(value for k,value in kwargs
            if k == dict(kind="str",value=names[which]))
        position = " (position "+str(which+1)+")" if positional else ""
        message = name+"(): argument '"+names[which]+"'"+position+" must be torch.dtype, not "+type_name(value)
    elif code in (23,24):
        message = name+"() got multiple values for argument '"+names[code-23]+"'"
    elif code == 25:
        need(type(key) is str,"actual unexpected keyword text retained")
        message = name+"() got an unexpected keyword argument '"+key+"'"
    elif code == 26:
        message = "keywords must be strings"
    else:
        raise ValueError("an actual public parse refusal is required")
    expected = dict(kind="raised",exception=dict(module="builtins",name="TypeError",
        message=message,args=[dict(kind="str",value=message)]))
    if row["outcome"] != expected:
        print(json.dumps(dict(diagnostic="complete-actual-parser-refusal-mismatch",
            code=code, key=key, expected=expected, complete_actual_record=row),
            sort_keys=True, separators=(",",":"), allow_nan=False), flush=True)
    need(row["outcome"] == expected,"complete actual Torch parser refusal and literal error fields")
    need(row["dispatch_events"] == [],"argument rejection precedes all override and mode callbacks")
    return expected


def raw_controls():
    result = []
    def add(label,symbol,args,expected):
        need(len(args) == ARITIES[symbol],"one entire raw control signature")
        result.append(dict(label=label,symbol=symbol,args=list(args),expected=expected,
                           reference_index=None,kind="independent-raw-ABI-control"))
    for api in (2,47,255,1<<32,1<<63,U64):
        add("bad-api-"+str(api),2,(api,2,0,0,1,MISSING,MISSING),255<<32)
    for api in (0,1):
        for npos in (3,4,1<<32,1<<63,U64):
            add("arity-before-tags-"+str(api)+"-"+str(npos),2,
                (api,npos,U64,U64,U64,U64,U64),16<<32)
        for bad in (47,63,68,127,131,255,1<<32,1<<63,U64):
            for npos in (0,1,2):
                for side in (0,1):
                    values = [0,1]
                    values[side] = bad
                    a,b = values
                    request = (api,npos,2-npos,a if npos else MISSING,
                               b if npos == 2 else MISSING,
                               a if not npos else MISSING,b if npos < 2 else MISSING)
                    add("invalid-tag-"+str((api,npos,side,bad)),2,request,255<<32)
        for npos in (0,1):
            add("kw-count-too-small-"+str((api,npos)),2,
                (api,npos,0,0,1,0,1),255<<32)
        for npos in (0,1,2):
            request = (api,npos,U64,0,1,0,1)
            bound = 0 | (1<<8) | (api<<16) | (npos<<17)
            add("large-keyword-count-"+str((api,npos)),2,request,(8<<32)|bound)
    for npos in (0,1,2,3,1<<32,1<<63,U64):
        for kind in (0,1,2,3,4,5,1<<32,U64):
            add("keyword-"+str((npos,kind)),3,(npos,kind),keyword_expected(npos,kind))
    for api in (0,1):
        for npos in (0,1,2):
            ordinary = 6 | (4<<8) | (api<<16) | (npos<<17)
            pending = ordinary | (8<<32)
            add("pending-needs-error-"+str((api,npos)),4,(pending,0,0),255<<32)
            for error in (1,8<<32,23<<32,24<<32,25<<32,26<<32,255<<32,U64):
                add("complete-rejects-error-"+str((api,npos,error)),4,(ordinary,error,0),255<<32)
                valid = error in (25<<32,26<<32) or error == 23<<32 and npos >= 1 or error == 24<<32 and npos == 2
                add("pending-error-"+str((api,npos,error)),4,(pending,error,0),
                    error if valid else 255<<32)
            for mode in (2,3,1<<32,1<<63,U64):
                add("bad-mode-"+str((api,npos,mode)),4,(ordinary,0,mode),255<<32)
            add("real-mode-dispatch-"+str((api,npos)),4,(ordinary,0,1),(9<<32)|ordinary)
            for side in (0,1):
                dispatched = ((DISPATCH if side == 0 else 6) |
                    ((DISPATCH if side == 1 else 4)<<8) | (api<<16) | (npos<<17))
                add("object-dispatch-"+str((api,npos,side)),4,(dispatched,0,0),(9<<32)|dispatched)
            for bit in range(19,32):
                add("reserved-bit-"+str((api,npos,bit)),4,(ordinary|(1<<bit),0,0),255<<32)
            for code in (1,7,9,16,26,255,1<<31):
                add("bad-status-"+str((api,npos,code)),4,((code<<32)|ordinary,0,0),255<<32)
            for bad in (47,64,128,130,255):
                for side in (0,1):
                    value = ((bad if side == 0 else 6) | ((bad if side == 1 else 4)<<8)
                             | (api<<16) | (npos<<17))
                    add("non-normal-bound-"+str((api,npos,bad,side)),4,(value,0,0),255<<32)
        add("bad-bound-npos-"+str(api),4,(6|(4<<8)|(api<<16)|(3<<17),0,0),255<<32)
    need(len({row["label"] for row in result}) == len(result),"all independent raw controls have unique labels")
    return result


def fixtures(rows,primary):
    reference,scalar = originals()
    recipes = reference.recipes()
    need(len(rows) == 30186 and [row["recipe"] for row in rows] == recipes,
         "all original ordered actual30186 public records")
    need(len(primary) == 4418 and all(set(row) == {"actual_index","request","packed","complete_actual_row"}
        for row in primary),"complete original actual primary records without projection")
    expected = {tuple(row["request"]):row["packed"] for row in primary}
    need(set(expected) == {(api,a,b) for api in range(2) for a in range(47) for b in range(47)},
         "all primary expected values originate in independent actual Torch calls")
    result,accounting = [],dict(original_scalar=0,public_bind=0,public_finish=0,
        public_keyword=0,Python_call_rejected_before_binding=0,public_refusal_rows=0,
        nonstring_keyword_rows_bound=0,
        actual_primary_reference_rows=4418,actual_public_reference_rows=30186)
    def add(label,symbol,args,word,index,kind):
        need(type(symbol) is int and 0 <= symbol < 5 and len(args) == ARITIES[symbol]
             and all(type(n) is int and 0 <= n <= U64 for n in args)
             and type(word) is int and 0 <= word <= U64,"complete typed u64 call and expected word")
        result.append(dict(label=label,symbol=symbol,args=list(args),expected=word,
                           reference_index=index,kind=kind))
    for index,(api,left,right) in enumerate(scalar.requests()):
        word = expected[(api,left,right)] if left < 47 and right < 47 else 1<<32
        add("original-scalar-"+str(index),api,(left,right),word,None,"original-scalar6728")
        accounting["original_scalar"] += 1
    for row in rows:
        recipe = row["recipe"]
        reference.validate_outcome(row["outcome"])
        need(row["actual_torch_executed"] is True and row["native_executed"] is False
             and row["plain_before"] == row["plain_after"],"whole actual source and ordinary-call custody")
        api = reference.FUNCTIONS.index(recipe["function"])
        names = ("from_","to") if api == 0 else ("type1","type2")
        args,kwargs = row["arguments"]["args"],row["arguments"]["kwargs"]
        npos,nkw = len(args),len(kwargs)
        if any(key["kind"] != "str" for key,value in kwargs):
            need(recipe["kind"] == "arity-keywords" and recipe["shape"] == "nonstring-key",
                 "both original nonstring-key calls retain their actual native binding order")
            accounting["nonstring_keyword_rows_bound"] += 1
        named = {key["value"]:value for key,value in kwargs if key["kind"] == "str"}
        request = (api,npos,nkw,tag(args[0]) if npos else MISSING,
            tag(args[1]) if npos > 1 else MISSING,
            tag(named[names[0]]) if names[0] in named else MISSING,
            tag(named[names[1]]) if names[1] in named else MISSING)
        bound = binding_expected(request)
        label = "actual-public-"+str(recipe["index"])
        add(label+"-bind",2,request,bound,recipe["index"],"actual-public-binding")
        accounting["public_bind"] += 1
        code = bound >> 32
        if code not in (0,8):
            actual_parse_refusal(row,code)
            accounting["public_refusal_rows"] += 1
            continue
        keyword_error,key_text = 0,None
        if code == 8:
            for key,value in kwargs:
                key_text = key["value"]
                kind = (4 if key["kind"] != "str" else
                        1 if key_text == names[0] else 2 if key_text == names[1] else 3)
                word = keyword_expected(npos,kind)
                add(label+"-keyword-"+str(accounting["public_keyword"]),3,(npos,kind),
                    word,recipe["index"],"actual-public-keyword")
                accounting["public_keyword"] += 1
                if word:
                    keyword_error = word
                    break
            need(keyword_error != 0,"pending original kwargs have a concrete first public error")
        mode = int(recipe.get("mode") is not None and recipe.get("mode") != "disabled")
        if keyword_error:
            finished = keyword_error
            actual_parse_refusal(row,keyword_error >> 32,key_text)
            accounting["public_refusal_rows"] += 1
        elif recipe["kind"] == "override" or mode:
            need(row["dispatch_events"] != [],"actual callback dispatch really occurred")
            finished = (9<<32)|(bound & 0xffffffff)
        else:
            left,right = bound & 255,(bound>>8)&255
            need(left < 47 and right < 47,"fully parsed noncallback dtype IDs")
            finished = expected[(api,left,right)]
            if recipe["kind"] == "pair":
                need((left,right) == (recipe["left_id"],recipe["right_id"]),
                     "native classifications match the actual full public recipe")
        add(label+"-finish",4,(bound,keyword_error,mode),finished,recipe["index"],"actual-public-finish")
        accounting["public_finish"] += 1
    controls = raw_controls()
    result.extend(controls)
    accounting["raw_ABI_controls"] = len(controls)
    accounting["total_native_calls_per_load"] = len(result)
    need(accounting["original_scalar"] == 6728 and accounting["public_bind"] == 30186
         and accounting["public_finish"] == 29902 and accounting["public_keyword"] == 6
         and accounting["Python_call_rejected_before_binding"] == 0
         and accounting["nonstring_keyword_rows_bound"] == 2
         and accounting["public_refusal_rows"] == 290
         and accounting["total_native_calls_per_load"] == 67344,
         "all original scalar cases and complete original public binding/refusal populations")
    wire = b"HIADARG1"+struct.pack("<Q",len(result))
    wire += b"".join(struct.pack("<9Q",row["symbol"],*(row["args"]+[0]*(7-len(row["args"]))),
                                 row["expected"]) for row in result)
    need(len(wire) == 16+72*len(result),"entire canonical little-endian foreign fixture")
    return wire,result,accounting


def decode(raw,rows):
    need(type(raw) is bytes and len(raw) == 2*len(rows)*24,
         "both complete actual C/C++ load-phase raw streams")
    phases = []
    for phase in range(2):
        observed = []
        for index,row in enumerate(rows):
            actual_phase,actual_index,value = struct.unpack_from("<3Q",raw,(phase*len(rows)+index)*24)
            need(actual_phase == phase and actual_index == index,
                 "complete ordered actual native call identity")
            need(value == row["expected"],"actual native argument/scalar mismatch: "+row["label"])
            observed.append(value)
        phases.append(observed)
    need(phases[0] == phases[1],"all words unchanged through real full unload/reload")
    return phases
