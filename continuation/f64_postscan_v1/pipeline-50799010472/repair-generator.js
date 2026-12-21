function deriveSourceReportBudgetRepair(U, before, pins) {
  "use strict";
  const rows=[], checks=[];
  const prefix="tools/public_tensor_training_f64_cumsum_main3908_v1/";
  const need=(v,label)=>{if(!v)throw Error("SOURCE report budget repair: "+label);checks.push({label,passed:true});};
  const same=(a,b)=>["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);
  const capture={};
  function begin(path){
    const raw=before[path];need(typeof raw==="string"&&same(U.identity(raw),pins[path]),"whole fixed before "+path);
    return {path,before:{...pins[path],complete_utf8:raw},raw,complete_edits:[]};
  }
  function edit(row,a,b,label,count=1){
    need(typeof a==="string"&&a.length>0&&typeof b==="string"&&a!==b,"literal edit shape "+label);
    let at=0,n=0;
    while((at=row.raw.indexOf(a,at))>=0){
      row.complete_edits.push({ordinal:row.complete_edits.length,label,offset:at,before:a,after:b});
      row.raw=row.raw.slice(0,at)+b+row.raw.slice(at+a.length);at+=b.length;n++;
    }
    need(n===count,"exact edit count "+label);
  }
  function finish(row){
    let reverse=row.raw;
    for(const e of [...row.complete_edits].reverse()){
      need(reverse.slice(e.offset,e.offset+e.after.length)===e.after,"inverse coordinate "+row.path+" "+e.ordinal);
      reverse=reverse.slice(0,e.offset)+e.before+reverse.slice(e.offset+e.after.length);
    }
    need(reverse===row.before.complete_utf8,"whole inverse "+row.path);
    row.after={path:row.path,...U.identity(row.raw),complete_utf8:row.raw};
    delete row.raw;rows.push(row);capture[row.path]=row.after;return row;
  }
  const x=begin(prefix+"receipts/export.py");
  edit(x,"MAX_TREE_BYTES = 256 * 1024 * 1024\n",
    "MAX_TREE_BYTES = 256 * 1024 * 1024\nMAX_REPORT_BYTES = MAX_TREE_BYTES\nREPORT_FILE_POLICY = \"training3963-original-files-within-existing-tree-budget-v1\"\n",
    "explicit SOURCE report mode shares original whole-tree budget");
  edit(x,"def read_regular(root, name):\n    canonical_relative(name)\n",
`def read_regular(root, name, *, maximum_file_bytes=MAX_FILE_BYTES, remaining_tree_bytes=None):
    canonical_relative(name)
    need(type(maximum_file_bytes) is int
         and maximum_file_bytes in (MAX_FILE_BYTES, MAX_REPORT_BYTES),
         "EXACT_SOURCE_FILE_BUDGET")
    need(remaining_tree_bytes is None or (type(remaining_tree_bytes) is int
         and 0 <= remaining_tree_bytes <= MAX_TREE_BYTES), "EXACT_REMAINING_TREE_BUDGET")
`,
    "explicit optional logical-file and remaining-tree budgets");
  edit(x,`        need(0 <= before.st_size <= MAX_FILE_BYTES, "WHOLE_FILE_LIMIT")
        raw = stream.read(MAX_FILE_BYTES + 1)
`,
`        need(0 <= before.st_size <= maximum_file_bytes, "WHOLE_FILE_LIMIT")
        need(remaining_tree_bytes is None or before.st_size <= remaining_tree_bytes,
             "WHOLE_SOURCE_TREE_LIMIT")
        amount = before.st_size + 1 if maximum_file_bytes == MAX_REPORT_BYTES else MAX_FILE_BYTES + 1
        raw = stream.read(amount)
`,
    "admit original file extent and remaining aggregate budget before reading");
  edit(x,"def snapshot(root):\n    root = directory_root(root)\n",
`def snapshot_file_bytes(value):
    if "report_mode" not in value and "maximum_file_bytes" not in value:
        return MAX_FILE_BYTES
    need(value.get("report_mode") is True
         and type(value.get("maximum_file_bytes")) is int
         and value["maximum_file_bytes"] == MAX_REPORT_BYTES, "EXACT_REPORT_SNAPSHOT_POLICY")
    return MAX_REPORT_BYTES


def snapshot(root, *, report_mode=False):
    need(type(report_mode) is bool, "SOURCE_REPORT_MODE_BOOLEAN")
    maximum = MAX_REPORT_BYTES if report_mode else MAX_FILE_BYTES
    root = directory_root(root)
`,
    "named snapshot report mode leaves ordinary default unchanged");
  edit(x,"        raw, fact = read_regular(root, name)\n",
`        raw, fact = read_regular(root, name, maximum_file_bytes=maximum,
                                 remaining_tree_bytes=MAX_TREE_BYTES - total)
`,
    "every snapshot read consumes remaining tree budget");
  edit(x,`             "data": data, "physical": facts, "bytes": total}
    recheck(value)
`,
`             "data": data, "physical": facts, "bytes": total}
    if report_mode:
        value.update(report_mode=True, maximum_file_bytes=maximum)
    recheck(value)
`,
    "persist explicit report policy in the local complete snapshot");
  edit(x,`def recheck(value):
    names, directories = inventory(value["root"])
`,
`def recheck(value):
    maximum = snapshot_file_bytes(value)
    names, directories = inventory(value["root"])
`,
    "recheck same explicit file policy");
  edit(x,`    for name in names:
        raw, fact = read_regular(value["root"], name)
        need(fact == value["physical"][name] and raw == value["data"][name],
             "WHOLE_SOURCE_FILE_CHANGED")
`,
`    total = 0
    for name in names:
        raw, fact = read_regular(value["root"], name, maximum_file_bytes=maximum,
                                 remaining_tree_bytes=MAX_TREE_BYTES - total)
        total += len(raw)
        need(fact == value["physical"][name] and raw == value["data"][name],
             "WHOLE_SOURCE_FILE_CHANGED")
    need(total == value["bytes"], "WHOLE_SOURCE_TREE_BYTES_UNCHANGED")
`,
    "whole reread retains complete bytes physical fields and aggregate extent");
  edit(x,`    artifact = git.artifact(ctx)
    files, objects = source_plan(snap)
`,
`    maximum = snapshot_file_bytes(snap)
    need((maximum == MAX_REPORT_BYTES) == (ctx["source_kind"] == "training3963joint"),
         "EXACT_REPORT_POLICY_FOR_SOURCE_KIND")
    artifact = git.artifact(ctx)
    files, objects = source_plan(snap)
`,
    "large logical report policy only for exact training3963 workflow");
  edit(x,'"limits": {"file_bytes": MAX_FILE_BYTES, "tree_bytes": MAX_TREE_BYTES,',
    '"limits": {"file_bytes": maximum, "tree_bytes": MAX_TREE_BYTES,',
    "manifest records the actual original-file budget");
  edit(x,"    manifest_raw = encode(manifest)\n",
`    if maximum == MAX_REPORT_BYTES:
        manifest["large_report_policy"] = REPORT_FILE_POLICY
    manifest_raw = encode(manifest)
`,
    "manifest explicitly identifies new report policy");
  edit(x,"        snap = snapshot(source)\n",
    '        snap = snapshot(source, report_mode=ctx["source_kind"] == "training3963joint")\n',
    "CLI opts in only by its fixed exact workflow kind");
  const exporter=finish(x);

  const exportControlBody=String.raw`def report_budget_controls():
    """Finite filesystem/transport controls; no network and no qualification."""
    check(E.MAX_FILE_BYTES == 16777216 and E.MAX_REPORT_BYTES == E.MAX_TREE_BYTES == 268435456,
          "report mode preserves ordinary16MiB and aggregate256MiB")
    check(E.REPORT_FILE_POLICY == "training3963-original-files-within-existing-tree-budget-v1",
          "one explicit bounded report policy")
    FakeGit = make_fake_class()
    ctx = E.context("training3963joint", environment("training3963joint"))
    with tempfile.TemporaryDirectory(prefix="hepta-report-budget-") as temporary:
        base = Path(temporary); root = base / "input"; out = base / "output"
        root.mkdir(); out.mkdir(); path = root / "complete-report.bin"
        with path.open("wb") as stream:
            stream.truncate(E.MAX_FILE_BYTES + 1)
        rejected(lambda: E.snapshot(root), "WHOLE_FILE_LIMIT",
                 "ordinary snapshot still rejects16MiB plus one")
        rejected(lambda: E.snapshot(root, report_mode=1), "SOURCE_REPORT_MODE_BOOLEAN",
                 "report mode rejects integer boolean substitution")
        snap = E.snapshot(root, report_mode=True)
        check(len(snap["data"]["complete-report.bin"]) == E.MAX_FILE_BYTES + 1
              and E.snapshot_file_bytes(snap) == E.MAX_REPORT_BYTES,
              "explicit original report exceeds ordinary per-file bound")
        git = FakeGit(ctx)
        result = E.export_snapshot(snap, ctx, git, out)
        index, manifest = stored_manifest(git, result["index"])
        row = manifest["complete_files"][0]
        restored = b"".join(base64.b64decode(git.objects[p["stored_blob"]["blob_sha"]], validate=True)
                            for p in row["complete_parts"])
        check(restored == snap["data"][row["path"]] and E.identity(restored) == row["original_file"],
              "entire17MiB-boundary report restores byte-exact from original chunks")
        check(manifest["large_report_policy"] == E.REPORT_FILE_POLICY
              and manifest["limits"]["file_bytes"] == E.MAX_REPORT_BYTES
              and manifest["limits"]["tree_bytes"] == E.MAX_TREE_BYTES
              and all(p["stored_blob"]["bytes"] <= E.MAX_BLOB_BYTES for p in row["complete_parts"]),
              "large logical file never enlarges physical blob chunk HTTP or whole-tree limits")
        check(result["qualification_granted"] is False and result["refs_written"] is False,
              "large report transport grants no qualification")
        E.recheck(snap)
        other = FakeGit(E.context("optimizer3924", environment()))
        other_out = base / "other-output"; other_out.mkdir()
        rejected(lambda: E.export_snapshot(snap, other.ctx, other, other_out),
                 "EXACT_REPORT_POLICY_FOR_SOURCE_KIND", "report mode cannot activate another source profile")
        check(not other.calls, "wrong profile refused before any fake HTTP call")
        malformed = dict(snap, maximum_file_bytes=True)
        rejected(lambda: E.recheck(malformed), "EXACT_REPORT_SNAPSHOT_POLICY",
                 "recheck rejects altered snapshot policy")
        with path.open("r+b") as stream:
            stream.seek(0); stream.write(b"x")
        rejected(lambda: E.recheck(snap), "WHOLE_SOURCE_FILE_CHANGED",
                 "complete large-report mutation refused")
        del snap, restored
        path.unlink()
        (root / "a").write_bytes(b"12345"); (root / "b").write_bytes(b"6789")
        original_total = E.MAX_TREE_BYTES
        try:
            E.MAX_TREE_BYTES = 9
            exact = E.snapshot(root, report_mode=True)
            check(exact["bytes"] == 9, "explicit report mode admits exact remaining aggregate budget")
            E.recheck(exact)
            with (root / "b").open("ab") as stream: stream.write(b"x")
            rejected(lambda: E.snapshot(root, report_mode=True), "WHOLE_SOURCE_TREE_LIMIT",
                     "report mode refuses aggregate plus one before reading unbudgeted file bytes")
            rejected(lambda: E.read_regular(root, "a", maximum_file_bytes=E.MAX_REPORT_BYTES,
                                            remaining_tree_bytes=4), "WHOLE_SOURCE_TREE_LIMIT",
                     "single report read cannot exceed remaining budget")
            rejected(lambda: E.read_regular(root, "a", maximum_file_bytes=E.MAX_REPORT_BYTES,
                                            remaining_tree_bytes=True), "EXACT_REMAINING_TREE_BUDGET",
                     "remaining budget rejects boolean")
            rejected(lambda: E.read_regular(root, "a", maximum_file_bytes=E.MAX_REPORT_BYTES + 1),
                     "EXACT_SOURCE_FILE_BUDGET", "unreviewed file budget refused")
        finally:
            E.MAX_TREE_BYTES = original_total
    check(NETWORK_CALLS == 0, "new bounded-report controls do not use a network")


`;
  const xc=begin(prefix+"receipts/controls.py");
  edit(xc,"def run_controls():\n",exportControlBody+"def run_controls():\n","finite actual-API CPython report controls generated");
  edit(xc,'    check(NETWORK_CALLS==0,"no network operation was attempted")\n',
    '    report_budget_controls()\n    check(NETWORK_CALLS==0,"no network operation was attempted")\n',
    "run all unchanged original controls then necessary report controls");
  const exportControls=finish(xc);

  const c=begin(prefix+"activation/common.py");
  edit(c,pins[prefix+"receipts/export.py"].sha256,exporter.after.sha256,"exact exporter import hash");
  edit(c,`    for row in list(spec["local_inputs"].values()) + list(spec["dependencies"].values()):
`,
`    need(spec["source_receipt_logical_file_policy"] == E.REPORT_FILE_POLICY
         and spec["immutable_limits"]["file_bytes"] == E.MAX_FILE_BYTES
         and spec["immutable_limits"]["source_report_file_bytes"] == E.MAX_REPORT_BYTES
         and spec["immutable_limits"]["source_tree_bytes"] == E.MAX_TREE_BYTES,
         "EXPLICIT_SOURCE_REPORT_BUDGET_WITH_ORIGINAL_TREE_LIMIT")
    for row in list(spec["local_inputs"].values()) + list(spec["dependencies"].values()):
`,
    "contract explicitly binds ordinary and report budgets separately");
  edit(c,'    artifact = manifest["original_artifact_metadata"]\n',
`    need(manifest.get("large_report_policy") == E.REPORT_FILE_POLICY
         and equal(manifest["limits"], {
             "file_bytes": E.MAX_REPORT_BYTES, "tree_bytes": E.MAX_TREE_BYTES,
             "files": E.MAX_FILES, "directories": E.MAX_DIRS,
             "physical_blob_bytes": E.MAX_BLOB_BYTES, "source_chunk_bytes": E.CHUNK_BYTES,
             "http_response_bytes": E.MAX_HTTP_BYTES}), "EXACT_BOUNDED_REPORT_TRANSPORT_POLICY")
    artifact = manifest["original_artifact_metadata"]
`,
    "receipt reader accepts only the declared bounded logical-report policy");
  edit(c,'        original = pin(row["original_file"], E.MAX_FILE_BYTES)\n',
    '        original = pin(row["original_file"], E.MAX_REPORT_BYTES)\n',
    "receipt original report identity uses declared report budget");
  edit(c,'        total += original["bytes"]\n',
    '        total += original["bytes"]\n        need(total <= E.MAX_TREE_BYTES, "WHOLE_SOURCE_TREE_LIMIT")\n',
    "reader enforces original aggregate budget for every manifest row");
  edit(c,'pin(row["original_file"], E.MAX_FILE_BYTES)',
    'pin(row["original_file"], E.MAX_REPORT_BYTES)',
    "complete restore retains whole original report identity");
  edit(c,'    pin(value["complete_source_report"], E.MAX_FILE_BYTES)\n    pin(value["complete_public_source_report"], E.MAX_FILE_BYTES)\n',
    '    pin(value["complete_source_report"], E.MAX_REPORT_BYTES)\n    pin(value["complete_public_source_report"], E.MAX_REPORT_BYTES)\n',
    "qualified raw-report identities carry the same explicit report bound");
  const common=finish(c);

  const r=begin(prefix+"activation/reports.py");
  edit(r,pins[prefix+"activation/common.py"].sha256,common.after.sha256,"reports import final common");
  edit(r,'    fresh = C.E.read_regular(args.output, "source.json")[0]\n',
    '    fresh = C.E.read_regular(args.output, "source.json", maximum_file_bytes=C.E.MAX_REPORT_BYTES)[0]\n',
    "fresh complete public SOURCE report uses explicit report budget");
  const reports=finish(r);

  const a=begin(prefix+"activation/activate.py");
  edit(a,pins[prefix+"activation/common.py"].sha256,common.after.sha256,"activation import final common");
  edit(a,'    snap = C.E.snapshot(root)\n','    snap = C.E.snapshot(root, report_mode=True)\n',
    "admission snapshots complete downloaded artifact using explicit report mode");
  edit(a,'C.pin(q["complete_source_report"], C.E.MAX_FILE_BYTES)',
    'C.pin(q["complete_source_report"], C.E.MAX_REPORT_BYTES)',"consume original HIA report full identity");
  edit(a,'C.pin(q["complete_public_source_report"], C.E.MAX_FILE_BYTES)',
    'C.pin(q["complete_public_source_report"], C.E.MAX_REPORT_BYTES)',"consume original public report full identity");
  edit(a,`    source_snapshot = C.E.snapshot(source_directory)
    current_public = C.E.read_regular(C.E.directory_root(args.public_source), "source.json")[0]
`,
`    source_snapshot = C.E.snapshot(source_directory, report_mode=True)
    current_public = C.E.read_regular(C.E.directory_root(args.public_source), "source.json",
        maximum_file_bytes=C.E.MAX_REPORT_BYTES,
        remaining_tree_bytes=C.E.MAX_TREE_BYTES - source_snapshot["bytes"])[0]
`,
    "current native plus public source reports share one original whole-tree budget");
  const activate=finish(a);

  const readerControlBody=String.raw`def report_reader_controls(S, ctx, output):
    """Exercise actual bounded receipt and restore APIs with explicit fake Git."""
    root, exported = output / "report-budget-input", output / "report-budget-export"
    root.mkdir(); exported.mkdir()
    path = root / "complete-report.bin"
    with path.open("wb") as stream:
        stream.truncate(C.E.MAX_FILE_BYTES + 1)
    snap = C.E.snapshot(root, report_mode=True)
    git = MemoryGit(ctx)
    result = C.E.export_snapshot(snap, ctx, git, exported)
    index, manifest = C.read_receipt(git, result["index"], ctx)
    C.compare_snapshot(snap, manifest)
    whole = C.restore_file(git, manifest, "complete-report.bin")
    S.check("whole-large-report-receipt-and-restore",
        len(whole) == C.E.MAX_FILE_BYTES + 1
        and whole == snap["data"]["complete-report.bin"]
        and manifest["limits"]["tree_bytes"] == 268435456
        and manifest["large_report_policy"] == C.E.REPORT_FILE_POLICY)
    S.refuses("ordinary-source-reader-still16MiB",
        lambda: C.E.read_regular(root, "complete-report.bin"))

    def rewritten_index(changed):
        raw = C.encode(changed); parts = []
        for ordinal, offset in enumerate(range(0, len(raw), C.E.MAX_BLOB_BYTES)):
            piece = raw[offset:offset + C.E.MAX_BLOB_BYTES]
            parts.append(dict(ordinal=ordinal, byte_offset=offset, byte_end=offset + len(piece),
                              **git.ensure_blob(piece)))
        current = dict(index, manifest=C.identity(raw),
                       manifest_storage="whole" if len(parts) == 1 else "bounded-ASCII-parts",
                       complete_manifest_parts=parts)
        return git.ensure_blob(C.encode(current))

    for label, mutate in (
        ("missing-explicit-large-report-policy", lambda value: value.pop("large_report_policy")),
        ("old16MiB-manifest-cannot-claim-large-report", lambda value: value["limits"].update(file_bytes=C.E.MAX_FILE_BYTES)),
        ("physical-blob-bound-unchanged", lambda value: value["limits"].update(physical_blob_bytes=C.E.MAX_BLOB_BYTES + 1)),
        ("tree-bound-cannot-increase", lambda value: value["limits"].update(tree_bytes=C.E.MAX_TREE_BYTES + 1)),
    ):
        bad = clone(manifest); mutate(bad)
        bad_index = rewritten_index(bad)
        S.refuses(label, lambda bad_index=bad_index: C.read_receipt(git, bad_index, ctx))
    bad = dict(index, source_bytes=C.E.MAX_TREE_BYTES + 1)
    bad_index = git.ensure_blob(C.encode(bad))
    S.refuses("aggregate-original-bytes-plus-one", lambda: C.read_receipt(git, bad_index, ctx))
    pin = C.pin(C.identity(whole), C.E.MAX_REPORT_BYTES)
    S.check("qualification-report-identity-uses-same-whole-bound",
        pin == C.identity(whole) and result["qualification_granted"] is False)
    C.E.recheck(snap)
    return {"classification": "EXPLICIT_NON_NATIVE_SOURCE_CONTROL",
            "complete_large_report": C.identity(whole), "receipt": result["index"],
            "fake_HTTP_calls": len(git.requests), "actual_HTTP_calls": 0,
            "actual_native": False, "qualification_granted": False}


`;
  const ac=begin(prefix+"activation/controls.py");
  edit(ac,pins[prefix+"activation/common.py"].sha256,common.after.sha256,"activation controls import final common");
  edit(ac,'    snap = C.E.snapshot(root)\n','    snap = C.E.snapshot(root, report_mode=True)\n',
    "existing three-file roundtrip explicitly uses its training3963 receipt policy");
  edit(ac,"def run(args):\n",readerControlBody+"def run(args):\n","finite reader and whole restoration CPython controls generated");
  edit(ac,"        io_result = io_controls(S, ctx, output)\n",
    "        io_result = io_controls(S, ctx, output)\n        report_budget = report_reader_controls(S, ctx, output)\n",
    "run new reader controls without replacing original controls");
  edit(ac,'"complete_fake_IO": io_result, "reference_census_controls": reference,',
    '"complete_fake_IO": io_result, "report_budget_controls": report_budget, "reference_census_controls": reference,',
    "keep new explicit NON_NATIVE report controls separate in original result");
  const activationControls=finish(ac);

  const ct=begin(prefix+"activation/contract.json");
  let cval=JSON.parse(ct.raw);
  for(const [key,row] of [["common.py",common],["reports.py",reports],["activate.py",activate],["controls.py",activationControls]]){
    const old=cval.local_inputs[key];need(same(old,row.before)&&old.path===row.path,"contract original local "+key);
    cval.local_inputs[key]={...old,blob_sha:row.after.blob_sha,bytes:row.after.bytes,sha256:row.after.sha256};
  }
  for(const [key,row]of[["exporter",exporter],["exporter_controls",exportControls]]){
    const old=cval.dependencies[key];need(same(old,row.before)&&old.path===row.path,"contract original dependency "+key);
    cval.dependencies[key]={...old,blob_sha:row.after.blob_sha,bytes:row.after.bytes,sha256:row.after.sha256};
  }
  need(cval.immutable_limits.file_bytes===16777216&&cval.immutable_limits.source_tree_bytes===268435456,"original ordinary-file and tree bounds");
  cval.immutable_limits.source_report_file_bytes=268435456;
  cval.source_receipt_logical_file_policy="training3963-original-files-within-existing-tree-budget-v1";
  const ctAfter=JSON.stringify(cval,null,2)+"\n";
  edit(ct,ct.raw,ctAfter,"complete six exact dependency updates and explicit logical-report budget");
  const contract=finish(ct);

  const wf=begin(".github/workflows/hia-public-training3963-native.yml");
  for(const [row,count]of[[exporter,3],[exportControls,1],[common,1],[reports,1],[activate,1],[activationControls,1],[contract,5]])
    edit(wf,row.before.sha256,row.after.sha256,"workflow complete pinned "+row.path,count);
  const workflow=finish(wf);

  for(const row of rows)need(row.after.complete_utf8.endsWith("\n"),"whole LF afterimage "+row.path);
  const originalExport=exporter.before.complete_utf8,currentExport=exporter.after.complete_utf8;
  for(const [start,end]of[
    ["def identity(","def read_regular("],["def context(","def source_plan("],
    ["def source_plan(","def export_snapshot("],["def finalize(","def main()"]]){
    const a=originalExport.slice(originalExport.indexOf(start),originalExport.indexOf(end));
    const b=currentExport.slice(currentExport.indexOf(start),currentExport.indexOf(end));
    need(a===b,"whole original exporter section retained "+start);
  }
  need(currentExport.includes('need(len(prepared_raw) <= MAX_FILE_BYTES, "COMPLETE_PREPARED_PLAN_LIMIT")')
    &&currentExport.includes('need(len(manifest_raw) <= MAX_FILE_BYTES, "COMPLETE_MANIFEST_LIMIT")'),
    "prepared-plan and manifest16MiB caps unchanged");
  need(activate.after.complete_utf8.includes('0 < len(raw) <= C.E.MAX_FILE_BYTES, "BOUNDED_COMPLETE_DOCUMENT"')
    &&activate.after.complete_utf8.includes('C.pin(manifest["whole"], C.E.MAX_FILE_BYTES)'),
    "admission semantic/official documents keep original16MiB bound and25part cap");
  for(const start of ["def active_contract("]){
    const old=common.before.complete_utf8.slice(common.before.complete_utf8.indexOf(start));
    const now=common.after.complete_utf8.slice(common.after.complete_utf8.indexOf(start));
    need(old===now,"all three actual activation fields and inverse unchanged");
  }
  const wl=workflow.after.complete_utf8.split("\n"),runs=[];
  for(let i=0;i<wl.length;i++)if(/^        run: \|$/.test(wl[i])){
    let end=i+1;while(end<wl.length&&(wl[end]===""||wl[end].startsWith("          ")))end++;
    const raw=wl.slice(i+1,end).map(l=>l===""?"":l.slice(10)).join("\n").replace(/\n*$/,"")+"\n";
    need(raw.length<=21000,"workflow complete run scalar limit "+runs.length);
    runs.push({ordinal:runs.length,line:i+2,characters:raw.length,identity:U.identity(raw)});i=end-1;
  }
  need(runs.length===41,"all41 workflow run scalars retained");
  const boundaries=[...workflow.after.complete_utf8.matchAll(/^  (source|native|source_receipts|source_admission):\n/gm)],counts={};
  for(let i=0;i<boundaries.length;i++){const m=boundaries[i];counts[m[1]]=[...workflow.after.complete_utf8.slice(m.index,boundaries[i+1]?.index??workflow.after.complete_utf8.length).matchAll(/^      - name:/gm)].length;}
  need(JSON.stringify(counts)===JSON.stringify({source:3,native:43,source_receipts:5,source_admission:5}),"original3/43/5/5 step populations and ordering");
  return {schema:"heptatorch.training3963.report-budget-source-repair.v1",
    base_commit:"88c097302d19e732bf8ed74d58f12e344fd3a7d7",rows,complete_checks:checks,checks:checks.length,
    scope:"SOURCE_DERIVATION_ONLY_CPYTHON_CONTROLS_GENERATED_NOT_EXECUTED",
    ordinary_file_bytes:16777216,logical_original_report_bytes:268435456,whole_artifact_bytes:268435456,
    physical_blob_bytes:675000,raw_chunk_bytes:491520,HTTP_bytes:1000000,
    manifest_and_admission_document_bytes:16777216,workflow_counts:counts,complete_run_scalar_census:runs,
    maximum_run_characters:Math.max(...runs.map(r=>r.characters)),
    actual_CPython_controls:false,actual_native:false,actual_Torch:false,qualification_granted:false,refs_written:false};
}
