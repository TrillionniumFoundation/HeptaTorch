#!/usr/bin/env python3
"""Derive a reference-only CI around complete retained diagonal native/cold/pure evidence."""
import argparse, ast, difflib, hashlib, json, os
from pathlib import Path

OLD_TEST="tests/rankn_slice_backward60004_corrected2364_reference_v1"
NEW_TEST="tests/rankn_diagonal_backward60005_successor_v2_reference_v1"
OLD_CI="tools/ci/slice_backward60004_corrected2364_reference_v1"
NEW_CI="tools/ci/diagonal_backward60005_successor_v2_reference_v1"
OLD_STEM="slice-backward60004-corrected2364-reference"
NEW_STEM="diagonal-backward60005-successor-v2-reference"
DATA="evidence/rankn-diagonal-backward60005-successor-retained-carriers-v1"

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def replace(text,before,after,count=1):
    assert text.count(before)==count,(before,text.count(before),count)
    return text.replace(before,after)
def namespace(text):
    for before,after in ((OLD_TEST,NEW_TEST),(OLD_CI,NEW_CI),(OLD_STEM,NEW_STEM),
                         ("slice60004","diagonal60005"),("slice-backward60004","diagonal-backward60005"),
                         ("Slice backward60004 corrected2364","Diagonal backward60005 successor2379")):
        text=text.replace(before,after)
    return text

