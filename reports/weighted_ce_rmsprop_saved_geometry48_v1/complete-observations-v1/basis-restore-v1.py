#!/usr/bin/env python3
"""Restore all original records and replay the unchanged public training comparator."""
import argparse,base64,hashlib,io,json,lzma,os,stat,sys,tarfile
from pathlib import Path
PIN_ARCHIVE={"bytes":299324,"sha256":"9c101746a3f8a39e938b66577262e10d165666f41618832d7edf25ca45dbafbe"}
PIN_TAR={"bytes":103075840,"sha256":"3a20f9b1b034a0658df9f1deafcb9682cedfd0ab5082b1a4e5a9657120fac62c"}
PIN_XZ={"bytes":5585148,"sha256":"3b27659ff1124b344d83d44f9dbc5579dc223fbc120518154d7f94f1ea0ae0d3"}
PIN_COMPARISON={"bytes":122031,"sha256":"721a5b592846827e13a93677dbaf19b75c0d632c890d377c7b509d163034db43"}
PIN_COMPARATOR={"bytes":37218,"sha256":"35f1c015c886775be7387fc64cf06158d7dc95e298c28ef6a55638ed1b04e6ac"}
HROOT="/tmp/HeptaTorch-weighted-ce-rmsprop-saved3595-e2e48-H-v1"
REFERENCE="/tmp/HeptaTorch-weighted-ce-rmsprop3595-e2e48-H-v2/reference-observed-v1"
EXPECTED_COUNTS=dict(snapshots=3936,field_comparisons=47232,float32_words=17712,
 exact_float32_words=17576,within_frozen_tolerance_words=136,exact_float64_step_words=336,
 exact_i64_words=192,replayed_frames=16656,replayed_snapshots=3936)
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def checked(path,want):
    p=Path(path);a=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input "+str(p))
    raw=p.read_bytes();z=p.lstat()
    need(pin(raw)==want and all(getattr(a,k)==getattr(z,k) for k in
       ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input "+str(p))
    return raw
def save(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as stream:stream.write(raw)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    g=ap.add_mutually_exclusive_group(required=True);g.add_argument("--xz",type=Path);g.add_argument("--parts",type=Path)
    ap.add_argument("--archive",type=Path,required=True);ap.add_argument("--output",type=Path,required=True)
    a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated unchanged saved-data replay")
    archive_raw=checked(a.archive,PIN_ARCHIVE);archive=json.loads(archive_raw)
    need(archive["status"]=="PASS_ALL_ORIGINAL_FILES_PACKED" and archive["file_count"]==448 and
         archive["total_original_bytes"]==102757916 and archive["tar"]==PIN_TAR and
         archive["comparison"]==PIN_COMPARISON and archive["counters"]==EXPECTED_COUNTS,
         "whole original archive scope")
    if a.xz:packed=checked(a.xz,PIN_XZ)
    else:
        index=json.loads((a.parts/"parts.json").read_bytes())
        need(index["xz"]==PIN_XZ and len(index["parts"])==125,"all original compact parts")
        pieces=[];offset=0
        for i,row in enumerate(index["parts"]):
            need(row["path"]==f"part-{i:03d}.base64" and row["offset"]==offset,"complete ordered part population")
            text=checked(a.parts/row["path"],row["text"]);raw=base64.b64decode(text,validate=True)
            need(pin(raw)==row["raw"],"complete raw part");pieces.append(raw);offset+=len(raw)
        packed=b"".join(pieces);need(pin(packed)==PIN_XZ,"whole original compact XZ")
    decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=1<<30)
    raw=decoder.decompress(packed,max_length=PIN_TAR["bytes"]+1)
    need(decoder.eof and not decoder.unused_data and decoder.check==lzma.CHECK_CRC64 and pin(raw)==PIN_TAR,
         "single complete CRC64 XZ stream and exact original TAR")
    a.output=a.output.absolute();a.output.mkdir(parents=True,exist_ok=False);tree=a.output/"files"
    rows=archive["files"];by_member={r["member"]:r for r in rows}
    need(len(rows)==len(by_member)==448 and len({r["original_path"] for r in rows})==448,
         "all original unique file and member identities")
    original_paths=set()
    with tarfile.open(fileobj=io.BytesIO(raw),mode="r:") as tf:
        members=tf.getmembers()
        need(len(members)==448 and [m.name for m in members]==[r["member"] for r in rows],"exact original TAR ordering")
        for member,row in zip(members,rows,strict=True):
            need(member.isfile() and not member.issym() and not member.islnk() and member.mode==row["mode"] and
                 0<=row["mode"]<=0o777 and member.size==row["pin"]["bytes"],"original regular file mode and extent")
            p=Path(row["original_path"]);need(p.is_absolute() and ".." not in p.parts,"ordinary original absolute source path")
            data=tf.extractfile(member).read();need(pin(data)==row["pin"],"entire original file bytes")
            physical=row["physical_identity"]
            need(stat.S_ISREG(physical["st_mode"]) and physical["st_nlink"]==1 and physical["st_size"]==len(data),
                 "original captured physical identity")
            dest=tree/str(p).lstrip("/");save(dest,data);os.chmod(dest,row["mode"])
            need(checked(dest,row["pin"])==data and stat.S_IMODE(dest.stat().st_mode)==row["mode"],"exact recovered bytes and modes")
            original_paths.add(str(p))
    need(sum(r["pin"]["bytes"] for r in rows)==102757916,"all original raw bytes")
    def local(p):return tree/str(p).lstrip("/")
    original_comparison_raw=checked(local(HROOT+"/comparison-observed-v2/report.json"),PIN_COMPARISON)
    actual=json.loads(original_comparison_raw)
    need(actual["difference_count"]==0 and actual["differences"]==[] and actual["counters"]==EXPECTED_COUNTS,
         "whole actual original comparison")
    source=HROOT+"/package/source";comparator_path=local(source+"/compare.py")
    comparator=checked(comparator_path,PIN_COMPARATOR)
    # Preserve the complete comparator text. Relocate only original input names.
    ancestors=set()
    for p in original_paths:
        for parent in Path(p).parents:
            if str(parent)!="/":ancestors.add(str(parent))
    PlainPath=Path
    class RelocatedPath(type(PlainPath())):
        def __new__(cls,*parts):
            p=PlainPath(*parts);s=str(p)
            if s in original_paths or s in ancestors:p=tree/s.lstrip("/")
            return super().__new__(cls,p)
    namespace=dict(__name__="unchanged_saved_public_comparison",__file__=str(comparator_path),__package__=None)
    exec(compile(comparator,str(comparator_path),"exec"),namespace)
    namespace["Path"]=RelocatedPath
    previous=sys.argv
    sys.argv=[str(comparator_path),"--source",source,"--native",HROOT+"/native-observed-v1",
              "--reference",REFERENCE,"--manifest-sha256","833d77cfd9c44fbfd40ccaa5fdb2adb8094ec73a623ad0f0a4d28004bb753766",
              "--output",str(a.output/"replay")]
    try:rc=namespace["main"]()
    finally:sys.argv=previous
    need(rc==0,"unchanged full saved comparator")
    replay_raw=(a.output/"replay/report.json").read_bytes();replay=json.loads(replay_raw)
    for key in ("status","cases","cycles","counters","difference_count","differences","policy","wire_totals","wire_cases",
                "source","native","cases_file","fixed_reference","native_observation","audit","native_executed_here",
                "Torch_executed_here","process_memory_accessed","original_14_field_CE_E2E_matrix_replaced",
                "full_PyTorch_rewrite_complete"):
        need(replay[key]==actual[key],"same original full comparison result "+key)
    need(replay["audit"]==dict(process_attempts=0,Torch_import_attempts=0),"pure zero-attempt replay")
    for row in rows:checked(local(row["original_path"]),row["pin"])
    result=dict(schema="heptatorch.weighted-rmsprop48.complete-independent-saved-replay.v1",
        status="PASS_ALL448_COMPLETE_FILES_AND_UNCHANGED_PUBLIC_COMPARATOR",files=448,bytes=102757916,
        all_original_modes_restored=True,all_64_bit_values_parsed_losslessly=True,
        original_H_physical_identity_not_projected_to_local_copy=True,
        comparator_bytes_unchanged=True,path_relocation_adapter_only=True,archive=PIN_ARCHIVE,tar=PIN_TAR,xz=PIN_XZ,
        original_comparison=PIN_COMPARISON,local_replay=pin(replay_raw),counters=replay["counters"],wire_totals=replay["wire_totals"],
        difference_count=0,native_executed_here=False,Torch_executed_here=False,process_memory_accessed=False,
        original_14_field_Owner_qualification_replaced=False,full_PyTorch_rewrite_complete=False)
    save(a.output/"restore-report.json",(json.dumps(result,sort_keys=True,indent=2)+"\n").encode())
    print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
