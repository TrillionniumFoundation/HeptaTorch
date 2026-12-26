"""Read the same-image original3918 records with one explicit historical-key revision."""
import ast,hashlib,json,types
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(p):return {k:p[k]for k in("bytes","sha256")}
ORIGINAL={"path":"/home/qq/HeptaTorch-work/r46-current96-mish-portable-numeric-v1/preparation-v3/repository/tools/current_runtime/ordinary_current96_mish_saved_history_r46_v1/records.py","bytes":15186,"sha256":"e90b13ec8b2167df7ee4a074dd440c59ccf4cdde4f693e6b5a6edd01812208e2"}
def verify(read,path_pin,handoff,source,clients,native):
    raw=read(ORIGINAL);need(pin(raw)==ident(ORIGINAL),"published original record checker")
    before=b'H["old976a_control_inverses"]';after=b'H["old9b_control_inverses"]'
    need(raw.count(before)==1 and after not in raw,"exact single historical field selector")
    new=raw.replace(before,after,1);need(new.replace(after,before,1)==raw,"whole record checker inverse")
    m=types.ModuleType("original3918_checker_single_historical_field");m.__file__=ORIGINAL["path"];exec(compile(new,m.__file__,"exec"),m.__dict__)
    oldf=m.functions(raw);newf=m.functions(new)
    need(oldf.keys()==newf.keys()and all(oldf[k]==newf[k]for k in oldf if k!="verify3918"),"all other complete record functions unchanged")
    need(oldf["verify3918"].replace(before,after,1)==newf["verify3918"],"all original3918 predicates unchanged")
    H=json.loads(read(handoff));R=json.loads(read(H["report"]));I=json.loads(read(H["source_index"]));C=json.loads(read(H["cold_source_index"]))
    need(H["schema"]=="heptatorch.original3918.single0387.finalitem.complete.v1"and R["status"]=="PASS_ORIGINAL3918_SINGLE_0387_FINAL_ITEM_IMAGE","actual single0387 schema")
    need(ident(H["native"])==ident(native)=={"bytes":16470016,"sha256":"0387ac47ad90dc1be9f43351cd18f0540fe954d4ba69a130010170a40e7ac508"},"exact frozen native")
    need({r:pin(b)for r,b in source.items()}=={r:ident(e)for r,e in I["source82"].items()}=={r:ident(e)for r,e in C["source82"].items()},"whole same source82")
    for kind,key,rkey in(("canonical","canonical_client14","canonical_client14"),("matching","client14","matching_client14")):
        need({r:pin(b)for r,b in clients[kind].items()}=={r:ident(e)for r,e in I[key].items()}=={r:ident(e)for r,e in R[rkey].items()},"exact effective client14:"+kind)
    need(R["counts"]=={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")}and R["all14limits"]==I["limits"]==C["limits"],"actual complete counts and14limits")
    result=m.verify3918(read,handoff,native)
    def pins(value):
        if isinstance(value,dict):
            if isinstance(value.get("path"),str)and value["path"].startswith("/")and type(value.get("bytes"))is int and isinstance(value.get("sha256"),str):yield value
            else:
                for child in value.values():yield from pins(child)
        elif isinstance(value,list):
            for child in value:yield from pins(child)
    for e in pins(json.loads(read(H["actual_authority"]))):read(e)
    J=json.loads(read(H["collector_inverse"]));b,a=m.original_inverse(J["controller"]);m.original_inverse(J["request"])
    need(a==read(H["controller"])and m.functions(b)==m.functions(a)and J["all_original_functions_whole_byte_unchanged"],"all original collector functions intact")
    work=b
    for edit in J["exact_edits"]:
        x=edit["before"].encode();y=edit["after"].encode();need(work.count(x)==1,"exact collector preimage");work=work.replace(x,y,1)
    need(work==a,"whole actual collector replay")
    for edit in reversed(J["exact_edits"]):
        x=edit["before"].encode();y=edit["after"].encode();need(work.count(y)==1,"exact collector inverse preimage");work=work.replace(y,x,1)
    need(work==b,"whole original collector restore")
    artifacts=json.loads(read(H["recorded_artifacts"]))
    for e in artifacts:read(e)
    historical=json.loads(read(H["all_inputs"]))
    for path,e in historical.items():
        need(len(e["physical"])==9,"complete historical physical receipt")
        read(dict(path=path,bytes=e["bytes"],sha256=e["sha256"]))
    result.update(actual_source_index=H["source_index"],actual_cold_source_index=H["cold_source_index"],
        all_effective110_exact=True,recorded_artifacts=len(artifacts),historical_read_receipts=len(historical),
        original3918_checker=ORIGINAL,checker_whole_before_utf8=raw.decode(),checker_whole_after_utf8=new.decode(),
        historical_field_revision=dict(before=before.decode(),after=after.decode()),collector_whole_inverse=H["collector_inverse"])
    return result
