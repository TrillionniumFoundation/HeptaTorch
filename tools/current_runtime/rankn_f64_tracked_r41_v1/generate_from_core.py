"""Recover the exact v13b candidate from the published v12 native source.

No unavailable test result is reconstructed.  --verify-v13b checks both the
aggregate and complete unit-manifest identities recorded before the outage.
"""
import argparse, hashlib, json, re, types
from pathlib import Path

BASIS = "d66a3924aa916189cf59d3ffbb6f9b439fc34ac826ace2fb9491bd29b3a44d28"
CORE = "e3531686702130ea986652a93570a6c6df6920cdeff931f0ae1db4b60826a480"
V13B = "244cbc41388115f19554fa13b2edecf4673f99b20c89e53f81bc8f3f47333ae8"
MANIFEST = "1c18b9c33d655b5ff3f2780a4437e4811ac96f732d6a037c58b011ac835c8cf8"

def need(v, message):
    if not v: raise ValueError(message)
def sha(raw): return hashlib.sha256(raw).hexdigest()
def js(value): return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False)+"\n").encode("ascii")

def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("basis", "core", "output"): p.add_argument("--"+name, type=Path, required=True)
    p.add_argument("--verify-v13b", action="store_true")
    p.add_argument("--with-protocol", action="store_true")
    p.add_argument("--with-alias-seed", action="store_true")
    p.add_argument("--with-leaf-fill", action="store_true");a=p.parse_args()
    need(not (a.verify_v13b and (a.with_protocol or a.with_alias_seed or a.with_leaf_fill)),
         "historical identity gate excludes later protocol/seed delta")
    need(all(v.is_absolute() for v in (a.basis,a.core,a.output)) and not a.output.exists(), "absolute inputs/fresh output")
    source=a.basis/"tools/current_runtime/source";bp=a.basis/"tools/current_runtime/build.py"
    B=types.ModuleType("r41_rescue_builder");B.__file__=str(bp)
    exec(compile(bp.read_bytes(),str(bp),"exec"),B.__dict__)
    def bind(path,digest):
        raw=path.read_bytes();need(sha(raw)==digest,"source pin "+str(path));return raw
    mr=(source/"manifest.json").read_bytes();man=json.loads(mr)
    runtime,units,before=B.check_sources(man,source,bind);need(sha(runtime)==BASIS,"capacity basis")
    parsed=B.parse_source(runtime);old=parsed["definitions"]
    core=a.core/"tools/current_runtime/source";cm=json.loads((core/"manifest.json").read_bytes())
    cr,_,_=B.check_sources(cm,core,bind);need(sha(cr)==CORE,"published v12 core")
    defs={n:b.decode("ascii") for n,b in B.parse_source(cr)["definitions"].items()}
    modules=["seed_patch","self_mul_patch"]
    if a.with_protocol:modules.append("self_mul_protocol_patch")
    if a.with_alias_seed:modules.append("seed_alias_patch")
    if a.with_leaf_fill:modules.append("fill_patch")
    for name in modules:
        m=types.ModuleType("r41_"+name);m.__file__=str(Path(__file__).parent/(name+".py"))
        exec(compile(Path(m.__file__).read_bytes(),m.__file__,"exec"),m.__dict__);defs=m.transform(defs)
    defs={n:b.encode("ascii") for n,b in defs.items()}
    changed={n for n in old if defs[n]!=old[n]};added=set(defs)-set(old)
    groups={};headers={};owners={};support={};all_defs=dict(defs)
    for ent,raw,part in units:
        n=ent["name"];headers[n]=raw.splitlines(keepends=True)[0];groups[n]=list(part["definitions"])
        if n in B.SUPPORT:support[n]=raw
        for f,body in part["definitions"].items():
            if n in B.SUPPORT:
                if f not in part["exports"]:continue
                need(f not in all_defs,"distinct support");all_defs[f]=body
            owners[f]=n
    original=dict(owners);alpha="alpha_view_partition_r40_v1"
    def move(f,destination):
        if f in owners:groups[owners[f]].remove(f)
        groups[destination].append(f);owners[f]=destination
    placement={
        "r41_rankn_strided_header":"alpha_f64_partition_r39_v1",
        "r41_rankn_f64_seed_domain":"numeric_capacity_partition_r40_v1",
        "r41_rankn_seed_layout_valid":"scan3920v1_02",
        "r41_rankn_external_seed_valid":"scan3920v1_02",
        "r41_selfmul_selected":"scan3920v1_02", "r41_selfmul_parent":"scan3920v1_02",
        "r41_selfmul_valid":"scan3920v1_02", "r41_selfmul_retain":"scan3920v1_02",
        "r41_selfmul_capture":"scan3920v1_08", "r41_selfmul_backward":"scan3920v1_21",
        "r41_selfmul_grad_get":"scan3920v1_28",
        "r41_selfmul_command":"scan3920v1_28",
    }
    if a.with_alias_seed:
        placement["r41_rankn_external_seed_valid"]="scan3920v1_03"
    for n in sorted(added):move(n,placement.get(n,alpha))
    clones=[]
    for destination,clone in (("scan3920v1_04","r41_rankn_getw_root"),("alpha_f64_partition_r39_v1","r41_rankn_getw_f64")):
        raw=old["getw"];body=raw.replace(b"fn getw(",("fn "+clone+"(").encode(),1)
        need(body.replace(("fn "+clone+"(").encode(),b"fn getw(",1)==raw,"whole primitive inverse")
        rewritten=[]
        for f in list(groups[destination]):
            if f not in changed and f not in added:continue
            previous=defs[f];updated=previous.replace(b'"function":"getw"',('"function":"'+clone+'"').encode())
            if updated!=previous:
                defs[f]=updated;all_defs[f]=updated
                rewritten.append({"function":f,"call_sites":previous.count(b'"function":"getw"')})
        defs[clone]=body;all_defs[clone]=body;added.add(clone);move(clone,destination)
        clones.append({"name":clone,"original":"getw","owner":destination,"original_body_sha256":sha(raw),"clone_body_sha256":sha(body),"exact_inverse":True,"rewritten":rewritten})
    nr=runtime.splitlines(keepends=True)[0]+b"".join(defs.values());target=B.parse_source(nr)
    for name in sorted(changed|added):
        seen=set()
        for line in defs[name].decode("ascii").splitlines():
            values=[]
            if line.startswith("block "):
                values=[part.split(":")[0] for part in line.split("(",1)[1][:-1].split(",") if part]
            else:
                match=re.match(r"  (\w+):\w+ = ",line)
                if match:values=[match[1]]
            for value in values:
                need(value not in seen,"unique SSA value "+name+"/"+value)
                seen.add(value)
    if a.verify_v13b:need(sha(nr)==V13B,"exact recovered v13b aggregate")
    # These are the unchanged whole-function moves recorded by the completed
    # v13b generator. Their order is part of the original unit manifest.
    for f in sorted(("half_mul_f64","half_addsub_f64","half_div_f64","f64bcast_lane_v2","f64bcast_partial_v2","f64bcast_scalar_sum_v2","f64bcast_value_v2","f64strided_cascade_sum_v2","real_alpha_ieee_fma64_v1","real_alpha_factor64_v1")):
        move(f,alpha)
    calls={n:tuple(c.decode() for c in B.CALL.findall(raw)) for n,raw in all_defs.items()}
    for n in list(groups):
        if n in support:continue
        while sum(all_defs[f].count(b" = ") for f in groups[n])>8192:
            choices=[]
            for f in groups[n]:
                if f in changed or f in added:continue
                if calls[f] and all(owners[c] in {"numeric_capacity_partition_r40_v1","scan3920v1_00"} for c in calls[f]):
                    choices.append((all_defs[f].count(b" = "),f))
            need(choices,"movable primitive for "+n)
            move(sorted(choices)[0][1],"numeric_capacity_partition_r40_v1")
    move("cumprodad3845_field","scan3920v1_01")
    def emit(n):
        if n in support:return support[n]
        members=groups[n];used={c for f in members for c in calls[f]};imports=sorted(used-set(members))
        declarations=[all_defs[c].splitlines(keepends=True)[0].split(b" entry(")[0]+b" external()\n" for c in imports]
        return headers[n]+b"exports("+",".join(members).encode()+b")\n"+b"".join(declarations)+b"".join(all_defs[f] for f in members)
    parts={n:emit(n) for n in groups}
    for n,raw in parts.items():B.parse_source(raw,unit=True)
    nm=json.loads(mr);nm.pop("expected_native_sha256",None);nm["name"]="rankn-f64-tracked-native-r41-v2"
    nm["runtime"]={"path":"runtime.hepta","sha256":sha(nr),**{k:target[k] for k in ("functions","blocks","instructions")}}
    for ent in nm["units"]:
        n=ent["name"]
        if n not in B.SUPPORT:ent.pop("expected_object_sha256",None)
        ent["sha256"]=sha(parts[n])
    nmr=js(nm)
    if a.verify_v13b:need(sha(nmr)==MANIFEST,"exact recovered v13b unit manifest")
    a.output.mkdir(parents=True,exist_ok=False);D=a.output/"tools/current_runtime/source";(D/"units").mkdir(parents=True)
    (D/"runtime.hepta").write_bytes(nr);(D/"manifest.json").write_bytes(nmr)
    for ent in nm["units"]:(D/ent["path"]).write_bytes(parts[ent["name"]])
    for rel in ("tools/current_runtime/build.py","tools/stack_budget/inspect_stack.py"):
        path=a.output/rel;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes((a.basis/rel).read_bytes())
    _,nu,after=B.check_sources(nm,D,bind)
    def census(family):return sum(sum(c.decode() in part["imports"] for c in B.CALL.findall(raw)) for ent,raw,part in family)
    counts=[census(units),census(nu)];need(counts[1]<=32768,"unchanged call budget")
    report={"schema":"heptatorch.rankn-f64-tracked.development-source.r41.v1","status":"PASS_SOURCE_ONLY","changed_functions":sorted(changed),"added_functions":sorted(added),"source_check_before":before,"source_check_after":after,"external_calls_before_after":counts,"headroom":32768-counts[1],"local_primitive_clones":clones,"moved_functions":[{"name":n,"before":original.get(n),"after":owners[n]} for n in defs if original.get(n)!=owners[n]],"v13b_aggregate_reproduced":sha(nr)==V13B,"v13b_manifest_reproduced":sha(nmr)==MANIFEST,"lost_execution_reports_reconstructed":False,"full_pytorch_rewrite_complete":False}
    (a.output/"generate-report.json").write_bytes(js(report))
    print(json.dumps({"status":report["status"],"source_sha256":sha(nr),"manifest_sha256":sha(nmr),"functions":target["functions"],"external_calls":counts[1]}),flush=True)

if __name__=="__main__":main()
