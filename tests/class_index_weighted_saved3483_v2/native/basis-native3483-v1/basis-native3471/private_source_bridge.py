"""Bind the complete current private-tensor closure and its unchanged predecessor-return path."""
import base64,hashlib,json,re,stat,zlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=11316532,sha256="5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f")
PREDECESSOR=dict(bytes=11225915,sha256="1377ada407c286f3d6057166dd2ec35c89e61dfdde56a180715821ba6ded1e3c")
GZIP=dict(bytes=154949,sha256="2451729cfc98b7954bb2c1872f3a6e3f977af889cbfe064cc0b7ae2bb49e6f74")
REPORT=dict(bytes=1033447,sha256="64ca823af4570267b38d0b3cc1f4882a163c757cb67e7bd32f53c37ad304aab6")
ADDED=["owned_rankn_adam_any","owned_rankn_adam_basic","owned_rankn_adam_counts","owned_rankn_adam_geometry","owned_rankn_adam_leaf","owned_rankn_adam_plain","owned_rankn_adam_previous_private_tensor"]
FUNCTION=re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",re.M|re.S)
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path,wanted):
    p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"whole regular source input")
    raw=p.read_bytes();z=p.lstat()
    need(pin(raw)==wanted and len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"complete source bytes and unchanged physical identity")
    return raw
def fixture():
    encoded=(HERE/"complete-private-closure.json.gz.base64").read_text().strip()
    compressed=base64.b64decode(encoded,validate=True);need(pin(compressed)==GZIP,"whole actual source closure transport")
    d=zlib.decompressobj(31);raw=d.decompress(compressed)+d.flush()
    need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==REPORT,"whole closure CRC,EOF and original uncompressed SHA")
    data=json.loads(raw)
    need(data["source"]==SOURCE and data["predecessor_source"]==PREDECESSOR and data["root"]=="private_tensor" and
         data["missing"]==[] and data["no_stopped_leaves"] is True and data["whole_private_predecessor_declaration_inverse"] is True and
         data["native_executed"] is False and data["Torch_executed"] is False and data["numerical_qualification_granted"] is False,
         "complete original source-only closure capture")
    return data
def parse(raw,count):
    matches=list(FUNCTION.finditer(raw));result={m[1].decode():m[0] for m in matches}
    need(len(result)==len(matches)==count,"all complete unique source functions")
    return result
def closure(all_bodies,root):
    pending=[root];selected={};calls={}
    while pending:
        name=pending.pop()
        if name in selected:continue
        need(name in all_bodies,"complete call dependency exists: "+name)
        body=all_bodies[name];selected[name]=body
        callees=sorted(set(x.decode() for x in re.findall(rb'"function"\s*:\s*"([A-Za-z_][A-Za-z0-9_]*)"',body)))
        calls[name]=callees;pending.extend(callees)
    return selected,calls
def verify_maps(current,old,data):
    selected,calls=closure(current,"private_tensor")
    need(len(selected)==124 and calls==data["calls"] and
         {n:b.decode() for n,b in selected.items()}==data["current_bodies"],"all124 complete current functions and every transitive call without stopped leaves")
    predecessor={n:old[n] for n in selected if n in old}
    need(len(predecessor)==117 and {n:b.decode() for n,b in predecessor.items()}==data["predecessor_bodies"],
         "all117 exact physical predecessor bodies")
    added=sorted(set(selected)-set(old));changed=sorted(n for n in selected if n in old and selected[n]!=old[n])
    unchanged=sorted(n for n in selected if n in old and selected[n]==old[n])
    need(added==data["added"]==ADDED and changed==data["changed"]==["private_tensor"] and
         unchanged==data["unchanged"] and len(unchanged)==116,"whole seven-addition,one-wrapper difference domain")
    alias=selected["owned_rankn_adam_previous_private_tensor"];before=b"fn owned_rankn_adam_previous_private_tensor(";after=b"fn private_tensor("
    need(alias.count(before)==1 and alias.replace(before,after,1)==old["private_tensor"],
         "whole original private function recovered by declaration inverse")
    prelude=b'fn private_tensor(s:mutbuf,node:u64,inc:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,node:u64,inc:u64)\n  inherited:u64 = call(s,node,inc) {"function":"owned_rankn_adam_previous_private_tensor"}\n  zero:u64 = const() {"value":0}\n  accepted:bool = compare.ne(inherited,zero)\n  branch accepted done(inherited) identity(s,node,inc)\n'
    ending=b'block done(value:u64)\n  ret(value)\nend\n'
    need(selected["private_tensor"].startswith(prelude) and selected["private_tensor"].endswith(ending),
         "every original successful private result returns unchanged before the new qualifier")
    original_reachable,_=closure(old,"private_tensor")
    alias_reachable,_=closure(current,"owned_rankn_adam_previous_private_tensor")
    recovered={("private_tensor" if n=="owned_rankn_adam_previous_private_tensor" else n):
        (b.replace(before,after,1) if n=="owned_rankn_adam_previous_private_tensor" else b) for n,b in alias_reachable.items()}
    need(recovered==original_reachable,"whole original private-return transitive closure, not merely its name or direct body")
    return dict(status="PASS_COMPLETE_PRIVATE_SOURCE_SUCCESSOR_AND_ORIGINAL_RETURN_PATH",source=SOURCE,predecessor_source=PREDECESSOR,
        complete_current_bodies={n:pin(b) for n,b in selected.items()},complete_predecessor_bodies={n:pin(b) for n,b in predecessor.items()},
        current_closure_count=124,predecessor_bodies_count=117,unchanged_bodies=116,added=ADDED,changed=["private_tensor"],
        original_return_closure_count=len(original_reachable),every_original_successful_return_unchanged=True,
        no_stopped_leaves=True,missing=[],native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
def verify(raw):
    need(pin(raw)==SOURCE,"whole current3471 source")
    data=fixture()
    old_raw=read(Path(data["predecessor_path"]),PREDECESSOR)
    return verify_maps(parse(raw,3471),parse(old_raw,3432),data)
def verify_fixture():
    data=fixture();current={n:b.encode() for n,b in data["current_bodies"].items()};old={n:b.encode() for n,b in data["predecessor_bodies"].items()}
    result=verify_maps(current,old,data);controls=[]
    for name in ("missing_transitive_body","changed_original_callee","changed_alias","changed_success_return","omitted_current_closure_body","invented_dependency"):
        damaged=dict(current)
        if name=="missing_transitive_body":del damaged["getw"]
        elif name=="changed_original_callee":damaged["getw"]+=b"\n"
        elif name=="changed_alias":damaged["owned_rankn_adam_previous_private_tensor"]+=b"\n"
        elif name=="changed_success_return":damaged["private_tensor"]=damaged["private_tensor"].replace(b"done(inherited)",b"done(zero)")
        elif name=="omitted_current_closure_body":del damaged["owned_rankn_adam_geometry"]
        else:damaged["private_tensor"]=damaged["private_tensor"].replace(b'"owned_rankn_adam_any"',b'"absent_private_source_dependency"')
        try:verify_maps(damaged,old,data)
        except (ValueError,KeyError):controls.append(dict(name=name,complete_source_corruption_rejected=True))
        else:raise ValueError("corrupted full private closure admitted")
    need(len(controls)==6,"all six independent source mutations rejected")
    return dict(status="PASS_COMPLETE_PRIVATE_SOURCE_FIXTURE_AND_SIX_CORRUPTIONS",complete_proof=result,negative_controls=controls,
        actual_current_source_read=False,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
