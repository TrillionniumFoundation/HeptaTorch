"""Exact complete-function HIA broadcast gradient changes; no numeric expected values."""
def derive(original):
    current=dict(original);proofs={}
    need(CHANGES["schema"]=="heptatorch.f64-broadcast-leaf.source-edits.r158.v1"
         and CHANGES["changed"]==list(CHANGED) and CHANGES["added"]==list(ADDED),
         "complete three-replacement and five-addition contract")
    for change in CHANGES["edits"]:
        name,before,after,count=(change[k] for k in ("name","before","after","count"))
        need(name in CHANGED and count>0 and before!=after,"one permitted whole source replacement")
        old=current[name].decode();need(old.count(before)==count,"one complete original source edit "+name)
        new=old.replace(before,after)
        need(new.count(after)==count and new.replace(after,before)==old,"one complete source inverse "+name)
        current[name]=new.encode();proofs.setdefault(name,[]).append(dict(before=before,after=after,count=count))
    need(set(proofs)==set(CHANGED),"exact three whole original replacements")
    need([n for n in original if current[n]!=original[n]]==[n for n in original if n in CHANGED],"all other whole original functions unchanged")
    need(set(CHANGES["added_bodies"])==set(ADDED),"exact complete added-body census")
    for name in ADDED:
        body=CHANGES["added_bodies"][name].encode()
        need(name not in current and body.startswith(("fn "+name+"(").encode()) and body.endswith(b"end\n"),"one new complete standalone helper")
        current[name]=body
    report={}
    for name,edits in proofs.items():
        basis=original[name]
        restored=current[name].decode()
        for e in reversed(edits):
            need(restored.count(e["after"])==e["count"],"complete inverse occurrence "+name)
            restored=restored.replace(e["after"],e["before"])
        need(restored.encode()==basis,"every complete original function byte restored "+name)
        report[name]=dict(original=pin(basis),effective=pin(current[name]),edits=edits,
            original_text=basis.decode(),effective_text=current[name].decode(),complete_inverse=True,added=False)
    for name in ADDED:
        report[name]=dict(original=None,effective=pin(current[name]),edits=[],original_text=None,effective_text=current[name].decode(),complete_inverse=True,added=True)
    return current,report
