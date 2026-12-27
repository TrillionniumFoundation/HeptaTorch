"""Independent complete-declaration census and exact block alpha-equivalence."""
import hashlib,re
NAME=r"[A-Za-z_][A-Za-z0-9_]*"
def pin(value):
    if isinstance(value,str): value=value.encode("ascii")
    return {"bytes":len(value),"sha256":hashlib.sha256(value).hexdigest()}
def typed(text,allow_discard=False):
    if not text:return []
    result=[]
    for token in text.split(","):
        if allow_discard and token.strip()=="_":
            result.append(("_",None));continue
        match=re.fullmatch(r"\s*("+NAME+r"):("+NAME+r")\s*",token)
        assert match is not None,("typed declaration",token)
        result.append(match.groups())
    return result
def split_body(body):
    if isinstance(body,bytes):body=body.decode("ascii")
    lines=body.splitlines()
    assert lines[-1]=="end"
    head=re.fullmatch(r"fn ("+NAME+r")\((.*)\) -> \((.*)\) effects\((.*)\) entry\(("+NAME+r")\)",lines[0])
    assert head is not None,lines[0]
    starts=[(i,re.fullmatch(r"block ("+NAME+r")\((.*)\)",line)) for i,line in enumerate(lines) if line.startswith("block ")]
    assert starts and all(m is not None for _,m in starts)
    names=[m[1] for _,m in starts]
    assert len(names)==len(set(names)) and head[5] in names
    blocks={}
    for j,(i,m) in enumerate(starts):
        end=starts[j+1][0] if j+1<len(starts) else len(lines)-1
        blocks[m[1]]={"line":i+1,"params":typed(m[2]),"lines":lines[i:end],"text":"\n".join(lines[i:end])+"\n"}
    # The signature and the entry parameter list spell the same binding once.
    assert typed(head[2])==blocks[head[5]]["params"],"formal/entry binding mismatch"
    return head,blocks
def declaration_census(body):
    head,blocks=split_body(body);rows=[]
    for block,B in blocks.items():
        for name,dtype in B["params"]:
            if name!="_":rows.append({"name":name,"type":dtype,"kind":"block_parameter","block":block,"line":B["line"]})
        for offset,line in enumerate(B["lines"][1:],1):
            if " = " not in line:continue
            left=line.split(" = ",1)[0].strip()
            if left.startswith("("):
                assert left.endswith(")")
                left=left[1:-1]
            for name,dtype in typed(left,allow_discard=True):
                if name!="_":rows.append({"name":name,"type":dtype,"kind":"instruction_result","block":block,"line":B["line"]+offset})
    seen={};duplicates=[]
    for row in rows:
        if row["name"] in seen:duplicates.append({"name":row["name"],"first":seen[row["name"]],"second":row})
        else:seen[row["name"]]=row
    return {"function":head[1],"formal_parameters":len(typed(head[2])),"entry_alias_policy":"signature and entry typed parameters exactly equal; count the binding once","declarations":len(rows),"unique":len(seen),"highest_distinct_index":max(0,len(seen)-1),"duplicates":duplicates,"rows":rows}
def require_unique(body):
    result=declaration_census(body)
    assert not result["duplicates"],("duplicate complete SSA declaration",result["duplicates"])
    return result
def _reject(body):
    try:require_unique(body)
    except AssertionError:return True
    return False
def negative_controls(after):
    # Each mutation introduces a real declaration collision, including collisions
    # that a result-only regex cannot observe.
    a='  ck_kind_at:u64 = int.add.wrap(ck_pointer,ck_offset)\n'
    b='  ck_kind:u64 = call(cks,ck_kind_at) {"function":"getw"}\n'
    assert after.count(a)==after.count(b)==1
    variants={
        "original_parameter_result_collision":after.replace(a,a.replace("ck_kind_at:","ck_at:"),1).replace(b,b.replace("cks,ck_kind_at","cks,ck_at"),1),
        "block_parameter_block_parameter_collision":after.replace("block cast_query_kind(ckr:readbuf,cko:mutbuf,cks:mutbuf,","block cast_query_kind(ckr:readbuf,cko:mutbuf,cgs:mutbuf,",1),
        "instruction_result_result_collision":after.replace(a,a.replace("ck_kind_at:","ck_pointer:"),1),
        "same_block_parameter_result_collision":after.replace(a,a.replace("ck_kind_at:","ckitem:"),1),
        "signature_entry_alias_mismatch":after.replace("fn complex_command_refusal_v1(csg_r:readbuf,","fn complex_command_refusal_v1(csg_bad:readbuf,",1),
    }
    out={}
    for name,body in variants.items():
        assert body!=after and _reject(body),name
        out[name]={"detected":True,"mutated_body":pin(body)}
    return out
