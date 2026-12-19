function reviewBool25XZSourcePeer(input, identity) {
  "use strict";
  const checks=[];
  const same=(a,b)=>JSON.stringify(norm(a))===JSON.stringify(norm(b));
  function norm(v){if(Array.isArray(v))return v.map(norm);if(v&&typeof v==="object")return Object.fromEntries(Object.keys(v).sort().map(k=>[k,norm(v[k])]));return v;}
  function check(ok,name,detail=null){if(!ok)throw Error(name);checks.push({name,pass:true,detail});}
  const pinned={
    core:{bytes:15557,sha256:"a01a2a5c90187e941bb2bc65d4d0eb7b3b1c7a3f38e27ade7a6e476f977eb331"},
    initial_driver:{bytes:25040,sha256:"d7b31f7621369f120321a309da5616ad26c44f8d71470a763f94ebf805afa0c0"},
    profile:{bytes:20414,sha256:"85ebdedb3618477ed330515e8db2a3268a17e68d4572c7efba4a49e266bbb5c3"},
    original_workflow:{bytes:30064,sha256:"55daf2279dd3e0d57184aa7da69429ec64919dc8bb4b4fac9dd5a0a8b4fea187"},
    original_native:{bytes:13415,sha256:"546cf1d35011c397a176f53ad293c51b29a4103c0ce69c415ab8e05c8c0d1c27"},
    original_run:{bytes:13828,sha256:"63e16c5c0c51b04ad7260c8cfde9b1ad2116c8663daded86742d2d907d977dd3"},
    original_reference:{bytes:11157,sha256:"c51e03949a4dd98bcb13da96d08b4ec2204d3a6c49bceaebd466d7479e01b656"}
  };
  for(const [name,pin] of Object.entries(pinned))
    check(typeof input[name]==="string"&&same(identity(input[name]),pin),"whole fixed source "+name,pin);
  const c=input.core,d=input.initial_driver,p=JSON.parse(input.profile),w=JSON.parse(input.original_workflow);
  check(p.run_id===50443446004&&p.run_head==="bcd7d37aefcdc01b2b15485387492e7e54957ec5"&&p.run_attempt===1,"fixed original completed application identity");
  check(p.original_file_count===58420&&p.original_file_bytes===3336315337,"whole original archive population");
  check(same(p.original_workflow_source,pinned.original_workflow),"workflow source contract");
  const script=w.jobs.native.steps[3].run,marker="python3.12 -I -S -B - <<'PY'\n";
  check(script.split(marker).length===2&&script.endsWith("PY\n"),"entire original pinned Python heredoc");
  const body=script.split(marker)[1].slice(0,-3),lines=body.split("\n").filter(x=>x.startsWith("expected = "));
  check(lines.length===1,"unique exact JSON-compatible original Python expected literal");
  const original=JSON.parse(lines[0].slice("expected = ".length)),derived={},mapping=[];
  check(Object.keys(original).length===54,"all original54 map entries");
  for(const [name,pin]of Object.entries(original)){
    check(pin&&Number.isSafeInteger(pin.bytes)&&pin.bytes>=0&&/^[0-9a-f]{64}$/.test(pin.sha256),"whole original pin "+name);
    if(name.startsWith(".source/")){mapping.push({original:name,excluded_from_stage:true,identity:pin});continue;}
    const target="staged-repository/"+name.replace(/^\.toolchain\/affinity3434-reference-base\//,"");
    check(!Object.hasOwn(derived,target),"unique stage target "+target);
    derived[target]=pin;mapping.push({original:name,staged:target,identity:pin});
  }
  check(Object.keys(derived).length===47&&mapping.filter(x=>x.excluded_from_stage).length===7,"exact54 to47 stage transformation");
  check(same(derived,p.expected_staged_inputs),"all47 contract stage pins equal full original literal");
  for(const [name,pin]of Object.entries(derived))
    check(same(p.expected_staged_inputs[name],pin),"entire original staged input "+name,pin);
  for(const [name,pin]of [["native.py",pinned.original_native],["run.py",pinned.original_run],["reference.py",pinned.original_reference]])
    check(same(derived["staged-repository/tests/bool_not25_existing_images3435_v1/"+name],pin),"complete producer context pin "+name);
  const coreNeed=[
    "format=lzma.FORMAT_XZ, memlimit=128 << 20",
    'need(not decoder.eof, "no second XZ stream or trailing compressed byte")',
    'compressed <= expected["bytes"]',
    "incoming.update(block)",
    "piece = decoder.decompress(block, max_length=CHUNK)",
    'block = b""',
    "expanded <= maximum",
    "outgoing.update(piece)",
    "need(not decoder.unused_data",
    "if decoder.eof or decoder.needs_input:",
    "decoder.check == lzma.CHECK_CRC64",
    'dict(bytes=compressed, sha256=incoming.hexdigest()) == expected',
    'PurePosixPath(value).as_posix() == value',
    'all(x not in ("", ".", "..") for x in value.split("/"))',
    'value.encode("utf-8", errors="strict")',
    'cursor + length <= len(raw)',
    'key in PAX_KEYS and key not in result and "\\0" not in value',
    'member.offset == start and member.offset_data >= start + 512',
    'tarfile.TarInfo.frombuf(block, "utf-8", "surrogateescape")',
    'info.linkname == "" and info.devmajor == info.devminor == 0',
    'found == 0 and not local and 0 < info.size <= 65536',
    'exact(stream, pad) == bytes(pad)',
    'info.type == tarfile.REGTYPE and cursor + 512 == member.offset_data',
    'dict(member.pax_headers) == local',
    'member.sparse is None and member.linkname == ""',
    'set(row) == {"identity", "physical", "mode"}',
    'set(physical) == FIELDS',
    'all(type(x) is int and x >= 0 for x in physical.values())',
    'physical["st_nlink"] == 1 and stat.S_ISREG(physical["st_mode"])',
    'row["mode"] == stat.S_IMODE(physical["st_mode"])',
    'list(rows) == sorted(rows)',
    'tuple(rows)',
    'selected <= set(rows)',
    'extent % 10240 == 0',
    'name == expected_names[count]',
    'name not in verified',
    'member.size == row["identity"]["bytes"]',
    'member.mode == row["mode"]',
    'remaining -= len(block)',
    'digest.update(block)',
    'fact == row["identity"]',
    'exact(stream, padding) == bytes(padding)',
    'cursor = member.offset_data + member.size + padding',
    'set(verified) == set(rows) and set(selected_rows) == selected',
    '1024 <= len(tail) <= 10752 and cursor + len(tail) == extent',
    'not any(tail) and not stream.read(1)'
  ];
  for(const s of coreNeed)check(c.includes(s),"core complete source predicate "+s);
  check((c.match(/^\s+check\(/gm)||[]).length===2&&(c.match(/^\s+refuse\(/gm)||[]).length===14,"source defines exactly2 positive and14 rejection controls; not executed");
  const driverNeed=[
    'stable(ROOT/name,pin)',
    'expected==contract["expected_staged_inputs"]',
    'known={"evidence.tar.xz":contract["archive"],"manifest.json":contract["manifest"]',
    'Z.whole_zip(raw,contract["zip_members"],known',
    'X.validate_manifest(manifest,contract["original_file_count"],contract["original_file_bytes"])',
    'readback==contract["complete_original_archive_readback"]',
    'rows[name]["identity"]==pin',
    'rows[name]["identity"]==contract["original_source"]',
    'name.startswith(recipe["all_native_files_below"])',
    'name.startswith(recipe["all_process_receipts_below"])',
    'name.startswith(recipe["source_process_receipts_below"])',
    'name.endswith((".json",".jsonl"))',
    'chosen <= set(rows)',
    'sum(rows[n]["identity"]["bytes"] for n in chosen)',
    'before==after and before_proof==after_proof',
    'paths += ["selected/"+name for name in selected]',
    'range(0,max(1,len(raw)),limits["maximum_part_bytes"])',
    'D.binary_chunks(member,part,"bool25-application-complete-byte-part")',
    'total+len(inventory_raw)<=limits["maximum_total_export_bytes"]',
    'encoded<=limits["maximum_encoded_characters"]',
    'stable(output/record["path"],record["identity"])',
    'part["start"]==cursor and identity(value)==part["identity"]',
    'chunks[0]["compressed_identity"]==part["compressed_identity"]',
    'cursor==len(raw)',
    'observed==encoded'
  ];
  for(const s of driverNeed)check(d.includes(s),"driver source interface "+s);
  check(p.limits.maximum_encoded_characters===33554432&&p.limits.maximum_manifest_bytes===30113850
        &&p.limits.maximum_part_bytes===900000&&p.limits.maximum_original_stream_bytes===1048576
        &&p.limits.chunk_characters===16384,"separate32MiB whole transport and unchanged perstream codec sizes");
  check(same(p.additional_original_selection,{
    all_native_files_below:"application/native/",all_process_receipts_below:"application/processes/",
    reference_custody_json_below:"application/reference/reference-custody/",source_process_receipts_below:"source-admission/"}),
    "complete native transport and Owner directory selection without filename filtering");
  for(const name of ["application/report.json","application/native/report.json","application/pure/report.json","application/reference/report.json","application/qualification/report.json","application/native/a/00/trajectory.json","application/native/b/00/trajectory.json"])
    check(p.required_original_members.includes(name),"whole required original report "+name);
  check(input.original_native.includes('original.Runner.__init__(self.run, runtime, output, owner_cas=True)')
    &&input.original_native.includes('directory = output / variant / ("%02d" % index)')
    &&input.original_run.includes('str(output / "native")')
    &&input.original_run.includes('directory = output / "processes" / name'),
    "native Runner/CAS/transport and process custody rooted under fully selected original directories");
  check(input.original_reference.includes('G.dump(output / "report.json", result)')
    &&input.original_reference.includes('result["trajectories"].append(observed)'),
    "whole reference report retains all actual trajectories");
  const issue={
    id:"selected-copy-original-identity",
    kind:"source custody validation omission, not observed corruption",
    original_source:{core:pinned.core,driver:pinned.initial_driver},
    source_trace:[
      "consume_tar hashes original TAR blocks, checks manifest identity, writes target, and closes target",
      "archive reads selected application/report.json with stable(path) but no expected identity",
      "export first stable(path) creates a new record identity; later passes compare only to that identity",
      "no call binds selected persisted bytes to selected_original_rows or manifest before output claims original bytes"
    ],
    minimum_required_gate:"For every chosen name, stable(output/'selected'/name, rows[name]['identity']); retain full receipt and subsequent export checks",
    resolved_by_this_review:false
  };
  check(c.includes('target.write(block)')&&c.includes('selected_rows[name] = dict(identity=fact')
        &&d.includes('raw,physical=stable(output/name)')
        &&d.includes('application=parse(stable(output/"selected/application/report.json")[0])'),
    "exact identified selected-copy readback gap in initial sources");
  return {
    schema:"heptatorch.bool25-xz-pax-complete-driver-independent-source-peer.v1",
    status:"SOURCE_PEER_SELECTED_COPY_IDENTITY_GATE_REQUIRED",
    fixed_complete_inputs:pinned,checks,check_count:checks.length,
    complete54_to47_mapping:mapping,
    findings:[issue],
    manual_semantics:[
      "Single FORMAT_XZ decoder drains buffered output to needs_input/eof; CRC64 and exact full compressed identity required",
      "Raw PAX/header intervals independently parsed and checked against standard tarfile offsets and effective local PAX map",
      "All manifest names/order, payload SHA/extent/mode, zero file/PAX padding and physical EOF checked",
      "Strict profile intentionally rejects concatenated XZ, global/GNU extensions, links and sparse files",
      "Selected-copy final readback must be fixed independently of original TAR correctness",
      "No Python source or controls were executed in this peer; actual artifact compatibility remains untested"
    ],
    control_source_population:{positive:2,rejection:14,executed:false},
    Python_executed:false,VM_executed:false,native_executed:false,Torch_executed:false,
    original_artifact_received:false,source_changed:false,qualification:"HOLD"
  };
}
