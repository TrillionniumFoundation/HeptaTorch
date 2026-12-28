"""Exact reversible three-function retained-gradient source transform."""
import hashlib
def pin(x):
    if isinstance(x,str):x=x.encode("ascii")
    return {"bytes":len(x),"sha256":hashlib.sha256(x).hexdigest()}
def once(text,before,after):
    assert before and text.count(before)==1,"unique whole preimage"
    return text.replace(before,after,1)
def row(name,S):
    found=[r for r in S["functions"] if r["name"]==name]
    assert len(found)==1
    return found[0]
def forward_function(name,body,S):
    r=row(name,S)
    assert pin(body)==r["before"] and body==r["whole_before"]
    result=body
    for e in r["exact_edits"]:result=once(result,e["before"],e["after"])
    assert result==r["whole_after"] and pin(result)==r["after"]
    return result
def inverse_function(name,body,S):
    r=row(name,S)
    assert pin(body)==r["after"] and body==r["whole_after"]
    result=body
    for e in reversed(r["exact_edits"]):result=once(result,e["after"],e["before"])
    assert result==r["whole_before"] and pin(result)==r["before"]
    return result
def forward_owner(name,body,S):
    assert pin(body)==S["owners"][name]["before"]
    result=body
    for r in S["functions"]:
        if r["owner"]==name:result=once(result,r["whole_before"],forward_function(r["name"],r["whole_before"],S))
    for e in S["owner_exact_edits"]:
        if e["owner"]==name:result=once(result,e["before"],e["after"])
    assert pin(result)==S["owners"][name]["after"]
    return result
def inverse_owner(name,body,S):
    assert pin(body)==S["owners"][name]["after"]
    result=body
    for e in reversed(S["owner_exact_edits"]):
        if e["owner"]==name:result=once(result,e["after"],e["before"])
    for r in reversed(S["functions"]):
        if r["owner"]==name:result=once(result,r["whole_after"],inverse_function(r["name"],r["whole_after"],S))
    assert pin(result)==S["owners"][name]["before"]
    return result
