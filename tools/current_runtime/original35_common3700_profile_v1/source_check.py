#!/usr/bin/env python3
"""Check the complete source-only original35 current3700 adapter and its old gates."""
import argparse,ast,hashlib,json,stat,types
from pathlib import Path

HERE=Path(__file__).resolve().parent
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(value):return (json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
def read(path):
    p=Path(path);a=p.lstat();raw=p.read_bytes();b=p.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and
         (a.st_dev,a.st_ino,a.st_mode,a.st_nlink,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==
         (b.st_dev,b.st_ino,b.st_mode,b.st_nlink,b.st_size,b.st_mtime_ns,b.st_ctime_ns),
         "stable complete ordinary source")
    return raw
def module(path,raw):
    m=types.ModuleType("source_check_"+path.stem);m.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--expected-lock-sha256",required=True)
    ap.add_argument("--recorded-builds",required=True,type=Path)
    ap.add_argument("--output",required=True,type=Path)
    a=ap.parse_args()
    lockraw=read(HERE/"source-lock.json")
    need(pin(lockraw)["sha256"]==a.expected_lock_sha256,"explicit entire source lock")
    lock=json.loads(lockraw);files={}
    for name,want in lock["files"].items():
        rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts,"source closure")
        raw=read(HERE/rel);need(pin(raw)==want,"whole source "+name)
        if rel.suffix==".py":ast.parse(raw,filename=name)
        files[name]=raw
    actual={p.relative_to(HERE).as_posix() for p in HERE.iterdir() if p.is_file() and p.name!="source-lock.json"}
    actual.update(p.relative_to(HERE).as_posix() for p in (HERE/"current-receipt-reader").iterdir() if p.is_file())
    need(actual==set(files),"closed complete production source population")
    def bind(path,expected=None):
        raw=read(path);need(expected is None or pin(raw)["sha256"]==expected,"complete source callback")
        return raw
    D=module(HERE/"derive_profile.py",files["derive_profile.py"])
    D.verify_all(HERE,bind,files["policy.json"])
    B=module(HERE/"builder_bridge.py",files["builder_bridge.py"])
    staged,staged_inverse=B.staged_builder(bind)
    need(len(staged)==18797 and pin(staged)["sha256"]==B.STAGED_BUILD,
         "complete original source checker and all four whole edits")
    profile=json.loads(files["policy.json"])
    original_builds=[read(a.recorded_builds/name/"build.json") for name in ("native-first","native-second")]
    for raw,want in zip(original_builds,profile["builds"],strict=True):need(pin(raw)==want,"whole recorded actual build")
    build=json.loads(original_builds[0]);second=json.loads(original_builds[1])
    need(build["units"]==second["units"] and len(build["units"])==32,
         "recorded whole original unit identities")
    q=dict(functions=3700,units=32,source_sha256=profile["source"]["sha256"],
           native_sha256=profile["native"]["sha256"],
           source_manifest=profile["paired"]+"/partition/manifest.json",
           object_sha256={u["name"]:u["object_sha256"] for u in build["units"]})
    original=files["basis-qualification.py"]
    recipe,proof=B.qualification_recipe(original,q,bind)
    derived,_=B.derive(original,[(r["label"],r["before"],r["after"]) for r in recipe["replacements"]])
    ast.parse(derived)
    need(proof["whole_original_inverse"] and len(proof["edits"])==5,
         "whole original qualification file with five explicit actual-image edits")
    fake_manifest={"runtime":{"path":"runtime.hepta"},
                   "units":[{"name":u["name"],"path":u["name"]+".hepta"} for u in build["units"]]}
    paths=B.expected_physical_paths(Path("/unexecuted-original-repository"),
        Path(profile["paired"])/"native-first",Path(q["source_manifest"]),fake_manifest)
    need(len(paths)==len(set(paths))==146,
         "all original physical-reader path roles remain distinct with true partition source")
    # This fixture is a source-only path-role check. It is never a build receipt,
    # manifest on disk, returned runtime profile, or physical admission.
    controls=[]
    for name in ("profile.py","builder_bridge.py","profile-inverse.json","builder-bridge-inverse.json",
                 "basis-I64-3395-profile.py","basis-I64-3395-builder_bridge.py","policy-inverse.json"):
        original_raw=files[name]
        changed=bytes([original_raw[0]^1])+original_raw[1:]
        def badbind(path,expected=None):
            raw=changed if Path(path)==HERE/name else read(path)
            if expected is not None:need(pin(raw)["sha256"]==expected,"deliberately corrupted whole source")
            return raw
        try:D.verify_all(HERE,badbind,files["policy.json"])
        except (ValueError,AssertionError,UnicodeError,json.JSONDecodeError):controls.append(dict(name=name,status="REJECTED"))
        else:raise AssertionError("corrupted source accepted "+name)
    for name,key,value in [("wrong_source","source_sha256","0"*64),
                           ("wrong_native","native_sha256","0"*64),
                           ("old_function_census","functions",3395),
                           ("old_unit_census","units",29),
                           ("missing_object","object_sha256",dict(list(q["object_sha256"].items())[:-1]))]:
        bad=dict(q);bad[key]=value
        try:B.qualification_recipe(original,bad,bind)
        except (ValueError,AssertionError):controls.append(dict(name=name,status="REJECTED"))
        else:raise AssertionError("bad qualification source accepted "+name)
    for name,raw in files.items():need(read(HERE/name)==raw,"all complete source bytes reread")
    need(read(HERE/"source-lock.json")==lockraw,"source lock unchanged")
    report=dict(schema="heptatorch.original35.actual3700.complete-profile-source-check.v1",
        status="PASS_COMPLETE_WHOLE_PROFILE_BRIDGE_QUALIFICATION_SOURCE_ONLY",
        source_files=len(files)+1,inputs={n:pin(r) for n,r in files.items()},
        source_lock=pin(lockraw),profile_whole_inverse=json.loads(files["profile-inverse.json"]),
        bridge_whole_inverse=json.loads(files["builder-bridge-inverse.json"]),
        staged_original_builder_inverse=staged_inverse,
        complete_original_qualification_inverse=proof,
        complete_original_qualification=pin(original),derived_qualification=pin(derived),
        actual_32_unit_path_roles_checked_without_physical_admission=paths,
        all_original_146_path_roles_unique=True,
        complete_source_corruption_and_profile_controls=controls,
        unchanged_current_receipt_reader_sources=12,
        actual_current_pair_reader_executed=False,
        actual_capacity_replay_executed=False,
        complete_current_to_original800_callback_still_required=True,
        same_image_F64_1124_1175_188_11_still_required=True,
        original206_221_2829_and_35_16365_still_required=True,
        original_fourteen_field_qualification=False,original35_numerically_qualified=False,
        native_Torch_or_Owner_capture_executed=False)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"report.json").write_bytes(encode(report))
    print(json.dumps({k:report[k] for k in ("status","source_files","all_original_146_path_roles_unique",
        "unchanged_current_receipt_reader_sources","original35_numerically_qualified")},sort_keys=True))
if __name__=="__main__":main()
