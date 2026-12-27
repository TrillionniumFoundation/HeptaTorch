#!/usr/bin/env python3
"""Apply the pinned half/complex draft; source checks only, no native execution."""
import argparse, ast, base64, hashlib, json, os, re, stat, sys, traceback, types
from pathlib import Path, PurePosixPath
HERE = Path(__file__).resolve().parent
RP = "tools/current_runtime/source/runtime.hepta"
MP = "tools/current_runtime/source/manifest.json"
BP = "tools/current_runtime/build.py"
UP = "tools/current_runtime/source/units/"
INPUTS = {}
def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result: raise ValueError("duplicate JSON key: " + k)
        result[k] = v
    return result
def decode(b): return json.loads(b, object_pairs_hook=unique)
def encode(x): return (json.dumps(x, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
def identity(b): return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def check_pin(b, e):
    assert identity(b) == {k:e[k] for k in ("bytes", "sha256")}
    if "git_blob_sha1" in e:
        assert hashlib.sha1(("blob "+str(len(b))+"\0").encode()+b).hexdigest() == e["git_blob_sha1"]
    return b
def read(path, expected=None):
    path = Path(path)
    assert path.is_absolute()
    current = Path(path.parts[0])
    for part in path.parts[1:]:
        current /= part
        assert not current.is_symlink(), str(current)
    fd = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    try:
        a = os.fstat(fd)
        assert stat.S_ISREG(a.st_mode)
        chunks = []
        while True:
            piece = os.read(fd, 1048576)
            if not piece: break
            chunks.append(piece)
        z = os.fstat(fd)
    finally: os.close(fd)
    assert all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
    raw = b"".join(chunks)
    assert len(raw) == z.st_size
    if expected is not None: check_pin(raw, expected)
    key = str(path)
    assert key not in INPUTS or INPUTS[key] == raw
    INPUTS[key] = raw
    return raw
def relative(root, name):
    p = PurePosixPath(name)
    assert name == p.as_posix() and not p.is_absolute()
    assert p.parts and all(x not in ("", ".", "..") for x in p.parts)
    return root.joinpath(*p.parts)
def put(root, name, value):
    raw = value if isinstance(value, bytes) else encode(value)
    p = relative(root, name)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("xb") as f: f.write(raw)
    assert read(p) == raw
    return dict(path=str(p), **identity(raw))
def once(raw, a, b):
    if isinstance(a, str): a, b = a.encode(), b.encode()
    assert a and raw.count(a) == 1
    return raw.replace(a, b, 1)
def edits(raw, rows, reverse=False):
    for row in reversed(rows) if reverse else rows:
        raw = once(raw, row["after"] if reverse else row["before"],
                   row["before"] if reverse else row["after"])
    return raw

def definitions(raw):
    result = {}
    pat = rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]* entry\([A-Za-z_][A-Za-z0-9_]*\)\n"
    for m in re.finditer(pat, raw, re.M):
        finish = raw.find(b"\nend\n", m.end())
        assert finish >= 0
        name = m[1].decode()
        assert name not in result
        result[name] = raw[m.start():finish+5]
    assert result
    return result
def declaration(body, name):
    h = body.split(b"\n", 1)[0]
    assert h.startswith(("fn "+name+"(").encode())
    assert re.search(rb" entry\([A-Za-z_][A-Za-z0-9_]*\)$", h)
    return re.sub(rb" entry\([A-Za-z_][A-Za-z0-9_]*\)$", b" external()", h)+b"\n"
def export_list(raw):
    m = re.search(rb"^exports\(([^\n]*)\)\n", raw, re.M)
    assert m and raw.count(b"exports(") == 1
    return m, m[1].decode().split(",")
def export_change(raw, name, add):
    m, names = export_list(raw)
    if add:
        assert name not in names
        names.append(name)
    else:
        assert names.count(name) == 1
        names.remove(name)
    return raw[:m.start()]+("exports("+",".join(names)+")\n").encode()+raw[m.end():]
def signatures(raw):
    result = {}
    for m in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n", raw, re.M):
        n = m[1].decode()
        assert n not in result
        result[n] = m[0]
    return result
def import_add(raw, h):
    m = re.match(rb"hia-asm\.v1 hepta\.hia\.program\.v8 [^\n]+\nexports\([^\n]+\)\n", raw)
    assert m
    return raw[:m.end()]+h+raw[m.end():]
def package():
    lock = decode(read(HERE/"LOCK.json"))
    manifest = decode(read(HERE/"PACKAGE_MANIFEST.json", lock["manifest"]))
    assert len(manifest["files"]) == manifest["file_count"]
    files = {n:read(relative(HERE,n),e) for n,e in manifest["files"].items()}
    assert files["APPLY.py"] == read(Path(__file__).resolve())
    return (decode(files["SOURCE_SPEC.json"]),
            {r:decode(files["FRONTEND_"+r.upper()+".json"]) for r in ("matching","canonical")},
            lock, manifest)
def gather(base, index, matching_key):
    groups = (("source82","source82",82),("matching",matching_key,14),
              ("canonical","canonical_client14",14))
    dirs = {"source82":"source82","matching":"client14","canonical":"canonical-client14"}
    data, rebound = {}, []
    for role,key,count in groups:
        rows = index[key]
        assert isinstance(rows,dict) and len(rows) == count
        data[role] = {}
        for name,e in rows.items():
            p = relative(base/dirs[role],name)
            data[role][name] = read(p,e)
            rebound.append(dict(group=role,member=name,original=e.get("path"),
                                physical=str(p),**identity(data[role][name])))
    return data,rebound

def compose(data, spec):
    original = data["source82"]
    source = dict(original)
    runtime = definitions(source[RP])
    manifest = decode(source[MP])
    assert len(manifest["units"]) == spec["limits"]["objects"] == 64
    owners, unit_defs = {}, {}
    for entry in manifest["units"]:
        path = "tools/current_runtime/source/"+entry["path"]
        rows = definitions(source[path])
        unit_defs[path] = rows
        if entry["name"] in ("rng03","owners"): continue
        for name, body in rows.items():
            assert name not in owners and runtime[name] == body
            owners[name] = path
    assert set(owners) == set(runtime)
    proofs = []
    journal = []
    def write(path, new_raw, reason):
        old_raw = source[path]
        if old_raw == new_raw: return
        left = 0
        end = min(len(old_raw),len(new_raw))
        while left < end and old_raw[left] == new_raw[left]: left += 1
        right = 0
        while right < end-left and old_raw[len(old_raw)-1-right] == new_raw[len(new_raw)-1-right]: right += 1
        old_part = old_raw[left:len(old_raw)-right if right else len(old_raw)]
        new_part = new_raw[left:len(new_raw)-right if right else len(new_raw)]
        journal.append(dict(path=path,reason=reason,offset=left,before=identity(old_raw),after=identity(new_raw),
                            before_base64=base64.b64encode(old_part).decode(),after_base64=base64.b64encode(new_part).decode()))
        source[path] = new_raw
    def replace_body(name, before, after, kind, exact):
        assert runtime[name] == before
        path = owners[name]
        assert unit_defs[path][name] == before
        write(path,once(source[path],before,after),"replace function "+name)
        write(RP,once(source[RP],before,after),"replace function "+name)
        proofs.append(dict(function=name,owner=path,kind=kind,exact_edits=exact,
                           before=identity(before),after=identity(after),
                           whole_before_utf8=before.decode(),whole_after_utf8=after.decode()))
        runtime[name], unit_defs[path][name] = after, after
    for name,row in spec["required_functions"].items():
        body = row["body"].encode()
        check_pin(body,row["pin"])
        assert runtime[name] == body and owners[name] == row["owner"]
    for name,row in spec["required_parent_body_pins"].items():
        check_pin(runtime[name],row["pin"])
        assert owners[name] == row["owner"]
    for name,row in spec["whole_replacements"].items():
        before, after = row["whole_before"].encode(),row["whole_after"].encode()
        check_pin(before,row["before"]);check_pin(after,row["after"])
        assert edits(before,row["edits"]) == after
        assert edits(after,row["edits"],True) == before
        replace_body(name,before,after,"complete fixed body",row["edits"])
    for name,rows in spec["shared_call_edits"].items():
        before = runtime[name]
        after = edits(before,rows)
        assert edits(after,rows,True) == before
        replace_body(name,before,after,"exact calls preserving complete parent body",rows)
    fill = spec["fill_increment"]
    name = fill["target_function"]
    assert owners[name] == fill["owner"]
    choices = [r for r in fill["variants"] if runtime[name] == r["whole_before"].encode()]
    already = [r for r in fill["variants"] if runtime[name] == r["whole_after"].encode()]
    assert len(choices)+len(already) == 1, "unrecognized fill parent"
    fill_variant = (choices or already)[0]
    if choices:
        before,after = fill_variant["whole_before"].encode(),fill_variant["whole_after"].encode()
        check_pin(before,fill_variant["before"]);check_pin(after,fill_variant["after"])
        assert edits(before,fill["exact_edits"]) == after
        assert edits(after,fill["exact_edits"],True) == before
        replace_body(name,before,after,"peer exact complex32 fill increment",fill["exact_edits"])
    move = spec["move_existing_function"]
    name, body = move["name"],move["whole_original_utf8"].encode()
    old,new = UP+move["from"]+".hepta",UP+move["to"]+".hepta"
    check_pin(body,move["identity"])
    assert runtime[name] == body and owners[name] == old
    assert name not in signatures(source[new])
    write(old,export_change(once(source[old],body,b""),name,False),"move pure helper out")
    write(new,export_change(source[new],name,True)+body,"move pure helper in")
    del unit_defs[old][name]
    unit_defs[new][name] = body
    owners[name] = new
    additions = []
    for name,row in spec["new_helpers"].items():
        body,path = row["text"].encode(),row["owner"]
        check_pin(body,row)
        assert name not in runtime and name not in signatures(source[path])
        assert list(definitions(body)) == [name]
        write(RP,source[RP]+body,"append helper "+name)
        write(path,export_change(source[path],name,True)+body,"append helper "+name)
        runtime[name] = body
        owners[name] = path
        unit_defs[path][name] = body
        additions.append(dict(name=name,owner=path,whole_after_utf8=body.decode(),**identity(body)))

    global_bodies = {}
    for path,rows in unit_defs.items():
        _, exported = export_list(source[path])
        for name in exported:
            assert name not in global_bodies and name in rows
            global_bodies[name] = rows[name]
    imports = []
    for path,rows in unit_defs.items():
        sigs = signatures(source[path])
        callees = set()
        for body in rows.values():
            found = re.findall(rb'"function"\s*:\s*"([^"]+)"', body)
            assert len(found) == body.count(b" = call(")
            callees.update(x.decode() for x in found)
        for name in sorted(callees-set(sigs)):
            assert name in global_bodies and name not in rows
            h = declaration(global_bodies[name],name)
            write(path,import_add(source[path],h),"declare exact callee "+name)
            sigs[name] = h
            imports.append(dict(owner=path,name=name,declaration_utf8=h.decode()))
    removed_hashes = {}
    if "expected_native_sha256" in manifest:
        removed_hashes["native"] = manifest.pop("expected_native_sha256")
    manifest["name"] += "_half_complex_source_draft_v2"
    manifest["runtime"].update(sha256=identity(source[RP])["sha256"],
        functions=len(runtime),blocks=len(re.findall(rb"^block ",source[RP],re.M)),
        instructions=source[RP].count(b" = "))
    for row in manifest["units"]:
        path = "tools/current_runtime/source/"+row["path"]
        row["sha256"] = identity(source[path])["sha256"]
        if source[path] != original[path] and "expected_object_sha256" in row:
            removed_hashes[row["name"]] = row.pop("expected_object_sha256")
    write(MP,encode(manifest),"refresh exact manifest; no previous native qualification")
    back = dict(source)
    for op in reversed(journal):
        raw = back[op["path"]]
        check_pin(raw,op["after"])
        pos = op["offset"]
        a = base64.b64decode(op["after_base64"],validate=True)
        b = base64.b64decode(op["before_base64"],validate=True)
        assert raw[pos:pos+len(a)] == a
        raw = raw[:pos]+b+raw[pos+len(a):]
        check_pin(raw,op["before"])
        back[op["path"]] = raw
    assert back == original
    forward = dict(original)
    for op in journal:
        raw = forward[op["path"]]
        check_pin(raw,op["before"])
        pos = op["offset"]
        a = base64.b64decode(op["before_base64"],validate=True)
        b = base64.b64decode(op["after_base64"],validate=True)
        assert raw[pos:pos+len(a)] == a
        raw = raw[:pos]+b+raw[pos+len(a):]
        check_pin(raw,op["after"])
        forward[op["path"]] = raw
    assert forward == source
    return source,dict(functions=proofs,byte_edit_journal=journal,imports=imports,
        relocated_function=move,new_helpers=additions,all82_forward_inverse=True,
        invalidated_object_native_expectations=removed_hashes,
        fill_variant=fill_variant["name"],fill_already_present=bool(already),
        unchanged_source_members=sorted(p for p in original if original[p] == source[p]))

def apply_clients(data, fronts):
    out, proof = {}, {}
    for role in ("matching","canonical"):
        original = data[role]
        names = [p for p in original if p == "heptatorch/_tensor.py"]
        assert names == ["heptatorch/_tensor.py"]
        path = names[0]
        spec = fronts[role]
        raw = original[path]
        check_pin(raw,spec["before"])
        assert raw == spec["whole_before"].encode()
        after = edits(raw,spec["edits"])
        check_pin(after,spec["after"])
        assert after == spec["whole_after"].encode()
        assert edits(after,spec["edits"],True) == raw
        out[role] = dict(original)
        out[role][path] = after
        assert all(out[role][p] == original[p] for p in original if p != path)
        proof[role] = dict(member=path,delta=spec,unchanged13=sorted(p for p in original if p != path),
                           full14_forward_inverse=True)
    return out,proof

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-assembly",type=Path,required=True)
    parser.add_argument("--base-index",type=Path,required=True)
    parser.add_argument("--base-index-sha256",required=True)
    parser.add_argument("--matching-key",choices=("client14","matching_client14"),default="client14")
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args(argv)
    assert not sys.flags.optimize, "assertions must remain enabled"
    assert re.fullmatch(r"[0-9a-f]{64}",args.base_index_sha256)
    output = args.output.resolve()
    output.mkdir(parents=True,exist_ok=False)
    report = dict(schema="r47.half-complex-source-draft-apply.v2",status="STARTED",
        source_only=True,compiler_executed=False,linker_executed=False,native_executed=False,
        reference_executed=False,actual318=None,cold65=None,native_image_size=None)
    try:
        spec,fronts,lock,package_manifest = package()
        base = args.base_assembly.resolve(strict=True)
        index_raw = read(args.base_index.resolve(strict=True))
        assert hashlib.sha256(index_raw).hexdigest() == args.base_index_sha256
        index = decode(index_raw)
        data,rebindings = gather(base,index,args.matching_key)
        report["base_index"] = dict(path=str(args.base_index.resolve()),**identity(index_raw))
        report["package_manifest"] = lock["manifest"]
        report["path_rebindings"] = put(output,"PATH_REBINDINGS.json",rebindings)
        put(output,"PARENT_INDEX.json",index_raw)
        builder_raw = data["source82"][BP]
        check_pin(builder_raw,spec["builder"])
        builder = types.ModuleType("fixed_original_builder")
        builder.__file__ = str(relative(base/"source82",BP))
        exec(compile(builder_raw,builder.__file__,"exec"),builder.__dict__)
        assert builder.LIMITS == spec["limits"] and len(spec["limits"]) == 14
        def bind(path,digest):
            raw = read(Path(path))
            assert hashlib.sha256(raw).hexdigest() == digest
            return raw
        _,old_units,old_checked = builder.check_sources(decode(data["source82"][MP]),
            base/"source82/tools/current_runtime/source",bind)
        assert len(old_units) == 64
        put(output,"PARENT_SOURCE_CHECK.json",dict(checked=old_checked,limits=spec["limits"]))
        source,source_inverse = compose(data,spec)
        clients,client_inverse = apply_clients(data,fronts)
        # Retain the complete candidate and full reversible edits before final gates.
        result = {}
        for group,raws,folder in (("source82",source,"source82"),
                ("client14",clients["matching"],"client14"),
                ("canonical_client14",clients["canonical"],"canonical-client14")):
            result[group] = {name:put(output,"assembly/"+folder+"/"+name,raw)
                             for name,raw in raws.items()}
        source_inverse["source82_before"] = index["source82"]
        source_inverse["source82_after"] = result["source82"]
        report["complete_source_inverse"] = put(output,"COMPLETE_SOURCE82_INVERSE.json",source_inverse)
        report["complete_client_inverse"] = put(output,"COMPLETE_CLIENT28_INVERSE.json",client_inverse)
        report["pre_gate_counts"] = put(output,"PRE_GATE_COUNTS.json",dict(
            runtime=decode(source[MP])["runtime"],
            units=[dict(name=e["name"],bytes=len(source["tools/current_runtime/source/"+e["path"]]),
                signatures=len(signatures(source["tools/current_runtime/source/"+e["path"]])),
                blocks=len(re.findall(rb"^block ",source["tools/current_runtime/source/"+e["path"]],re.M)),
                instructions=source["tools/current_runtime/source/"+e["path"]].count(b" = "))
                for e in decode(source[MP])["units"]],limits=spec["limits"]))
        for role,rows in clients.items():
            ast.parse(rows["heptatorch/_tensor.py"].decode(),filename=role+"/heptatorch/_tensor.py")
        runtime,units,checked = builder.check_sources(decode(source[MP]),
            output/"assembly/source82/tools/current_runtime/source",bind)
        assert len(units) == 64 and runtime == source[RP]
        parsed = builder.parse_source(runtime)
        external = sum(sum(n.decode() not in p["definitions"]
            for n in re.findall(rb'"function"\s*:\s*"([^"]+)"',raw))
            for _,raw,p in units)
        counts = {k:parsed[k] for k in ("functions","blocks","instructions")}
        counts.update(unit_count=64,external_calls=external)
        candidate_index = dict(schema="r47.half-complex-draft-source-index.v2",**result,
            limits=spec["limits"],counts=counts,actual_cold=None,actual_native=None,
            original318=None,qualification="SOURCE_ENVELOPE_AND_DAG_ONLY")
        report["candidate_index"] = put(output,"STATIC_SOURCE_INDEX.json",candidate_index)
        report["source_check"] = checked
        report["limits"] = spec["limits"]
        report["status"] = "PASS_SOURCE_CHECKED_NATIVE_NOT_RUN"
        # Every source, client, package and input record is reread without mutation.
        for path,raw in list(INPUTS.items()):
            assert read(Path(path)) == raw
        report["all_read_inputs_unchanged"] = True
        report["inputs"] = {p:identity(b) for p,b in INPUTS.items()}
        rp = put(output,"REPORT.json",report)
        hp = put(output,"HANDOFF.json",dict(report=rp,index=report["candidate_index"],
            source_inverse=report["complete_source_inverse"],
            client_inverse=report["complete_client_inverse"],
            status=report["status"],native_qualification=None))
        print(json.dumps(dict(handoff=hp,report=rp,status=report["status"]),sort_keys=True))
        return 0
    except BaseException as error:
        report.update(status="FAIL_SOURCE_DRAFT",error_type=type(error).__name__,
                      error=str(error),traceback=traceback.format_exc())
        target = output/"REPORT.json"
        if target.exists():
            target = output/"FAILURE_REPORT.json"
        with target.open("xb") as f: f.write(encode(report))
        print(json.dumps(dict(status=report["status"],report=str(target),error=str(error))),file=sys.stderr)
        return 1
if __name__ == "__main__":
    raise SystemExit(main())
