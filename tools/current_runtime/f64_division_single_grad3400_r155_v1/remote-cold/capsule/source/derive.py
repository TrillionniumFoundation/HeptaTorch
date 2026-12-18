"""Exact complete-function HIA single-gradient division changes; no numeric expected values."""
def derive(original):
    current=dict(original);proofs={}
    need(CHANGES["schema"]=="heptatorch.f64-division-single-grad.source-edits.r155.v1"
         and CHANGES["changed"]==list(CHANGED) and CHANGES["added"]==ADDED
         and CHANGES["added_basis"]=="f64inplacead_constant_valid","complete explicit edit contract")
    need(ADDED not in original,"one new bounded constant-leaf admission")
    current[ADDED]=original[CHANGES["added_basis"]]
    for change in CHANGES["edits"]:
        name,before,after,count=(change[k] for k in ("name","before","after","count"))
        need(name in (*CHANGED,ADDED) and count==1 and before!=after,"one permitted whole source replacement")
        old=current[name].decode();need(old.count(before)==count,"one complete original source edit "+name)
        new=old.replace(before,after,1)
        need(new.count(after)==count and new.replace(after,before,1)==old,"one complete source inverse "+name)
        current[name]=new.encode();proofs.setdefault(name,[]).append(dict(before=before,after=after,count=count))
    need(set(proofs)==set(CHANGED)|{ADDED},"exact four original replacements and one addition")
    need([n for n in original if current[n]!=original[n]]==[n for n in original if n in CHANGED],"all other whole original functions unchanged")
    report={}
    for name,edits in proofs.items():
        basis=original[CHANGES["added_basis"] if name==ADDED else name]
        restored=current[name].decode()
        for e in reversed(edits):
            need(restored.count(e["after"])==e["count"],"complete inverse occurrence "+name)
            restored=restored.replace(e["after"],e["before"])
        need(restored.encode()==basis,"every complete original function byte restored "+name)
        report[name]=dict(original=pin(basis),effective=pin(current[name]),edits=edits,
            original_text=basis.decode(),effective_text=current[name].decode(),complete_inverse=True,added=name==ADDED)
    return current,report