def main():
    p=argparse.ArgumentParser()
    for name in ("parent","core","inputs","transport","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args();parent=a.parent.resolve(strict=True);core=a.core.resolve(strict=True);inputs=a.inputs.resolve(strict=True)
    transport=json.loads(a.transport.read_bytes())
    assert transport["schema"]=="heptatorch.diagonal60005.local-archive-carrier-source-map.v1"
    out=a.output.absolute();assert out.parent.resolve(strict=True)==out.parent and not out.exists()
    out.mkdir();repo=out/"repository";repo.mkdir()
    files={};inverse={}
    def put(rel,raw,before=None,parent_path=None):
        if isinstance(raw,str):raw=raw.encode()
        assert rel not in files and not Path(rel).is_absolute() and ".." not in Path(rel).parts
        path=repo/rel;path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb") as f:os.fchmod(f.fileno(),0o644);assert f.write(raw)==len(raw);f.flush();os.fsync(f.fileno())
        assert path.read_bytes()==raw
        files[rel]=pin(raw)
        if before is not None:
            if isinstance(before,bytes):before=before.decode()
            after=raw.decode();delta=list(difflib.ndiff(before.splitlines(keepends=True),after.splitlines(keepends=True)))
            assert "".join(difflib.restore(delta,1))==before and "".join(difflib.restore(delta,2))==after
            inverse[rel]=dict(parent_path=parent_path,before=pin(before.encode()),after=pin(raw),
                              before_text=before,after_text=after,whole_ndiff=delta)
    result=json.loads((core/"core-source-result.json").read_bytes())
    for rel,wanted in result["files"].items():
        raw=(core/"repository"/rel).read_bytes();assert pin(raw)==wanted;put(rel,raw)
    assert len(files)==30
    for rel,value in transport["files"].items():
        assert rel.startswith(DATA+"/");raw=Path(value["local_path"]).read_bytes()
        assert pin(raw)==value["identity"];put(rel,raw)
    assert len(transport["files"])==6
    config=dict(schema="heptatorch.diagonal60005.retained-archive-transport.v1",stages=transport["stages"],
                product_execution=False,original_process_rerun=False)
    put(NEW_CI+"/archives.json",enc(config))
    config_sha=files[NEW_CI+"/archives.json"]["sha256"]
    restore=(inputs/"restore_originals_v2.py").read_bytes()
    assert pin(restore)["git_blob_sha1"]=="017fd370e599f5c90c1ca516c6ae1181a5c1f37b"
    put(NEW_CI+"/restore_originals.py",restore)
    ref_sha=files[NEW_TEST+"/reference-source-lock.json"]["sha256"]
    old_ref=json.loads((parent/OLD_TEST/"reference-source-lock.json").read_bytes())
    old_ref_sha=pin((parent/OLD_TEST/"reference-source-lock.json").read_bytes())["sha256"]
    for name in ("capture.py","archive.py","verify.py"):
        before=(parent/OLD_CI/name).read_text();text=namespace(before)
        if name=="archive.py":
            text=replace(text,'p.add_argument("--production-root", type=Path, default=Path("/tmp/heptatorch_corrected2364_archive_recovery_ci_v1"))',
                         'p.add_argument("--production-root", type=Path, required=True)')
        if name=="verify.py":
            text=replace(text,old_ref_sha,ref_sha)
            text=replace(text,'len(installed_names) == 21','len(installed_names) == 22')
            text=replace(text,'"the complete original exact21 staging result"','"the complete original exact22 staging result"')
            text=replace(text,'"all21 actual original staging sources"','"all22 actual original staging sources"')
        put(NEW_CI+"/"+name,text,before,OLD_CI+"/"+name)
    readme="""# Direct diagonal_backward60005 reference-only CI

This independent workflow consumes the complete original successor2379 cold, native264 and pure264 archives as data. It runs no compiler, native executable or replay. It installs the frozen official CPU wheel in an independent private Python3.12 prefix, captures the unchanged132 recipes in both release orders through aten.diagonal_backward, and compares all35,904 raw fields without Version exemptions, byte rewriting or numerical tolerance.

The original plan contains2,148 public refusal observations:1,884 shared ordinary-argument errors and264 rank65 finite-domain observations. Each shared input is tied to the complete original native frame and unchanged Owner. Rank65 results are retained without asserting cross-runtime equivalence. The264 late rollback and264 stale-token controls remain native-only evidence. Empty storage pointers are recorded without equating empty allocations.

The complete three archived populations are bound before installing Torch. Every retained compressed byte, member byte, mode, original manifest, original process receipt, original SOURCE report,135 cold artifacts and the actual9023488-byte ELF is checked. Restored metadata is new metadata; historical inode/ns values are retained separately. The original966/0 cold H is read in full. No prior2364 or old local2379 qualification is transferred.

The original private12567-file wheel/installation checks,11 loaded members, independent copying, exclusive lock, four-thread environment constants and900-second reference supervisor are preserved. The capture records real exceptions and weak-reference release observations. A collection success alone does not satisfy the final comparison.

Both full and compact archives preserve the original capture, raw17 fields, exception text, process receipts, full installation manifests, source before/after records, retained-native admission and strict comparison. The full archive additionally retains the original production bytes and private installation. The compact omission set is explicit. A new push is the only intended execution; actual Torch/comparison results remain null in the source package.
"""
    put(NEW_CI+"/README.md",readme,(parent/OLD_CI/"README.md").read_bytes(),OLD_CI+"/README.md")
    lock_parent=json.loads((parent/OLD_CI/"source-lock.json").read_bytes())
    native_lock=json.loads((repo/NEW_TEST/"reference-source-lock.json").read_bytes())
    lock=dict(schema="heptatorch.diagonal60005.reference-ci-sources.v1",
              template_head=lock_parent["template_head"],template_run_id=lock_parent["template_run_id"],
              template_master="184d902bb37093a1597a38a0b0864203ced4e287",
              source_publication_head="0b998f89dc2848e8a835dac4c7dd75898c7ee791",
              reference_source_lock=ref_sha,archive_transport_config=config_sha,
              files=dict(sorted(files.items())),fixed_production_source=native_lock["actual_own_source"],
              fixed_native=native_lock["native_execution"]["native"],
              counts=dict(recipes=132,lifecycles=264,snapshots=2112,fields=35904,shared_public_errors=1884,rank65_domain_observations=264),
              contract_population="Every invoked reference, custody and read-only retained-archive source plus every complete immutable carrier. Workflow and this lock are observed in full without a self-hash.",
              scope="First direct official diagonal capture and strict comparison against its own retained successor2379 native/pure/cold.",
              native_execution=False,actual_reference=None,actual_comparison=None)
    put(NEW_CI+"/source-lock.json",enc(lock),(parent/OLD_CI/"source-lock.json").read_bytes(),OLD_CI+"/source-lock.json")
    contract=files[NEW_CI+"/source-lock.json"]["sha256"]
    original=(parent/".github/workflows"/(OLD_STEM+".yml")).read_text();text=namespace(original)
    text=text.replace(old_ref_sha,ref_sha)
    old_ci_sha=pin((parent/OLD_CI/"source-lock.json").read_bytes())["sha256"];text=text.replace(old_ci_sha,contract)
    vp=files[NEW_CI+"/verify.py"];old_vp=pin((parent/OLD_CI/"verify.py").read_bytes())
    text=replace(text,f'len(b)=={old_vp["bytes"]}',f'len(b)=={vp["bytes"]}')
    text=replace(text,old_vp["sha256"],vp["sha256"])
    text=replace(text,"          /tools/ci/corrected2364_archive_recovery_v1/","          /"+DATA+"/")
    begin=text.index("    - name: Restore corrected2364 archives")
    end=text.index("    - name: Install and verify",begin)
    block="""    - name: Restore the complete original diagonal cold native and pure records as data
      id: restore_originals
      run: |
        work="$RUNNER_TEMP/diagonal-backward60005-successor-v2-reference-ci"
        originals="$RUNNER_TEMP/diagonal-backward60005-successor-v2-production-originals"
        python3.12 -I -S -B "$GITHUB_WORKSPACE/tools/ci/diagonal_backward60005_successor_v2_reference_v1/restore_originals.py" \\
          --repository "$GITHUB_WORKSPACE" \\
          --config "$GITHUB_WORKSPACE/tools/ci/diagonal_backward60005_successor_v2_reference_v1/archives.json" \\
          --config-sha256 CONFIG_SHA --output "$originals"
        mkdir "$work/production-recovery"
        cp -- "$originals/restore-report.json" "$work/production-recovery/restore-report.json"
        python3.12 -I -S -B "$GITHUB_WORKSPACE/tests/rankn_diagonal_backward60005_successor_v2_reference_v1/admit_native.py" \\
          --repository "$GITHUB_WORKSPACE" --production-root "$originals" \\
          --output "$work/native-admission.json" --reference-source-lock-sha256 REFERENCE_SHA
"""
    block=block.replace("CONFIG_SHA",config_sha).replace("REFERENCE_SHA",ref_sha)
    text=text[:begin]+block+text[end:]
    text=replace(text,"Prepare the complete21 staged reference namespace","Prepare the complete22 staged reference namespace")
    text=replace(text,'--production-root /tmp/heptatorch_corrected2364_archive_recovery_ci_v1 --output',
                 '--production-root "$RUNNER_TEMP/diagonal-backward60005-successor-v2-production-originals" --output')
    text=replace(text,'value["shared_public_error_comparisons"]==1920','value["shared_public_error_comparisons"]==1884')
    text=replace(text,'        assert len(value["step_stride_outside_native_domain"])==264\n',"")
    text=replace(text,'value["rank65_outside_native_domain"]+value["step_stride_outside_native_domain"]','value["rank65_outside_native_domain"]')
    text=replace(text,'        assert all(x["native_status"] is None and x["native_frame_present"] is False for x in value["step_stride_outside_native_domain"])\n',"")
    text=replace(text,'          --output "$RUNNER_TEMP/diagonal-backward60005-successor-v2-reference-artifacts"\n',
                 '          --output "$RUNNER_TEMP/diagonal-backward60005-successor-v2-reference-artifacts" \\\n          --production-root "$RUNNER_TEMP/diagonal-backward60005-successor-v2-production-originals"\n')
    assert "corrected2364_archive_recovery" not in text and "step_stride" not in text
    workflow=".github/workflows/"+NEW_STEM+".yml";put(workflow,text,original,".github/workflows/"+OLD_STEM+".yml")
    # The three independent installation/private-copy/recheck scripts differ only in namespace.
    import yaml
    old_yaml=yaml.safe_load(original);new_yaml=yaml.safe_load(text)
    old_steps={x.get("id"):x for x in old_yaml["jobs"]["public-reference"]["steps"]}
    new_steps={x.get("id"):x for x in new_yaml["jobs"]["public-reference"]["steps"]}
    for key in ("install","private","recheck"):
        assert new_steps[key]["run"]==namespace(old_steps[key]["run"]),key
    assert len(new_yaml["jobs"]["public-reference"]["steps"])==17
    assert new_yaml["jobs"]["public-reference"]["env"]==old_yaml["jobs"]["public-reference"]["env"]
    assert new_yaml["jobs"]["public-reference"]["timeout-minutes"]==120
    assert new_yaml["on"]["push"]["branches"]==["codex/hia-native-20261210-closure"]
    asts=[]
    for rel in files:
        if rel.endswith(".py"):ast.parse((repo/rel).read_bytes(),filename=rel);asts.append(rel)
    result=dict(schema="heptatorch.diagonal60005.reference-ci-generation.v1",status="PASS_SOURCE_ONLY",
                files=files,file_count=len(files),contract_files=len(lock["files"]),AST=asts,
                parent_core_result=pin((core/"core-source-result.json").read_bytes()),
                reference_source_lock=ref_sha,CI_contract=contract,archive_config=config_sha,
                private_installation_scripts_namespace_only=True,steps=17,
                native_executed=False,Torch_executed=False,actual_reference=None,actual_comparison=None)
    (out/"ci-whole-inverses.json").write_bytes(enc(inverse));(out/"ci-source-result.json").write_bytes(enc(result))
    print(json.dumps({k:result[k] for k in ("status","file_count","contract_files","reference_source_lock","CI_contract","steps")},sort_keys=True))
if __name__=="__main__":main()
