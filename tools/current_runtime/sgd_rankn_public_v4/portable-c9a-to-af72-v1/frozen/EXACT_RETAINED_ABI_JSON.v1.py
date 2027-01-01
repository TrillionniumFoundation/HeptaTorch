"""Exact legacy indented JSON for the complete ordered retained-ABI witness.

Only complete immutable (parent, candidate) ABI tuples are memoized. Function
names remain individually encoded. This changes serialization work, not any
source/body/ABI admission or the evidence bytes.
"""
import json
def _key(signature):
    if type(signature) is not tuple or len(signature)!=3:
        raise TypeError("original three-field ABI tuple")
    for group in signature:
        if type(group) is not tuple or any(type(x) is not bytes for x in group):
            raise TypeError("original immutable byte-type ABI fields")
    return signature
def _abi(value):
    if isinstance(value,bytes):return {"bytes_hex":value.hex(),"ascii":value.decode("ascii")}
    if isinstance(value,(list,tuple)):return [_abi(x)for x in value]
    if isinstance(value,dict):return {k:_abi(v)for k,v in value.items()}
    return value
def encode_all_retained(before,after,ordered_names):
    names=list(ordered_names);templates={};pieces=[];hits=0
    for name in names:
        if type(name) is not str:raise TypeError("exact function name string")
        key=(_key(before[name]),_key(after[name]))
        if key not in templates:
            row={"name":"","parent":_abi(key[0]),"candidate":_abi(key[1]),"equal":True}
            raw=json.dumps(row,sort_keys=True,indent=2,allow_nan=False)
            marker='"name": ""'
            if raw.count(marker)!=1:raise AssertionError("one structural name field")
            left,right=raw.split(marker)
            templates[key]=("  "+left.replace("\n","\n  "),right.replace("\n","\n  "))
        else:hits+=1
        left,right=templates[key]
        pieces.append(left+'"name": '+json.dumps(name,ensure_ascii=True,allow_nan=False)+right)
    result=(("[\n"+",\n".join(pieces)+"\n]\n")if pieces else"[]\n").encode()
    return result,{"rows":len(names),"complete_parent_candidate_signature_pairs":len(templates),
                   "exact_signature_template_hits":hits,"each_actual_function_name_serialized":len(names),
                   "all_original_ABI_admission_checks_retained_by_caller":True}
