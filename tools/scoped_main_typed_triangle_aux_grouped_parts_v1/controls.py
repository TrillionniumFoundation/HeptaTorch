#!/usr/bin/env python3
"""Pure source/metadata/ordinary-ZIP controls for the grouped failure receiver; no native execution."""
import hashlib
import importlib.util
import json
import stat
import sys
import tempfile
from pathlib import Path
import warnings
import zipfile

HERE=Path(__file__).resolve().parent
RECEIVER_ID={"bytes":84501,"sha256":"e629c996ccc849c2f7cbf71896176fc52b3ecb9f055385b7eafaad8a2ffa5171"}

def main():
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    path=HERE/"receive.py"
    raw=path.read_bytes()
    assert dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())==RECEIVER_ID
    spec=importlib.util.spec_from_file_location("complete_grouped_receiver_source_controls",path)
    receiver=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),receiver.__dict__)
    contract_raw=(HERE/"source-contract.json").read_bytes()
    assert receiver.identity(contract_raw)==receiver.CONTRACT_ID
    contract=receiver.parse_json(contract_raw)
    fixed=contract["fixed_inputs"]["observed_census"]
    prior_raw=(receiver.ROOT/fixed["path"]).read_bytes()
    assert receiver.identity(prior_raw)==dict(bytes=fixed["bytes"],sha256=fixed["sha256"])
    prior=receiver.parse_json(prior_raw)
    accepted,rejected=[],[]
    def accept(label,call,check):
        result=call()
        assert check(result),label
        accepted.append(label)
        return result
    def reject(label,call):
        try:
            call()
        except (AssertionError,ValueError,KeyError,FileNotFoundError,zipfile.BadZipFile):
            rejected.append(label)
            return
        raise AssertionError("control was incorrectly admitted: "+label)
    shape=accept("whole actual1078-file metadata census",
        lambda:receiver.group_layout(prior["complete_files"],contract),
        lambda result:result["bytes"]==271120489 and result["part_count"]==262
            and [row["file_count"] for row in result["groups"]]==[9,9,28,175,435,422]
            and [row["part_count"] for row in result["groups"]]==[52,19,59,57,61,14])
    def changed_files():
        return json.loads(json.dumps(prior["complete_files"]))
    for label,mutate in (
        ("duplicate complete original path",lambda rows:rows.append(rows[-1].copy())),
        ("omitted original empty stream",lambda rows:rows.pop(next(index for index,row in enumerate(rows)
                                                                  if row["identity"]["bytes"]==0))),
        ("wrong original order",lambda rows:rows.reverse()),
        ("noncanonical original path",lambda rows:rows[0].update(path="../outside")),
        ("boolean whole-file size",lambda rows:rows[0]["identity"].update(bytes=True)),
        ("negative whole-file size",lambda rows:rows[0]["identity"].update(bytes=-1)),
        ("one file larger than64MiB",lambda rows:rows[0]["identity"].update(bytes=(64<<20)+1)),
        ("malformed complete identity",lambda rows:rows[0]["identity"].update(sha256="not-a-digest")),
        ("extra whole-file field",lambda rows:rows[0].update(unexpected=True))):
        rows=changed_files()
        mutate(rows)
        reject(label,lambda rows=rows:receiver.group_layout(rows,contract))
    maximum=64<<20
    sizes=[maximum,0,maximum-1,1,1,maximum-1,maximum,maximum,maximum]
    synthetic=[dict(path="original-files/"+chr(97+index),role="synthetic-metadata-control",
                    identity=dict(bytes=size,sha256="0"*64)) for index,size in enumerate(sizes)]
    boundary=json.loads(json.dumps(contract))
    boundary["group_partition"]=[
        dict(index=0,bytes=maximum,files=2,part_count=64,first_file="original-files/a",last_file="original-files/b"),
        dict(index=1,bytes=maximum,files=2,part_count=64,first_file="original-files/c",last_file="original-files/d"),
        dict(index=2,bytes=maximum,files=2,part_count=64,first_file="original-files/e",last_file="original-files/f"),
        dict(index=3,bytes=maximum,files=1,part_count=64,first_file="original-files/g",last_file="original-files/g"),
        dict(index=4,bytes=maximum,files=1,part_count=64,first_file="original-files/h",last_file="original-files/h"),
        dict(index=5,bytes=maximum,files=1,part_count=64,first_file="original-files/i",last_file="original-files/i")]
    boundary["exact_original_selection"]=dict(files=9,bytes=6*maximum,part_jobs=384,group_count=6)
    exact=accept("six exact64MiB groups and boundary empty file metadata",
        lambda:receiver.group_layout(synthetic,boundary),
        lambda result:result["part_count"]==384 and result["files"][1]["group_index"]==0
            and result["files"][1]["group_offset"]==maximum
            and result["files"][2]["group_index"]==1 and result["files"][2]["group_offset"]==0)
    over=json.loads(json.dumps(synthetic))
    over[-1]["identity"]["bytes"]+=1
    reject("oversized last complete file cannot be sliced",lambda:receiver.group_layout(over,boundary))
    empty=json.loads(json.dumps(synthetic))
    for row in empty:
        row["identity"]["bytes"]=0
    reject("zero-byte overall stream is not a successful group preparation",
           lambda:receiver.group_layout(empty,boundary))
    with tempfile.TemporaryDirectory(prefix="complete-group-source-controls-") as directory:
        base=Path(directory)
        ordinary=base/"ordinary"
        ordinary.mkdir()
        originals={"reference/readback.json":b"full-original-reference\n",
                   "nested/payload-plan.json":b"full-original-plan\n","empty.stderr":b""}
        for name,value in originals.items():
            receiver.copy_complete(ordinary/name,value)
        expected={name:receiver.identity(value) for name,value in originals.items()}
        accept("nested original readback and plan names plus empty stream",
               lambda:receiver.artifact_inventory(ordinary),lambda result:result==expected)
        receiver.copy_complete(ordinary/"readback.json",b"{}\n")
        reject("root readback self-index collision",lambda:receiver.artifact_inventory(ordinary))
        receiver.copy_complete(ordinary/"payload-plan.json",b"{}\n")
        accept("final root indexes and every nested original remain whole",
               lambda:receiver.final_artifact_inventory(ordinary),
               lambda result:result==dict(expected,**{
                    "readback.json":receiver.identity(b"{}\n"),
                    "payload-plan.json":receiver.identity(b"{}\n")}))
        root_plan=base/"root-plan"
        root_plan.mkdir()
        receiver.copy_complete(root_plan/"payload-plan.json",b"{}\n")
        reject("root plan self-index collision",lambda:receiver.artifact_inventory(root_plan))
        root_directory=base/"root-directory"
        root_directory.mkdir()
        (root_directory/"readback.json").mkdir()
        reject("root self-index directory collision",lambda:receiver.artifact_inventory(root_directory))
        reject("final root self-index directory collision",lambda:receiver.final_artifact_inventory(root_directory))
        bad_directory=base/"bad-directory"
        bad_directory.mkdir()
        (bad_directory/"back\\\\slash").mkdir()
        reject("noncanonical physical artifact directory",lambda:receiver.artifact_inventory(bad_directory))
        symbolic=base/"symbolic"
        symbolic.mkdir()
        receiver.copy_complete(symbolic/"real",b"whole")
        (symbolic/"alias").symlink_to(symbolic/"real")
        reject("symbolic artifact member",lambda:receiver.artifact_inventory(symbolic))
        (symbolic/"alias").unlink()
        (symbolic/"directory-alias").symlink_to(ordinary,target_is_directory=True)
        reject("symbolic artifact directory",lambda:receiver.artifact_inventory(symbolic))
        badname=base/"badname"
        badname.mkdir()
        (badname/"back\\slash").write_bytes(b"x")
        reject("noncanonical physical artifact path",lambda:receiver.artifact_inventory(badname))
        valid={
            "payload-plan.json":b"{}\n","readback.json":b"{}\n",
            "original-archive/manifest.json":b"{}\n","original-archive/SHA256SUMS":b"whole checksum text\n",
            "original-archive/native-member-readback.json":b"{}\n",
            contract["group_bundle_member"]:b"complete synthetic group bytes"}
        def make_zip(name,entries):
            path=base/name
            with warnings.catch_warnings():
                warnings.simplefilter("ignore",UserWarning)
                with zipfile.ZipFile(path,"x",compression=zipfile.ZIP_DEFLATED) as out:
                    for member,value,mode in entries:
                        info=zipfile.ZipInfo(member)
                        info.create_system=3
                        info.external_attr=mode<<16
                        info.compress_type=zipfile.ZIP_DEFLATED
                        out.writestr(info,value)
            return path
        entries=[(name,value,stat.S_IFREG|0o400) for name,value in valid.items()]
        positive=make_zip("whole.zip",entries)
        accept("all synthetic group ZIP members through CRC and EOF",
               lambda:receiver.prepared_archive(positive,contract),
               lambda result:result[0]==valid and result[1]["member_count"]==6
                   and result[1]["every_member_read_through_EOF_and_CRC"] is True)
        for label,name,altered in (
            ("duplicate ZIP member","duplicate.zip",entries+[entries[0]]),
            ("file directory canonical alias","alias.zip",entries+[("payload-plan.json/",b"",stat.S_IFDIR|0o700)]),
            ("noncanonical ZIP path","escape.zip",entries+[("../outside",b"x",stat.S_IFREG|0o400)]),
            ("symbolic ZIP member","symbolic.zip",entries+[("symbolic",b"target",stat.S_IFLNK|0o777)]),
            ("special ZIP member","fifo.zip",entries+[("fifo",b"",stat.S_IFIFO|0o600)]),
            ("missing whole required metadata","missing.zip",entries[1:]),
            ("unaccounted empty ZIP directory","empty-directory.zip",entries+[("empty/",b"",stat.S_IFDIR|0o700)])):
            target=make_zip(name,altered)
            reject(label,lambda target=target:receiver.prepared_archive(target,contract))
        truncated=base/"truncated.zip"
        truncated.write_bytes(positive.read_bytes()[:-1])
        reject("whole ZIP end record is required",lambda:receiver.prepared_archive(truncated,contract))
        constrained=dict(contract,max_total_uncompressed_bytes=sum(len(value) for value in valid.values())-1)
        reject("whole artifact uncompressed ceiling",lambda:receiver.prepared_archive(positive,constrained))
        constrained=dict(contract,max_member_bytes=1)
        reject("whole ordinary member ceiling",lambda:receiver.prepared_archive(positive,constrained))
        constrained=dict(contract,prepared_max_members=5)
        reject("complete ZIP member ceiling",lambda:receiver.prepared_archive(positive,constrained))
    result=dict(schema="heptatorch.typed-main2877.grouped-receiver.source-controls.v1",
        status="PASS_COMPLETE_GROUPED_RECEIVER_SOURCE_METADATA_AND_ZIP_CONTROLS",
        complete_receiver=receiver.identity(raw),complete_contract=receiver.identity(contract_raw),
        complete_original_census=receiver.identity(prior_raw),accepted=accepted,rejected=rejected,
        accepted_count=len(accepted),rejected_count=len(rejected),
        actual_census_group_parts=[row["part_count"] for row in shape["groups"]],
        synthetic_boundary_metadata_only=True,actual_original_artifact_downloaded=False,
        actual_original_payload_bytes_verified=False,archived_code_executed=False,
        native_or_Torch_executed=False,original_failure_reclassified=False)
    print(json.dumps(result,sort_keys=True,separators=(",",":")))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
