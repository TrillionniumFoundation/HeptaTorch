"""Independent complete-byte controls; no new native or Torch execution."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import struct
import sys
import types

HELPER_SHA = "5018ca7dfe66ff910f49123a28e4797fcf507b6c763a9ff940e9fa823025b3b1"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def bind(path, pin=None):
    raw = Path(path).read_bytes()
    if pin is not None:
        assert sha(raw) == pin
    return raw


def load(path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(bind(path), str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("repo","actual","canonical","budget","fixture","original-owner","baseline-report","baseline-owner","output"):
        parser.add_argument("--"+name,required=True,type=Path)
    args=parser.parse_args()
    repo=args.repo.resolve(strict=True)
    helper_path=repo/"tools/current_runtime/successor_image16_v1/resource_mark_owner_binding.py"
    bind(helper_path,HELPER_SHA)
    out = args.output
    out.mkdir(exist_ok=False)
    helper = load(helper_path, "resource_mark_owner_binding_controls")
    original = bind(args.original_owner, helper.OWNER)
    oldpath = repo / helper.OWNER_RELATIVE
    assert bind(oldpath,helper.OWNER)==original
    owner_dir = out / "derived-owner"
    owner_dir.mkdir()
    current = original
    edits = []
    for label, old, new in (
        ("source identity", "3c2c0a125bcac6d47075bf58fc3f78c0e7b9a0b1370757981b99dcd3793b21c6", helper.SOURCE),
        ("native identity", "7841b19051960b6fa13cb98841dbb8e4d6ead97f03e2ad65af415e1a35b03221", helper.IMAGE),
        ("profile name", "differentiable-view-r3-627", "current800-resource7-r3"),
        ("state tag", "HTVAD003", "HTSINT02"), ("backing tag", "HTOVAD03", "HTOSIN02"),
    ):
        old, new = old.encode(), new.encode()
        count = original.count(old)
        assert current.count(old) == count > 0
        current = current.replace(old, new, count)
        edits.append(dict(label=label, before_hex=old.hex(), after_hex=new.hex(), count=count))
    old_defs, new_defs = helper.definitions(original), helper.definitions(current)
    changed = [name for name in old_defs if old_defs[name] != new_defs[name]]
    proof = dict(original_path=str(oldpath), original_sha256=sha(original), derived_path="owner_view05.py",
        derived_sha256=sha(current), edits=edits, whole_byte_inverse_exact=True, changed_definitions=changed,
        unchanged_definitions={name:sha(raw) for name,raw in old_defs.items() if name not in changed})
    (owner_dir / "owner_view05.py").write_bytes(current)
    (owner_dir / "derivation.json").write_bytes(helper.encoded(proof))
    baseline_report = json.loads(bind(args.baseline_report,"4d7665b5c80b08c2612ec05186c039a20f149e77bd3bb0524c946115af6da3ef"))
    row = baseline_report["complete_owner_byte_observations"][3]
    assert row["label"] == "create-literal-F32:after" and row["length"] == 699024
    packed = bind(args.baseline_owner, row["preserved_gzip"]["sha256"])
    raw = gzip.decompress(packed)
    assert dict(bytes=len(raw), sha256=sha(raw)) == row["raw"]
    assert sha(raw)=="5b90c16dd537b27a472012c1fa28f5d5113b5cdb0d901aee3af6c87e7d6703c9"
    (out / "prior-native-probe-report.json").write_bytes(bind(args.baseline_report))
    (out / "prior-native-probe-owner-03.bin.gz").write_bytes(packed)
    owner = load(owner_dir / "owner_view05.py", "r3_full_original_owner_controls")
    snapshot = owner.decode_owner(raw)
    complete_old = owner.verify_snapshot(snapshot)
    live = [int(key) for key,words in snapshot["nodes"].items() if words[38]]
    assert len(live) == 1
    positive = out / "complete-positive-replay"
    captured = helper.capture(repo, positive,
        bind(args.actual), bind(args.canonical),bind(args.budget),bind(args.fixture),
        raw, live, bind, original_owner_derivation=proof, owner_directory=owner_dir)
    second = helper.readback(positive, bind)
    assert captured == second
    report = dict(schema="heptatorch.actual2831.r3-marker-owner-binding-controls.v1",
        source=dict(bytes=helper_path.stat().st_size, sha256=sha(bind(helper_path))),
        prior_original_probe_report=dict(bytes=args.baseline_report.stat().st_size, sha256=sha(bind(args.baseline_report))),
        positive=dict(raw_owner=row["raw"], complete_original_verification=complete_old,
            complete_readback=captured, two_independent_full_readbacks_equal=True,
            original_OOM_recipe_executed=False, qualification="previously captured one-literal transport Owner only"),
        native_or_Torch_executed=False, original7_qualification=False, controls=[])
    mutations = []
    def edit_json(path, fn):
        gz = path.name.endswith(".gz")
        value = json.loads(gzip.decompress(path.read_bytes()) if gz else path.read_bytes())
        fn(value)
        encoded = helper.encoded(value)
        path.write_bytes(gzip.compress(encoded, compresslevel=1, mtime=0) if gz else encoded)
    def raw_change(directory, fn):
        path = directory / "owner/raw.owner.gz"
        value = bytearray(gzip.decompress(path.read_bytes()))
        fn(value)
        path.write_bytes(gzip.compress(value, compresslevel=1, mtime=0))
        edit_json(directory / "source.json", lambda h:h.update(raw_owner=dict(bytes=len(value),sha256=sha(value))))
    def mark544(value):
        q = lambda p:struct.unpack_from("<Q",value,p)[0]
        start = 139264 + 144 + 552*q(139264+16)
        at = start + (q(4096) & ((1<<63)-1)) + live[0]*672 + 544
        struct.pack_into("<Q",value,at,2)
    mutations.extend([
        ("header errno changed with refreshed raw identity", lambda d:raw_change(d,lambda r:struct.pack_into("<Q",r,0,7)), True),
        ("committed marker544 changed with refreshed raw identity", lambda d:raw_change(d,mark544), True),
        ("complete raw Owner truncated with refreshed raw identity", lambda d:raw_change(d,lambda r:r.pop()), True),
        ("reachable graph omits every real node", lambda d:edit_json(d/"source.json",lambda h:h.update(reachable_nodes=[])), True),
        ("reachable graph includes an absent node", lambda d:edit_json(d/"source.json",lambda h:h.update(reachable_nodes=live+[127])), True),
        ("whole recorded decoded snapshot changes a header", lambda d:edit_json(d/"owner/snapshot.json.gz",lambda s:s["header"].update(next=127)), True),
        ("whole recorded computation changes the root", lambda d:edit_json(d/"complete-computation.json.gz",lambda s:s.update(root_node=127)), True),
        ("old verifier source byte is modified", lambda d:(d/"owner/original-owner.py").write_bytes((d/"owner/original-owner.py").read_bytes()+b"\n"), True),
        ("derived source changes beyond the original five edits", lambda d:(d/"owner/derived-owner.py").write_bytes((d/"owner/derived-owner.py").read_bytes()+b"\n"), True),
        ("one complete output is removed", lambda d:(d/"owner/original-verification.json.gz").unlink(), True),
        ("an undeclared evidence file is added", lambda d:(d/"undeclared.txt").write_bytes(b"undeclared\n"), True),
        ("a declared input becomes a symbolic link", lambda d:((d/"sources/original-r3-budget.json").unlink(),(d/"sources/original-r3-budget.json").symlink_to(args.budget.resolve(strict=True))), False),
    ])
    # Copies retain the original source paths recorded in the complete marker
    # report. Path changes are not accepted: cases reaching that comparison
    # still must fail, but the corruption must fail earlier for its own reason.
    # Execute mutations in place, restoring every exact byte and mode each time.
    original_files={p.relative_to(positive).as_posix():(p.read_bytes(),p.stat().st_mode&511)
                    for p in positive.rglob("*") if p.is_file()}
    for index,(label,mutate,refresh) in enumerate(mutations,1):
        mutate(positive)
        if refresh:
            manifest=json.loads((positive/"manifest.json").read_bytes())
            manifest["files"]=helper.census(positive,bind,skip=("manifest.json",))
            (positive/"manifest.json").write_bytes(helper.encoded(manifest))
        try:
            helper.readback(positive,bind)
        except (AssertionError,ValueError,KeyError,OSError,EOFError) as exc:
            report["controls"].append(dict(index=index,label=label,status="PASS_REFUSED",refusal=repr(exc),
                outer_evidence_manifest_refreshed_to_exercise_reader=refresh))
        else:
            raise AssertionError("mutation was incorrectly accepted: "+label)
        for path in sorted(positive.rglob("*"),reverse=True):
            if path.is_symlink() or path.is_file():path.unlink()
        for name,(contents,mode) in original_files.items():
            path=positive/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(contents);path.chmod(mode)
    final=helper.readback(positive,bind)
    assert final==captured
    report.update(status="PASS_COMPLETE_READBACK_AND_TWELVE_REFUSAL_CONTROLS",refusals=len(report["controls"]),
        complete_original_positive_rechecked_after_all_controls=True,
        actual_OOM_graph_domain_remains_pending=True)
    (out/"report.json").write_bytes(helper.encoded(report))
    (out/"report.json.gz").write_bytes(gzip.compress(helper.encoded(report),compresslevel=1,mtime=0))
    print(json.dumps(dict(status=report["status"],refusals=report["refusals"],
        raw_owner_bytes=len(raw),native_or_Torch_executed=False,actual_OOM_graph_domain_remains_pending=True),sort_keys=True))


if __name__ == "__main__":
    main()
