"""Exact source/client reconstruction for a fixed current96 storage-dtype delta."""
import ast
import hashlib
import json
from pathlib import Path
import types

RUNTIME = "tools/current_runtime/source/runtime.hepta"
MANIFEST = "tools/current_runtime/source/manifest.json"
UNIT_PREFIX = "tools/current_runtime/source/units/"
BUILDER = "tools/current_runtime/build.py"
BUILDER_SHA256 = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"
LIMITS = {"blocks":2560,"blocks_per_function":256,"functions":256,
          "image_bytes":16777216,"instructions":8192,"link_bytes":33554432,
          "object_bytes":1048576,"objects":64,"parameters":16,"results":3,
          "source_bytes":1048576,"stack_bytes":8388608,
          "stack_path_bytes":8384512,"stack_reserve_bytes":4096}

def require(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def pins(tree):
    return {name:pin(raw) for name,raw in sorted(tree.items())}

def identity(record):
    return {key:record[key] for key in ("bytes","sha256")}

def identities(records):
    return {name:identity(record) for name,record in sorted(records.items())}

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def one(raw, before, after, label):
    require(before and raw.count(before)==1, "exact single preimage required: "+label)
    result=raw.replace(before,after,1)
    require(after and result.count(after)==1 and result.replace(after,before,1)==raw,
            "exact inverse required: "+label)
    return result

def builder(raw, path):
    require(pin(raw)=={"bytes":18797,"sha256":BUILDER_SHA256}, "fixed builder mismatch")
    module=types.ModuleType("original_current96_builder")
    module.__file__=str(path)
    exec(compile(raw,str(path),"exec"),module.__dict__)
    require(module.LIMITS==LIMITS, "original fourteen limits changed")
    return module

def source_check(M, tree, label):
    require(len(tree)==82, "complete source82 required: "+label)
    virtual=Path("/__fixed_current96_source__")
    def bind(path, expected=None):
        rel="tools/current_runtime/source/"+path.relative_to(virtual).as_posix()
        raw=tree[rel]
        require(expected is None or pin(raw)["sha256"]==expected,
                "original source binding mismatch: "+rel)
        return raw
    runtime,units,summary=M.check_sources(json.loads(tree[MANIFEST]),virtual,bind)
    require(runtime==tree[RUNTIME] and len(units)==64, "complete original64 check")
    parsed=M.parse_source(runtime)
    owners={name:entry["name"] for entry,raw,unit in units
            if entry["name"] not in M.SUPPORT for name in unit["definitions"]}
    require(len(owners)==len(parsed["definitions"]), "complete owner partition")
    external=0
    for entry,raw,unit in units:
        external+=sum(target.decode() not in unit["definitions"] for target in M.CALL.findall(raw))
    counts={key:parsed[key] for key in ("functions","blocks","instructions")}
    counts["external_calls"]=external
    return parsed,units,summary,owners,counts

def frame(raw, definitions):
    pieces=[]
    cursor=0
    for name,body in definitions.items():
        start=raw.find(body,cursor)
        require(start>=cursor, "missing ordered full function: "+name)
        pieces.extend((raw[cursor:start],b"@DEFINITION:"+name.encode()+b"\n"))
        cursor=start+len(body)
    pieces.append(raw[cursor:])
    return b"".join(pieces)

def make_source_delta(M, before, after, label, native=None):
    B,BU,BS,BO,BC=source_check(M,before,label+":before")
    A,AU,AS,AO,AC=source_check(M,after,label+":after")
    require(B["definitions"].keys()==A["definitions"].keys(), "new/removed function not in this delta")
    require(B["signatures"]==A["signatures"] and BO==AO, "changed original function ABI/owner")
    functions={name:{"owner":BO[name],"before":pin(B["definitions"][name]),
                    "after":pin(A["definitions"][name]),
                    "whole_before_utf8":B["definitions"][name].decode(),
                    "whole_after_utf8":A["definitions"][name].decode()}
               for name in B["definitions"] if B["definitions"][name]!=A["definitions"][name]}
    owners={}
    for (be,br,bp),(ae,ar,ap) in zip(BU,AU):
        require(be["name"]==ae["name"], "unit order changed")
        if br==ar:
            continue
        name=be["name"]
        added={n:next(m.group(0) for m in M.HEADER.finditer(ar)
                      if m[1].decode()==n and m[5]==b"external()").decode()
               for n in set(ap["imports"])-set(bp["imports"])}
        removed={n:next(m.group(0) for m in M.HEADER.finditer(br)
                        if m[1].decode()==n and m[5]==b"external()").decode()
                 for n in set(bp["imports"])-set(ap["imports"])}
        owners[name]={"path":UNIT_PREFIX+name+".hepta","before":pin(br),"after":pin(ar),
                      "whole_before_utf8":br.decode(),"whole_after_utf8":ar.decode(),
                      "added_imports":added,"removed_imports":removed,
                      "changed_functions":[n for n in bp["definitions"]
                                           if bp["definitions"][n]!=ap["definitions"][n]]}
    D={"schema":"heptatorch.current96.storage-dtypes.source-delta.v1","label":label,
       "before":pins(before),"after":pins(after),"before_counts":BC,"after_counts":AC,
       "functions":functions,"owners":owners,"limits":dict(LIMITS),
       "whole_before_manifest_utf8":before[MANIFEST].decode(),
       "whole_after_manifest_utf8":after[MANIFEST].decode(),
       "changed_files":[r for r in sorted(before) if before[r]!=after[r]],
       "expected_native":native,"SOURCE_admission":None}
    verify_source_delta(M,before,after,D)
    require(apply_source(before,D)==after and apply_source(after,D,reverse=True)==before,
            "whole source82 forward/inverse")
    return D

def apply_source(source, delta, reverse=False):
    before,after=("after","before") if reverse else ("before","after")
    require(pins(source)==delta[before], "source82 preimage mismatch: "+delta["label"])
    out=dict(source)
    functions=list(delta["functions"].items())
    if reverse:
        functions.reverse()
    for name,row in functions:
        old=row["whole_"+before+"_utf8"].encode()
        new=row["whole_"+after+"_utf8"].encode()
        require(pin(old)==row[before] and pin(new)==row[after], "function content identity: "+name)
        out[RUNTIME]=one(out[RUNTIME],old,new,name)
    for name,row in delta["owners"].items():
        old=row["whole_"+before+"_utf8"].encode()
        new=row["whole_"+after+"_utf8"].encode()
        require(out[row["path"]]==old and pin(old)==row[before] and pin(new)==row[after],
                "whole owner preimage: "+name)
        out[row["path"]]=new
    old=delta["whole_"+before+"_manifest_utf8"].encode()
    new=delta["whole_"+after+"_manifest_utf8"].encode()
    require(out[MANIFEST]==old, "manifest preimage")
    out[MANIFEST]=new
    require(pins(out)==delta[after], "source82 endpoint mismatch: "+delta["label"])
    return out

def verify_source_delta(M,before,after,D):
    require(D["limits"]==M.LIMITS==LIMITS, "fourteen original limits")
    require(before.keys()==after.keys() and pins(before)==D["before"] and pins(after)==D["after"],
            "source82 membership/identity")
    B,BU,BS,BO,BC=source_check(M,before,D["label"]+":independent-before")
    A,AU,AS,AO,AC=source_check(M,after,D["label"]+":independent-after")
    require(BC==D["before_counts"] and AC==D["after_counts"], "complete count mismatch")
    require(list(B["definitions"])==list(A["definitions"]) and B["signatures"]==A["signatures"],
            "runtime definition order or ABI changed")
    require(frame(before[RUNTIME],B["definitions"])==frame(after[RUNTIME],A["definitions"]),
            "runtime non-function bytes changed")
    require(BO==AO, "function owner changed")
    changed={n for n in B["definitions"] if B["definitions"][n]!=A["definitions"][n]}
    require(changed==set(D["functions"]), "complete changed-function membership")
    for n,row in D["functions"].items():
        require(row["owner"]==BO[n] and row["whole_before_utf8"].encode()==B["definitions"][n]
                and row["whole_after_utf8"].encode()==A["definitions"][n],
                "full function disagreement: "+n)
        require(row["before"]==pin(B["definitions"][n]) and row["after"]==pin(A["definitions"][n]),
                "full function pin: "+n)
    changed_owners=set()
    unit_rows=[]
    for (be,br,bp),(ae,ar,ap) in zip(BU,AU):
        name=be["name"]
        require(name==ae["name"] and be["path"]==ae["path"], "unit order/path changed")
        require(list(bp["definitions"])==list(ap["definitions"]) and bp["exports"]==ap["exports"],
                "unit definitions/exports changed: "+name)
        require({n:bp["signatures"][n] for n in bp["definitions"]}==
                {n:ap["signatures"][n] for n in ap["definitions"]}, "unit definition ABI changed")
        actual={n for n in bp["definitions"] if bp["definitions"][n]!=ap["definitions"][n]}
        require(actual=={n for n in changed if BO[n]==name}, "unit full-body disagreement: "+name)
        if br!=ar:
            changed_owners.add(name)
            row=D["owners"][name]
            require(row["path"]==UNIT_PREFIX+name+".hepta"
                    and row["whole_before_utf8"].encode()==br
                    and row["whole_after_utf8"].encode()==ar, "whole owner bytes: "+name)
            require(set(row["changed_functions"])==actual, "owner changed-functions set")
            added=set(ap["imports"])-set(bp["imports"])
            removed=set(bp["imports"])-set(ap["imports"])
            require(added==set(row["added_imports"]) and removed==set(row["removed_imports"]),
                    "complete import delta")
            common=set(bp["imports"])&set(ap["imports"])
            require(all(bp["imports"][n]==ap["imports"][n] for n in common),
                    "existing external signature changed")
            bf,af=frame(br,bp["definitions"]),frame(ar,ap["definitions"])
            for n,decl in row["removed_imports"].items():
                raw=decl.encode()
                require(bf.count(raw)==1 and raw.startswith(("fn "+n+"(").encode()),
                        "removed import bytes")
                bf=bf.replace(raw,b"",1)
            for n,decl in row["added_imports"].items():
                raw=decl.encode()
                require(af.count(raw)==1 and raw.startswith(("fn "+n+"(").encode())
                        and ap["imports"][n]==A["signatures"][n], "added import bytes/signature")
                af=af.replace(raw,b"",1)
            require(bf==af,"unexplained non-function owner bytes: "+name)
        else:
            require(name not in D["owners"],"unnecessary owner delta")
        unit_rows.append({"name":name,"before":pin(br),"after":pin(ar),
                          "functions":ap["functions"],"signatures":len(ap["signatures"]),
                          "blocks":ap["blocks"],"instructions":ap["instructions"],
                          "changed_functions":sorted(actual),
                          "imports":len(ap["imports"]),"exports":len(ap["exports"])})
    require(changed_owners==set(D["owners"]), "changed-owner membership")
    expected={RUNTIME,MANIFEST}|{row["path"] for row in D["owners"].values()}
    actual_files={r for r in before if before[r]!=after[r]}
    require(actual_files==set(D["changed_files"]) and actual_files<=expected,
            "unexplained source file changes")
    require(before[MANIFEST].decode()==D["whole_before_manifest_utf8"] and
            after[MANIFEST].decode()==D["whole_after_manifest_utf8"], "manifest exact bytes")
    return {"all82_forward_inverse":True,"unchanged_functions":len(B["definitions"])-len(changed),
            "changed_functions":sorted(changed),"changed_owners":sorted(changed_owners),
            "counts":AC,"limits":LIMITS,"original64_typed_owners_ABI_DAG":AS,
            "all64_units":unit_rows}

def make_client_delta(before, after, label):
    require(before.keys()==after.keys()=={"matching","canonical"}, "two client roles required")
    rows={}
    for kind in ("matching","canonical"):
        old,new=before[kind],after[kind]
        require(len(old)==len(new)==14 and old.keys()==new.keys(), "complete client14")
        for rel,raw in old.items():
            ast.parse(raw,filename=rel)
            ast.parse(new[rel],filename=rel)
        rows[kind]={"before":pins(old),"after":pins(new),
                    "files":{rel:{"whole_before_utf8":old[rel].decode(),
                                  "whole_after_utf8":new[rel].decode(),
                                  "before":pin(old[rel]),"after":pin(new[rel])}
                             for rel in sorted(old) if old[rel]!=new[rel]}}
    D={"schema":"heptatorch.current96.storage-dtypes.client-delta.v1","label":label,"clients":rows}
    require(apply_clients(before,D)==after and apply_clients(after,D,reverse=True)==before,
            "whole two client14 forward/inverse")
    return D

def apply_clients(clients, delta, reverse=False):
    before,after=("after","before") if reverse else ("before","after")
    require(clients.keys()==delta["clients"].keys()=={"matching","canonical"}, "two client roles")
    out={}
    for kind,row in delta["clients"].items():
        require(len(clients[kind])==14 and pins(clients[kind])==row[before], "client14 preimage")
        values=dict(clients[kind])
        for rel,edit in row["files"].items():
            old,new=edit["whole_"+before+"_utf8"].encode(),edit["whole_"+after+"_utf8"].encode()
            require(values[rel]==old and pin(old)==edit[before] and pin(new)==edit[after],
                    "whole client preimage: "+kind+"/"+rel)
            values[rel]=new
        require(pins(values)==row[after], "client14 endpoint")
        for rel,raw in values.items():
            ast.parse(raw,filename=kind+"/"+rel)
        out[kind]=values
    return out
