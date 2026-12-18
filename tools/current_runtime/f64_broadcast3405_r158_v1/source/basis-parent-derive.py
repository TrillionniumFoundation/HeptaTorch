"""Exact complete-function HIA single-gradient multiplication changes; no numeric expected values."""
def derive(original):
    current=dict(original);proofs={}
    need(CHANGES["schema"]=="heptatorch.f64-single-gradient-mul.source-edits.r157.v1"
         and CHANGES["changed"]==list(CHANGED) and CHANGES["added"]==list(ADDED)==[],
         "complete four-replacement contract without additions")
    for change in CHANGES["edits"]:
        name,before,after,count=(change[k] for k in ("name","before","after","count"))
        need(name in CHANGED and count==1 and before!=after,"one permitted whole source replacement")
        old=current[name].decode();need(old.count(before)==count,"one complete original source edit "+name)
        new=old.replace(before,after,1)
        need(new.count(after)==count and new.replace(after,before,1)==old,"one complete source inverse "+name)
        current[name]=new.encode();proofs.setdefault(name,[]).append(dict(before=before,after=after,count=count))
    need(set(proofs)==set(CHANGED),"exact four original replacements and no additions")
    need([n for n in original if current[n]!=original[n]]==[n for n in original if n in CHANGED],"all other whole original functions unchanged")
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
    return current,report
