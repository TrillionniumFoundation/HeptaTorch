"""Exact whole-function transform; does not execute HIA or native code."""
import hashlib
def pin(value):
    if isinstance(value,str):
        value=value.encode("ascii")
    return {"bytes":len(value),"sha256":hashlib.sha256(value).hexdigest()}
def _check(spec):
    assert spec["schema"]=="r47.complex-owned-query-dispatch.patch.v1"
    assert spec["name"]=="complex_command_refusal_v1"
    assert pin(spec["whole_before"])==spec["before"]
    assert pin(spec["whole_after"])==spec["after"]
    assert len(spec["exact_edits"])==1
    a,b=spec["exact_edits"][0]
    assert spec["whole_before"].count(a)==1
    assert spec["whole_after"].count(b)==1
    assert spec["whole_before"].replace(a,b,1)==spec["whole_after"]
    assert spec["whole_after"].replace(b,a,1)==spec["whole_before"]
def forward(body,spec):
    _check(spec)
    was_bytes=isinstance(body,bytes)
    text=body.decode("ascii") if was_bytes else body
    assert text==spec["whole_before"] and pin(text)==spec["before"]
    a,b=spec["exact_edits"][0]
    assert text.count(a)==1
    result=text.replace(a,b,1)
    assert result==spec["whole_after"] and pin(result)==spec["after"]
    return result.encode("ascii") if was_bytes else result
def inverse(body,spec):
    _check(spec)
    was_bytes=isinstance(body,bytes)
    text=body.decode("ascii") if was_bytes else body
    assert text==spec["whole_after"] and pin(text)==spec["after"]
    a,b=spec["exact_edits"][0]
    assert text.count(b)==1
    result=text.replace(b,a,1)
    assert result==spec["whole_before"] and pin(result)==spec["before"]
    return result.encode("ascii") if was_bytes else result
