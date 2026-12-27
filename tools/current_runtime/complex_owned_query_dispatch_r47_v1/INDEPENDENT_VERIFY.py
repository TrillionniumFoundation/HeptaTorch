"""Independent exact-span/ABI/call/branch proof; no compiler or native execution."""
import hashlib,json,re
def _pin(s):
    b=s.encode("ascii") if isinstance(s,str) else s
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def _blocks(s):
    result={}
    for m in re.finditer(r"(?m)^block (\w+)\([^\n]*\)\n",s):
        end=s.find("\nblock ",m.end())
        if end<0:
            end=s.index("\nend\n",m.end())
        assert m.group(1) not in result
        result[m.group(1)]=s[m.start():end+1]
    return result
def verify(spec):
    before,after=spec["whole_before"],spec["whole_after"]
    assert _pin(before)==spec["before"] and _pin(after)==spec["after"]
    assert spec["name"]=="complex_command_refusal_v1"
    old='  v103:bool = bool.and(typed_truth_prior,typed_truth_other)\n'
    new=('  owned_graph_prior:bool = bool.and(typed_truth_prior,typed_truth_other)\n'
         '  owned_graph_mode:u64 = const() {"value":7}\n'
         '  owned_graph_other:bool = compare.ne(tm_mode,owned_graph_mode)\n'
         '  v103:bool = bool.and(owned_graph_prior,owned_graph_other)\n')
    assert spec["exact_edits"]==[[old,new]]
    assert before.count(old)==1 and after.count(new)==1
    assert after.replace(new,old,1)==before
    assert before.replace(old,new,1)==after
    assert before.splitlines()[0]==after.splitlines()[0]
    B,A=_blocks(before),_blocks(after)
    assert list(B)==list(A) and len(B)==35
    changed=[k for k in B if B[k]!=A[k]]
    assert changed==["typed_literal_control"]
    assert A[changed[0]].replace(new,old,1)==B[changed[0]]
    for n in B:
        assert B[n].splitlines()[0]==A[n].splitlines()[0]
    calls=lambda s:[x for x in s.splitlines() if " = call(" in x]
    transfers=lambda s:[x for x in s.splitlines() if re.match(r"  (branch |jump |ret\()",x)]
    assert calls(before)==calls(after) and len(calls(before))==35
    assert transfers(before)==transfers(after)
    count=lambda s:sum(bool(re.match(r"  (?:\w+(?::\w+)?|_) = ",x))for x in s.splitlines())
    assert (count(before),count(after))==(307,310)
    added=set(re.findall(r"(?m)^  (\w+):",after))-set(re.findall(r"(?m)^  (\w+):",before))
    assert added=={"owned_graph_prior","owned_graph_mode","owned_graph_other"}
    for name in added:
        assert len(re.findall(r"(?m)^  "+name+r":",after))==1
    # The old mask is a conjunction of inequalities against a finite set.
    # All other u64 values are the single remaining equality class.
    exempt=(0,4,6,5,2,8)
    modes=list(range(10))+[2**64-1]
    truth=[]
    for mode in modes:
        old_value=all(mode!=x for x in exempt)
        new_value=old_value and mode!=7
        assert (old_value!=new_value)==(mode==7)
        truth.append({"mode":str(mode),"before":int(old_value),"after":int(new_value)})
    assert spec["expected_delta"]=={"functions":0,"blocks":0,"instructions":3,
        "call_instructions":0,"imports":0,"external_calls":0}
    return {"status":"PASS_EXACT_COMPLEX_OWNED_QUERY_OUTER_DISPATCH_SOURCE_ONLY",
        "changed_blocks":changed,"unchanged_blocks":34,"before":spec["before"],
        "after":spec["after"],"calls_preserved":35,"branches_and_arguments_preserved":True,
        "mask_equality_classes":truth,"new_callees":[],"new_imports":[],
        "source_gate":None,"cold":None,"native":None}
