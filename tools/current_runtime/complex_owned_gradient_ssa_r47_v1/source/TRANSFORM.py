"""Exact alpha rename of one new refusal result; no HIA execution."""
import hashlib
def pin(value):
    if isinstance(value,str): value=value.encode("ascii")
    return {"bytes":len(value),"sha256":hashlib.sha256(value).hexdigest()}
def _text(value):
    return value.decode("ascii") if isinstance(value,bytes) else value
def _same(value,text):
    return text.encode("ascii") if isinstance(value,bytes) else text
def _once(text,old,new):
    assert text.count(old)==1 and old!=new
    result=text.replace(old,new,1)
    assert result.count(new)==1 and result.replace(new,old,1)==text
    return result
def _check(spec):
    assert spec["schema"]=="r47.complex-owned-gradient-ssa-rename.patch.v1"
    assert spec["name"]=="complex_command_refusal_v1"
    assert pin(spec["whole_before"])==spec["before"]
    assert pin(spec["whole_after"])==spec["after"]
    assert len(spec["exact_edits"])==1
    assert _once(spec["whole_before"],*spec["exact_edits"][0])==spec["whole_after"]
def forward(body,spec):
    _check(spec);text=_text(body);assert text==spec["whole_before"]
    result=_once(text,*spec["exact_edits"][0])
    assert result==spec["whole_after"]
    return _same(body,result)
def inverse(body,spec):
    _check(spec);text=_text(body);assert text==spec["whole_after"]
    old,new=spec["exact_edits"][0];result=_once(text,new,old)
    assert result==spec["whole_before"]
    return _same(body,result)
def forward_owner(owner,spec):
    _check(spec);text=_text(owner)
    assert pin(text)=={k:spec["owner_before"][k] for k in("bytes","sha256")}
    return _same(owner,_once(text,spec["whole_before"],spec["whole_after"]))
def inverse_owner(owner,spec):
    _check(spec);text=_text(owner)
    result=_once(text,spec["whole_after"],spec["whole_before"])
    assert pin(result)=={k:spec["owner_before"][k] for k in("bytes","sha256")}
    return _same(owner,result)
