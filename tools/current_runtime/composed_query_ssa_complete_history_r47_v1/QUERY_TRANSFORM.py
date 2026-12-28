"""Exact two-stage refusal transform and import substitution. No HIA execution."""
import hashlib
def pin(value):
    if isinstance(value,str):value=value.encode("ascii")
    return {"bytes":len(value),"sha256":hashlib.sha256(value).hexdigest()}
def _text(value):
    return value.decode("ascii") if isinstance(value,bytes) else value
def _same_type(value,text):
    return text.encode("ascii") if isinstance(value,bytes) else text
def _once(text,old,new):
    assert text.count(old)==1
    out=text.replace(old,new,1)
    assert out.count(new)==1 and out.replace(new,old,1)==text
    return out
def _check(spec):
    assert spec["schema"]=="r47.complex-owned-query-gradient-dispatch.patch.v2"
    assert spec["name"]=="complex_command_refusal_v1"
    assert pin(spec["whole_base"])==spec["base"]
    assert pin(spec["whole_before"])==spec["before"]
    assert pin(spec["whole_after"])==spec["after"]
    assert len(spec["frozen_mode7"]["exact_edits"])==len(spec["exact_edits"])==1
    a,b=spec["frozen_mode7"]["exact_edits"][0]
    assert _once(spec["whole_base"],a,b)==spec["whole_before"]
    c,d=spec["exact_edits"][0]
    assert _once(spec["whole_before"],c,d)==spec["whole_after"]
    assert len(spec["owner_import_edits"])==1
def forward(body,spec,from_stage="base"):
    _check(spec)
    assert from_stage in("base","mode7")
    text=_text(body)
    expected=spec["whole_base"] if from_stage=="base" else spec["whole_before"]
    assert text==expected
    if from_stage=="base":
        text=_once(text,*spec["frozen_mode7"]["exact_edits"][0])
    text=_once(text,*spec["exact_edits"][0])
    assert text==spec["whole_after"]
    return _same_type(body,text)
def inverse(body,spec,to_stage="base"):
    _check(spec)
    assert to_stage in("base","mode7")
    text=_text(body);assert text==spec["whole_after"]
    a,b=spec["exact_edits"][0];text=_once(text,b,a)
    if to_stage=="base":
        a,b=spec["frozen_mode7"]["exact_edits"][0];text=_once(text,b,a)
    assert text==(spec["whole_base"] if to_stage=="base" else spec["whole_before"])
    return _same_type(body,text)
def forward_owner(owner,spec,from_stage="base"):
    _check(spec)
    assert from_stage in("base","mode7")
    text=_text(owner)
    before=spec["whole_base"] if from_stage=="base" else spec["whole_before"]
    text=_once(text,before,spec["whole_after"])
    text=_once(text,*spec["owner_import_edits"][0])
    return _same_type(owner,text)
def inverse_owner(owner,spec,to_stage="base"):
    _check(spec)
    assert to_stage in("base","mode7")
    text=_text(owner)
    a,b=spec["owner_import_edits"][0];text=_once(text,b,a)
    before=spec["whole_base"] if to_stage=="base" else spec["whole_before"]
    text=_once(text,spec["whole_after"],before)
    return _same_type(owner,text)
