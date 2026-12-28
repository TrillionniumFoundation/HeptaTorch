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

import json
FIXED=[{"name":"retained_enable","before":{"bytes":6129,"sha256":"db81e07bd9dda383d4a855584f69dc59a9883a4cfc29dfd2b4da6a03e025b8da"},"after":{"bytes":9839,"sha256":"9a57d0707483c189dd5e456eab31d39fd28b020f16a2cc62a289855645a3a8e0"}},{"name":"normalization_cast_assign_r46_v1","before":{"bytes":3759,"sha256":"5ccea3e3a1bf75b3105a070e3adf202ac5fb52c09e737038ed7005806bed152b"},"after":{"bytes":3778,"sha256":"91c89aee6dd79a9485fcc4cb8f1aabf2fac25a07c87a7ca276db66772d299b50"}},{"name":"normalization_cast_add_into_r46_v1","before":{"bytes":1740,"sha256":"c2a6a04c447bef65a70c752eb145fbc80232404fe8d2dda4a66933ed41d6d664"},"after":{"bytes":2390,"sha256":"75d5cf94e5b6f085dc7c2edb2472583132e84f28b5c1129cd5baf72959c74895"}}]
def exact(text,old,new):
    assert old and text.count(old)==1,"unique independent preimage"
    return text.replace(old,new,1)
def counts(text):
    return {"instructions":len(re.findall(r"^  .+ = ",text,re.M)),"blocks":len(re.findall(r"^block ",text,re.M)),"calls":text.count(" = call(")}
def signature(line):
    h=re.fullmatch(r"fn ("+NAME+r")\((.*)\) -> \((.*)\) effects\((.*)\) (?:external\(\)|entry\("+NAME+r"\))",line)
    assert h,line
    return h[1],([t for _,t in typed(h[2])],h[3].split(",") if h[3] else [],h[4])
def check_function(body,signatures):
    head,blocks=split_body(body)
    report=require_unique(body);assert report["highest_distinct_index"]<=2047
    own_name,(_,returns,_)=signature(body.splitlines()[0])
    for name,B in blocks.items():
        env=dict(B["params"])
        for line in B["lines"][1:]:
            if " = " in line:
                left,right=line.strip().split(" = ",1)
                if left.startswith("("):assert left.endswith(")");left=left[1:-1]
                targets=typed(left,allow_discard=True)
                m=re.fullmatch(r"([a-z0-9_.]+)\(([^)]*)\)(?: (\{.*\}))?",right)
                assert m,("instruction",line)
                op,args=m[1],([] if not m[2] else m[2].split(","))
                attrs=json.loads(m[3]) if m[3] else {}
                for a in args:assert a in env,("local use",own_name,name,a,line)
                argtypes=[env[a] for a in args]
                resulttypes=[t for n,t in targets if n!="_"]
                if op=="call":
                    assert set(attrs)=={"function"} and attrs["function"] in signatures
                    ins,outs,_=signatures[attrs["function"]]
                    assert ins==argtypes,("call operands",line,ins,argtypes)
                    assert len(targets)==len(outs)
                    for (n,t),out in zip(targets,outs):assert n=="_" or t==out
                elif op=="const":
                    assert not args and set(attrs)=={"value"} and len(targets)==1
                    assert targets[0][1] in ("u64","bool")
                    value=attrs["value"]
                    assert isinstance(value,int) and not isinstance(value,bool)
                    assert 0<=value<=(1 if targets[0][1]=="bool" else 2**64-1)
                elif op.startswith("compare."):
                    assert len(args)==2 and argtypes[0]==argtypes[1] and resulttypes==["bool"] and not attrs
                elif op in ("bool.and","bool.or"):
                    assert argtypes==["bool","bool"] and resulttypes==["bool"] and not attrs
                elif op in ("bit.and","bit.or","int.add.wrap","int.add.checked","int.sub.wrap","int.sub.checked","int.mul.wrap","int.mul.checked","int.div.checked","int.rem.checked"):
                    assert argtypes==["u64","u64"] and resulttypes==["u64"] and not attrs
                elif op=="select":
                    assert len(argtypes)==3 and argtypes[0]=="bool" and argtypes[1]==argtypes[2] and resulttypes==[argtypes[1]] and not attrs
                else:raise AssertionError(("unhandled exact operator",op))
                for n,t in targets:
                    if n!="_":assert n not in env;env[n]=t
            elif line.startswith("  branch "):
                m=re.fullmatch(r"  branch ("+NAME+r") ("+NAME+r")\(([^)]*)\) ("+NAME+r")\(([^)]*)\)",line)
                assert m and env[m[1]]=="bool"
                for target,argv in [(m[2],m[3]),(m[4],m[5])]:
                    assert target in blocks
                    values=[] if not argv else argv.split(",")
                    assert [env[a] for a in values]==[t for _,t in blocks[target]["params"]],line
            elif line.startswith("  jump "):
                m=re.fullmatch(r"  jump ("+NAME+r")\(([^)]*)\)",line);assert m and m[1] in blocks
                values=[] if not m[2] else m[2].split(",")
                assert [env[a] for a in values]==[t for _,t in blocks[m[1]]["params"]],line
            elif line.startswith("  ret("):
                m=re.fullmatch(r"  ret\(([^)]*)\)",line);assert m
                values=[] if not m[1] else m[1].split(",")
                assert [env[a] for a in values]==returns,line
            else:raise AssertionError(("unhandled body line",line))
    return report
