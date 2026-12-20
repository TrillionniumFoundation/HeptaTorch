#!/usr/bin/env python3
"""Check all source inverses and complete original Generator archives without execution."""
import argparse,base64,hashlib,importlib.util,io,json,stat,sys,tarfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,message):
    if not ok:raise ValueError("complete Generator131 source package: "+message)
def verify(package=HERE):
    package=Path(package);records={}
    def bind(path,expected=None):
        path=Path(path);before=path.stat();raw=path.read_bytes();after=path.stat()
        need(stat.S_ISREG(before.st_mode)and not path.is_symlink()and
             (before.st_dev,before.st_ino,before.st_size,before.st_mode,before.st_mtime_ns,before.st_ctime_ns)==
             (after.st_dev,after.st_ino,after.st_size,after.st_mode,after.st_mtime_ns,after.st_ctime_ns),"stable complete file")
        got=dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(after.st_mode))
        need(expected is None or got["sha256"]==expected,"entire expected file")
        need(str(path)not in records or records[str(path)]==got,"unchanged repeated input")
        records[str(path)]=got;return raw
    lock=json.loads(bind(package/"source-lock.json"));need(lock["schema"]=="heptatorch.complete-source-lock.v1","frozen source lock")
    for row in lock["files"]:
        q=Path(row["path"]);need(not q.is_absolute()and".."not in q.parts,"source member path")
        raw=bind(package/q,row["sha256"]);need(len(raw)==row["bytes"]and records[str(package/q)]["mode"]==row["mode"],"complete source bytes/mode")
    helper=package/"candidate-tests/current_runtime_generator_owner_inverse.py"
    source=bind(helper);spec=importlib.util.spec_from_file_location("generator131_pure_source_inverse",helper)
    module=importlib.util.module_from_spec(spec);exec(compile(source,str(helper),"exec",dont_inherit=True,optimize=0),module.__dict__)
    inverses={}
    for name,derive in (("current_runtime_generator_binding.py",module.derive_binding),("current_runtime_generator_fixtures.py",module.derive_fixtures)):
        old=bind(module.BASIS/name);new,inverse=derive(old,sha(source))
        need(new==bind(package/"candidate-tests"/name),"exact complete derived observer")
        inverses[name]=inverse
    old,inverses["owners.hepta"]=module.restore_owner(bind(module.BASIS/"actual-owners.hepta"),bind)
    need(old==bind(module.BASIS/"canonical-owners.hepta"),"full original Owner fixture")
    need(json.loads(bind(package/"source-inverse.json"))["source_inverse"]==inverses,"entire frozen inverse proof")
    previous=bind(package/"basis-live32-prepare.py")
    selected=bind(package/"prepare.py")
    preparation=json.loads(bind(package/"preparer-inverse.json"))
    restored=selected.decode()
    for edit in reversed(preparation["edits"]):
        need(restored.count(edit["after"])==edit["count"],"whole preparation inverse count")
        restored=restored.replace(edit["after"],edit["before"],edit["count"])
    need(restored.encode()==previous,"entire original independent source-copy preparer restored")
    old_defs,new_defs=module.definitions(previous),module.definitions(selected)
    need(old_defs.keys()==new_defs.keys()and[n for n in old_defs if old_defs[n]!=new_defs[n]]==["need","main"],"only explicit preparation entry and error label changed")
    copy_loop=bind(package/"basis-complete-copy-loop.txt")
    need(previous.count(copy_loop)==selected.count(copy_loop)==1,"entire original stable full-copy loop unchanged")
    parent=json.loads(bind(package/"parent-owner-v1/publication-manifest.json","e0b50a1c2954c0c0b3e003fa8b82c254295939176efc00bc62858116f93bdf02"))
    mapping=json.loads(bind(package/"parent-members.json"))
    need(set(mapping)=={r["path"]for r in parent["files"]},"every complete v1 parent member retained")
    for row in parent["files"]:
        q=package/mapping[row["path"]];raw=bind(q,row["sha256"])
        need(len(raw)==row["bytes"]and records[str(q)]["mode"]==row["mode"],"all original v1 source bytes and modes")
    transition=json.loads(bind(package/"helper-v1-to-v2-inverse.json"))
    inverse=bind(helper).decode()
    for edit in reversed(transition["edits"]):
        need(inverse.count(edit["after"])==edit["count"],"complete helper v2 inverse count")
        inverse=inverse.replace(edit["after"],edit["before"],edit["count"])
    need(inverse.encode()==bind(package/mapping["candidate-tests/current_runtime_generator_owner_inverse.py"]),"entire v1 helper recovered")
    archives=[]
    for name,digest,count in (("current-generator-original26","30249ad9a07bdf4aa63051199476e82167ad56feecac988137fb381556f48644",27),
                              ("current-generator-candidate","9fcbeccffeaa4aad12e5662cb35739baf94f880ba54944ceea62b052e1ba47c2",10),
                              ("current-generator131-source","08a61e25450142adcdcd9741ea298d2bcbfd9063fa195c2d824574217e394e88",63)):
        root=package/"original-archives"/name
        raw=base64.b64decode(b"".join(bind(root/"complete.tar.xz.b64").split()),validate=True);need(sha(raw)==digest,"complete fixed original archive")
        mr=bind(root/"manifest.json");m=json.loads(mr);pins=dict(m["files"])
        if name=="current-generator131-source":pins["package-manifest.json"]=dict(bytes=len(mr),sha256=sha(mr),mode=420)
        seen=set()
        with tarfile.open(fileobj=io.BytesIO(raw),mode="r:xz")as tar:
            for member in tar:
                need(member.isfile()and member.name in pins and member.name not in seen,"exact original archive member")
                p=Path(member.name);need(not p.is_absolute()and".."not in p.parts,"safe original name")
                content=tar.extractfile(member).read();row=pins[member.name]
                need(len(content)==member.size==row["bytes"]and sha(content)==row["sha256"]and member.mode==row["mode"],"all original source bytes and modes")
                seen.add(member.name)
        need(seen==set(pins)and len(seen)==count,"entire original archive denominator")
        archives.append(dict(name=name,members=count,sha256=digest))
    for spelling,row in list(records.items()):
        bind(Path(spelling),row["sha256"])
    return dict(schema="heptatorch.original-generator131.owner-source-verification.v1",
        status="PASS_COMPLETE_SOURCE_INVERSES_AND_100_ORIGINAL_ARCHIVE_MEMBERS_ONLY",
        source_inverses=inverses,preparer_inverse=preparation,original_archives=archives,inputs=records,all_inputs_unchanged=True,
        current31_objects_changed=False,original131_cases_modified=False,native_or_Torch_executed=False,
        whole35_status="OPEN",full_pytorch_rewrite_complete=False)
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"all assertions and isolation")
    r=verify()
    with a.output.open("x")as f:f.write(json.dumps(r,indent=2,sort_keys=True)+"\n")
    print(json.dumps({k:r[k]for k in("status","current31_objects_changed","native_or_Torch_executed")}))
if __name__=="__main__":main()