def verify(S):
    assert S["schema"]=="r47.complex-owned-gradient-ssa-rename.patch.v1"
    before,after=S["whole_before"],S["whole_after"]
    assert pin(before)==S["before"]=={"bytes":24868,"sha256":"bcb88fc88468c99fafe5aa13a06c9eac0dfa0c9fe4073bec4da320adc0dd7e80"}
    assert pin(after)==S["after"]=={"bytes":24878,"sha256":"7be36c074cbd5ca0ad1e687e8f2f770abb0f0caf4d23523d73d04ed1d372b1aa"}
    old='  ck_at:u64 = int.add.wrap(ck_pointer,ck_offset)\n  ck_kind:u64 = call(cks,ck_at) {"function":"getw"}\n'
    new='  ck_kind_at:u64 = int.add.wrap(ck_pointer,ck_offset)\n  ck_kind:u64 = call(cks,ck_kind_at) {"function":"getw"}\n'
    assert S["exact_edits"]==[[old,new]]
    assert before.count(old)==after.count(new)==1
    assert before.replace(old,new,1)==after and after.replace(new,old,1)==before
    assert re.search(r"\bck_kind_at\b",before) is None
    hb,bb=split_body(before);ha,ab=split_body(after)
    assert hb.groups()==ha.groups() and list(bb)==list(ab)
    assert [name for name in bb if bb[name]["text"]!=ab[name]["text"]]==["cast_query_kind"]
    assert bb["cast_query_kind"]["params"]==ab["cast_query_kind"]["params"]
    assert bb["cast_query_kind"]["text"].replace(old,new,1)==ab["cast_query_kind"]["text"]
    assert re.sub(r"\bck_kind_at\b","ck_at",ab["cast_query_kind"]["text"])==bb["cast_query_kind"]["text"]
    assert bb["conj_candidate_kind"]["text"]==ab["conj_candidate_kind"]["text"]
    assert len(re.findall(r"\bck_at\b",after))==2
    assert len(re.findall(r"\bck_kind_at\b",after))==2
    bc=declaration_census(before);ac=require_unique(after)
    assert bc["declarations"]==ac["declarations"]==650
    assert bc["unique"]==649 and ac["unique"]==650
    assert len(bc["duplicates"])==1 and bc["duplicates"][0]["name"]=="ck_at"
    assert bc["duplicates"][0]["first"]["block"]=="conj_candidate_kind"
    assert bc["duplicates"][0]["first"]["kind"]=="block_parameter"
    assert bc["duplicates"][0]["second"]["block"]=="cast_query_kind"
    assert bc["duplicates"][0]["second"]["kind"]=="instruction_result"
    call_lines=lambda x:[line for line in x.splitlines() if " = call(" in line]
    calls_before=call_lines(before);calls_after=call_lines(after)
    assert len(calls_before)==len(calls_after)==43
    assert [re.sub(r"\bck_kind_at\b","ck_at",x)for x in calls_after]==calls_before
    assert before.count(" = ")==after.count(" = ")==355
    assert len(bb)==len(ab)==43
    assert [line for line in before.splitlines()if line.startswith(("  branch ","  jump ","  ret("))]==[line for line in after.splitlines()if line.startswith(("  branch ","  jump ","  ret("))]
    assert S["expected_delta"]=={"functions":0,"blocks":0,"instructions":0,"calls":0,"imports":0,"exports":0,"source_bytes":10}
    controls=negative_controls(after)
    return {"status":"PASS_EXACT_LOCAL_ALPHA_RENAME_AND_COMPLETE_DECLARATION_SOURCE_PROOF_ONLY","before":pin(before),"after":pin(after),"before_census":bc,"after_census":ac,"changed_blocks":["cast_query_kind"],"unchanged_blocks":42,"signature_unchanged":True,"effects_calls_branch_conditions_order_unchanged":True,"instructions":355,"blocks":43,"calls":43,"negative_controls":controls,"source_gate":None,"cold":None,"native":None}