def verify(S,E):
    assert S["schema"]=="r47.complex-tocopy-retained-gradient.patch.v1"
    assert S["parent_source_index"]["sha256"]=="41fabec959d6eb9a622b35895c9927d1c51a04d32f29ca171c6b5a9e8bb17ee0"
    assert [{k:r[k] for k in ("name","before","after")} for r in S["functions"]]==FIXED
    signatures={}
    for name,owner in E["owners"].items():
        for line in owner["whole_before"].splitlines():
            if line.startswith("fn "):
                n,sig=signature(line)
                if n in signatures:assert signatures[n]==sig
                signatures[n]=sig
    donor=E["donors"]["complex_ad_add_into_r46_v1"]
    n,sig=signature(donor["whole"].splitlines()[0]);assert n=="complex_ad_add_into_r46_v1"
    signatures[n]=sig
    reports={}
    for r in S["functions"]:
        before,after=r["whole_before"],r["whole_after"]
        assert pin(before)==r["before"] and pin(after)==r["after"]
        reconstructed=before
        for e in r["exact_edits"]:reconstructed=exact(reconstructed,e["before"],e["after"])
        assert reconstructed==after
        for e in reversed(r["exact_edits"]):reconstructed=exact(reconstructed,e["after"],e["before"])
        assert reconstructed==before
        reports[r["name"]]={"before":check_function(before,signatures),"after":check_function(after,signatures),"counts":r["counts"]}
        assert counts(before)==r["counts"]["before"] and counts(after)==r["counts"]["after"]
    rows={r["name"]:r for r in S["functions"]}
    r=rows["retained_enable"];bh,bb=split_body(r["whole_before"]);ah,ab=split_body(r["whole_after"])
    assert bh.groups()==ah.groups()
    assert set(ab)-set(bb)=={"cast_retain_select","cast_retain_bound","cast_retain_walk","cast_retain_kind","cast_retain_leaf","cast_retain_parent","cast_retain_graph","cast_retain_restore"}
    for name in bb:
        if name!="cad_retain_select":assert bb[name]["text"]==ab[name]["text"]
    assert 'branch crcomplex cad_retain_enable(crs,crn) ng_leaf_noop(crs,crh,crn)' in bb["cad_retain_select"]["text"]
    assert 'branch crcomplex cast_retain_select(crs,crh,crn) ng_leaf_noop(crs,crh,crn)' in ab["cad_retain_select"]["text"]
    assert counts(r["whole_after"])["instructions"]-counts(r["whole_before"])["instructions"]==39
    old_assign=rows["normalization_cast_assign_r46_v1"]["whole_before"]
    new_assign=rows["normalization_cast_assign_r46_v1"]["whole_after"]
    _,ob=split_body(old_assign);_,nb=split_body(new_assign)
    complex_assign=E["donors"]["complex_ad_assign_r46_v1"];_,cb=split_body(complex_assign["whole"])
    assert set(ob)==set(nb)==set(cb)
    for name in ob:
        if name!="b10":assert ob[name]["text"]==nb[name]["text"]==cb[name]["text"]
    dtype_proof=[]
    for dtype in list(range(0,20))+[255,2**32-1,2**63,2**64-1]:
        old=dtype in (0,4,5,6);new=dtype==0 or dtype==4 or 5<=dtype<=8
        complex_allowed=dtype in (7,8)
        assert new==(old or complex_allowed)
        dtype_proof.append({"dtype":dtype,"before":old,"after":new,"complex_donor":complex_allowed})
    r=rows["normalization_cast_add_into_r46_v1"];_,ob=split_body(r["whole_before"]);_,nb=split_body(r["whole_after"])
    assert set(nb)-set(ob)=={"complex_add_select","complex_add"}
    for name in ob:
        if name!="start":assert ob[name]["text"]==nb[name]["text"]
    assert nb["complex_add"]["text"].count('"function":"complex_ad_add_into_r46_v1"')==1
    assert '"function":"bump_version"' not in r["whole_after"] and '"function":"version_can_bump"' not in r["whole_after"]
    declaration='fn complex_ad_add_into_r46_v1(s:mutbuf,target:u64,left:u64,right:u64) -> (u64) effects(read,write,trap) external()\n'
    assert declaration==donor["whole"].splitlines()[0].split(" entry(")[0]+" external()\n"
    owner_reports={}
    for name,P in S["owners"].items():
        original=E["owners"][name]["whole_before"]
        assert pin(original)==P["before"]
        candidate=original
        for r in S["functions"]:
            if r["owner"]==name:candidate=exact(candidate,r["whole_before"],r["whole_after"])
        for e in S["owner_exact_edits"]:
            if e["owner"]==name:candidate=exact(candidate,e["before"],e["after"])
        assert pin(candidate)==P["after"]
        definitions=re.findall(r"(?ms)^fn \w+\([^\n]*entry\([^\n]*\n.*?^end\n",candidate)
        for body in definitions:assert require_unique(body)["highest_distinct_index"]<=2047
        for e in reversed(S["owner_exact_edits"]):
            if e["owner"]==name:candidate=exact(candidate,e["after"],e["before"])
        for r in reversed(S["functions"]):
            if r["owner"]==name:candidate=exact(candidate,r["whole_after"],r["whole_before"])
        assert candidate==original
        owner_reports[name]={**P,"all_definitions_unique":len(definitions)}
    return {"status":"PASS_EXACT_RETAINED_GRADIENT_SOURCE_PROJECTION_ONLY","parent":S["parent_source_index"],"functions":reports,"owners":owner_reports,"dtype_truth_table":dtype_proof,"complex_assignment_common_blocks_identical":True,"new_add_into_delegates_existing_two_lane_body":pin(donor["whole"]),"source_gate":None,"cold":None,"native":None}
