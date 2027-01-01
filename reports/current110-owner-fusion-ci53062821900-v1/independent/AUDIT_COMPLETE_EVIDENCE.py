#!/usr/bin/env python3
"""Independently bind the complete downloaded Owner-fusion evidence; execute no HIA/native task."""
import base64, collections, functools, hashlib, io, json, pathlib, struct, time, zipfile, zlib

ROOT = pathlib.Path(__file__).resolve().parent
ZIP = ROOT / "heptatorch-owner-fusion-53062821900-original.zip"
ARTIFACT_ROOT = "/home/runner/work/_temp/heptatorch-owner-fusion-53062821900-1/"
UNIT = "/system.slice/hepta-owner-fusion-53062821900-1.service"
LIMITS = dict(source_bytes=1048576, object_bytes=1048576, functions=256, blocks=2560,
              blocks_per_function=256, instructions=8192, parameters=16, results=3,
              objects=64, link_bytes=33554432, image_bytes=16777216,
              stack_path_bytes=8384512, stack_bytes=8388608, stack_reserve_bytes=4096)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def want(raw, row):
    assert pin(raw) == {k: row[k] for k in ("bytes", "sha256")}
    return raw

def inflate(raw, row, wbits=15):
    obj = zlib.decompressobj(wbits)
    value = obj.decompress(raw, row["bytes"] + 1)
    assert obj.eof and not obj.unused_data and not obj.unconsumed_tail
    assert obj.flush() == b""
    return want(value, row)

def exact_object(pairs):
    result = {}
    for key, value in pairs:
        assert key not in result, ("duplicate JSON field", key)
        result[key] = value
    return result

def decode(raw):
    return json.loads(raw, object_pairs_hook=exact_object)

def main():
    begin = time.monotonic()
    st_before = ZIP.stat()
    census_raw = (ROOT / "COMPLETE_ARTIFACT_READBACK.json").read_bytes()
    assert pin(census_raw) == dict(bytes=2004743, sha256="6857bfab8ef89e2770912ee68505d6ec1abe873afb00801e6f4eeb045ccffb07")
    census = decode(census_raw)
    assert census["status"] == "PASS" and census["members"] == 4932
    assert census["archive"] == dict(bytes=94789383,
        sha256="6ad67ba2318cd03621ad60c2441729a3b5a33f72dc178d86908856481b85f117",
        whole_read_eof=True, zip_eocd_exact_eof=True)
    catalog = {row["path"]: row for row in census["rows"]}
    z = zipfile.ZipFile(ZIP)
    assert set(z.namelist()) == set(catalog) and len(z.namelist()) == 4932
    read_members = set()

    def read(name):
        raw = z.read(name)
        want(raw, catalog[name])
        read_members.add(name)
        return raw

    def js(name):
        return decode(read(name))

    def absolute(path):
        assert path.startswith(ARTIFACT_ROOT)
        return path[len(ARTIFACT_ROOT):]

    sealed = js("COMPLETE_FILE_CENSUS.json")
    assert sealed["file_count"] == 4931 and sealed["total_bytes"] == 324001228
    assert {row["path"] for row in sealed["files"]} == set(catalog) - {"COMPLETE_FILE_CENSUS.json"}
    for row in sealed["files"]:
        assert all(row[k] == catalog[row["path"]][k] for k in ("bytes", "sha256"))

    report = js("REPORT.json")
    request = js("REQUEST.json")
    assert report["status"] == "PASS_OWNER_FUSION_VM_UNIT27_REUSED63_LINK_MACHINE_STACK"
    assert request["ci_identifiers"] == dict(GITHUB_JOB="validate",
        GITHUB_REPOSITORY="TrillionniumFoundation/HeptaTorch", GITHUB_RUN_ATTEMPT="1",
        GITHUB_RUN_ID="53062821900", GITHUB_SHA="b9a872a3533cccbbec79c74fc2f64aaba35e6681")
    assert request["original_outer_memory_max_bytes"] == 4294967296
    assert request["original_outer_wall_seconds"] == 600 and report["elapsed_seconds"] < 600
    assert report["error"] is None and report["resource_error"] is None
    assert report["all_original_resource_limits_retained"] is True
    assert report["original14_limits"] == LIMITS
    for key in ("fresh65_qualified", "runtime_qualified", "full_PyTorch_rewrite_complete",
                "native_application_executed", "whole_worker_speedup_measured",
                "production_defaults_changed", "registry_changed", "repository_written"):
        assert report[key] is False
    reference = request["cgroup_before"]
    assert reference == report["cgroup_before"]
    assert reference["unified_path"] == UNIT and reference["path"] == "/sys/fs/cgroup" + UNIT
    assert reference["pid"] == 1889 and reference["identity"] == dict(device=29, inode=6551)
    observations = []

    def resource(row, idle):
        for key in ("pid", "identity", "path", "unified_path", "proc_self_cgroup"):
            assert row[key] == reference[key], ("resource identity", key)
        assert row["memory.max"].strip() == "4294967296"
        assert row["cpu.max"].split() == ["max", "100000"] and row["nice"] == 0
        assert 0 <= int(row["memory.current"]) <= 4294967296
        assert 0 <= int(row["memory.peak"]) <= 4294967296
        def events(text):
            fields = [line.split() for line in text.splitlines()]
            assert all(len(v) == 2 and v[1].isdigit() for v in fields)
            assert len({v[0] for v in fields}) == len(fields)
            values = {k: int(v) for k, v in fields}
            assert {"low", "high", "max", "oom", "oom_kill"} <= set(values)
            return values
        assert events(row["memory.events"]) == events(reference["memory.events"])
        assert events(row["memory.events"]) == dict(low=0, high=0, max=0, oom=0, oom_kill=0, oom_group_kill=0)
        assert row["pid"] in row["members"]
        members = sorted(set(p for group in row["groups"] for p in group["pids"]))
        assert members == row["members"]
        if idle:
            assert members == [row["pid"]]
            assert all(not g["pids"] for g in row["groups"] if g["relative_path"] != ".")
        observations.append(row)

    resource(reference, True)
    resource(report["cgroup_after"], True)
    phase_caps = [("prepare",100), ("original-owner-vm",100), ("compile-unit27",160),
                  ("link-reuse63",160), ("complete-machine-stack-startup",160)]
    assert [(p["name"], p["phase_wall_seconds"]) for p in report["phases"]] == phase_caps
    for p in report["phases"]:
        assert p == js("processes/" + p["name"] + "/PROCESS.json")
        assert p["error"] is None and not p["timed_out"] and p["returncode"] == 0
        assert not p["cleanup_errors"] and not p["cleanup_killed_pids"]
        assert p["stdout_EOF"] and p["stderr_EOF"] and p["waited_and_reaped"] and p["process_group_gone"]
        assert p["elapsed_seconds"] < p["phase_wall_seconds"]
        assert p["argv"][:4] == ["/usr/bin/python3", "-I", "-S", "-B"]
        assert p["cwd"] + "/" == ARTIFACT_ROOT and p["env"] == {"PATH": "/usr/bin:/bin"}
        for stream in ("stdout", "stderr"):
            raw = read("processes/" + p["name"] + "/" + stream + ".log")
            want(raw, p[stream])
            assert p["stream_bytes_observed"][stream] == len(raw)
        assert p["stderr"]["bytes"] == 0
        resource(p["cgroup_terminal"], True)
        assert p["resource_samples"]
        for sample in p["resource_samples"]:
            resource(sample["observation"], False)
        times = [s["elapsed_seconds"] for s in p["resource_samples"]]
        assert times == sorted(times) and times[0] < .1
        assert all(b-a < 1.2 for a,b in zip(times,times[1:]))
    protocol = js("executor-protocol/actual-v1/REPORT.json")
    assert protocol["status"] == "PASS_REAL_PIPE_TERMINALS_AND_RESOURCE_REFUSALS"
    assert protocol["actual_pipe_processes"] == 4 and protocol["synthetic_resource_refusals"] == 26
    assert protocol["resource_fixture_is_synthetic"] and not protocol["aggregate_cgroup_qualification"]
    assert len(protocol["actual_pipe_tests"]) == 4 and len(protocol["refusals"]) == 26
    for row in protocol["actual_pipe_tests"]:
        assert bool(row["actual_failure"]) == row["expected_failure"]
        terminal = row["terminal"]
        assert terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["waited_and_reaped"]
        assert terminal["process_group_gone"] and not terminal["cleanup_errors"]
    want(read("executor-protocol/RUN_ONCE.py"), dict(bytes=24176, sha256="966e840c14abb23fde7d44308f1a764b4705024d351736d352ca4ef94d372b47"))
    want(read("executor-protocol/TEST_PROCESS_AND_RESOURCES.py"), dict(bytes=6757, sha256="184b278124bdab392cc7e5530bd1eae284ab7c4bc5b17ebc0c98ff8bf0dc838e"))

    prefix = "prepared/vm/model-v1/"
    model = js(prefix + "REPORT.json")
    assert model["status"] == "PASS_COMPLETE395_FULL_EVENTS_OUTPUTS_AND_ALL8_ACTUAL_MUTANTS"
    assert (model["CPU_seconds"], model["wall_seconds"], model["address_space_bytes"]) == (60,90,1073741824)
    assert model["elapsed_seconds"] < 90
    assert model["original_VM_per_case_instruction_bound"] == 12000000
    assert model["original_closure_functions"] == 395 and model["complete_inputs"] == 4143
    want(read("prepared/vm/ORIGINAL_VM_AND_MODEL.py"), dict(bytes=21927,sha256="4eb0d3d5787448a43e1c145d9db0453002819cff99c1bcd147a7e59d2b2d1031"))
    want(read("prepared/vm/CHECK_MODEL.py"), dict(bytes=17089,sha256="676aefe685a9d2370cd2c32f1a8c30e0c03e402fa67d8f669c5759874111ee21"))
    pool = js(prefix + "INPUTS.json")
    assert len(pool) == 4143
    payload_bytes = 0
    for digest, row in pool.items():
        payload = decode(want(read(prefix + row["path"]), row["payload"]))
        packed = want(base64.b64decode(payload["data_base64"],validate=True),payload["zlib"])
        raw = inflate(packed,payload["raw"])
        assert row["raw"] == payload["raw"] and digest == payload["raw"]["sha256"]
        payload_bytes += len(raw)

    @functools.lru_cache(maxsize=32)
    def owner(row_sha):
        row = pool[row_sha]
        payload = js(prefix + row["path"])
        packed = base64.b64decode(payload["data_base64"],validate=True)
        return inflate(want(packed,payload["zlib"]),payload["raw"])

    decoded_event_bytes = 0
    def event_bytes(record):
        nonlocal decoded_event_bytes
        assert record["schema"] == "heptatorch.complete-memory-event-fixed12.v1"
        assert record["format"] == "<BQBBB"
        assert record["fields"] == ["operation_1_load_2_store","u64_offset","old_byte_present","old_byte_or_zero","stored_byte_or_zero_for_load"]
        compressed = want(base64.b64decode(record["data_base64"],validate=True),record["zlib"])
        raw = inflate(compressed,record["raw"])
        assert len(raw) == record["records"]*12
        decoded_event_bytes += len(raw)
        return raw

    def apply_events(raw, events, expected_output):
        state = bytearray(raw)
        stores = 0
        for op, offset, present, old, value in struct.iter_unpack("<BQBBB", events):
            assert op in (1,2) and present in (0,1)
            assert present == int(offset < len(state))
            assert old == (state[offset] if present else 0)
            if op == 1:
                assert value == 0
            elif present:
                state[offset] = value
                stores += 1
        assert bytes(state) == expected_output
        return stores

    cases_raw = want(read(prefix+"CASES.jsonl"),model["complete_case_rows"])
    lines = cases_raw.splitlines(keepends=True)
    index = js(prefix+"CASE_INDEX.json")
    assert len(lines) == len(index) == 4160
    statistics = collections.Counter()
    names = set()
    for raw, index_row in zip(lines,index):
        want(raw,index_row["record"])
        case = decode(raw)
        assert raw.endswith(b"\n") and case["label"] == index_row["label"] and case["label"] not in names
        names.add(case["label"])
        a,b,c = case["old"],case["new"],case["immediate_predecessor"]
        ea,eb,ec = [event_bytes(v["events"]) for v in (a,b,c)]
        assert ea == eb == ec and a["outcome"] == b["outcome"] == c["outcome"]
        without = lambda calls:{k:v for k,v in calls.items() if k!="r43_local_getw_scan3920v1_27"}
        assert without(a["calls"]) == without(b["calls"]) and b["calls"] == c["calls"]
        assert a["calls"].get("r43_local_getw_scan3920v1_27",0) >= b["calls"].get("r43_local_getw_scan3920v1_27",0)
        assert 0 <= b["instructions"] <= c["instructions"] <= 12000000 and a["instructions"] <= 12000000
        src = want(owner(case["input"]["sha256"]),case["input"])
        dst = want(owner(case["output"]["sha256"]),case["output"])
        stores = apply_events(src,ea,dst)
        statistics["cases"] += 1
        statistics[case["kind"]] += 1
        statistics["first_traps"] += a["outcome"]["first_trap"] is not None
        statistics["write_cases"] += stores > 0
        for label,key in (("old_instructions","old"),("new_instructions","new"),("immediate_predecessor_instructions","immediate_predecessor")):
            statistics[label] += case[key]["instructions"]
    assert dict(statistics) == model["statistics"]
    assert {f"all-byte-values-{field}-{lane}-{value}" for field in ("active","kind") for lane in range(8) for value in range(256)} <= names
    assert (statistics["projection_exhaustive_byte"],statistics["projection_boundary"],statistics["full_original_owner"],statistics["full_mutated_owner"],statistics["first_traps"],statistics["write_cases"]) == (4096,38,10,16,43,7)
    mutant_count = 0
    for key,directory,size in (("mutants","mutants",8),("fusion_mutants","fusion-mutants",7)):
        assert len(model[key]) == size
        for row in model[key]:
            mutant = decode(want(read(prefix+directory+"/"+row["name"]+".json"),row["report"]))
            assert mutant["name"] == row["name"]
            old,new = mutant["original"],mutant["mutant"]
            eo,en = event_bytes(old["events"]),event_bytes(new["events"])
            src = want(owner(mutant["input"]["sha256"]),mutant["input"])
            old_out = want(owner(mutant["original_output"]["sha256"]),mutant["original_output"])
            new_out = want(owner(mutant["mutant_output"]["sha256"]),mutant["mutant_output"])
            apply_events(src,eo,old_out);apply_events(src,en,new_out)
            assert old["outcome"] != new["outcome"] or eo != en or old_out != new_out
            assert mutant["whole_mutant_utf8"].startswith("fn ")
            mutant_count += 1

    official = want(read("ORIGINAL_NATIVE.zip"),request["official_zip"])
    with zipfile.ZipFile(io.BytesIO(official)) as original:
        assert len(original.namelist()) == 543
        for name in original.namelist():
            assert original.read(name) == read("prepared/official/"+name)
    prep,component,link,machine = [js(n) for n in ("prepared/PREPARATION_REPORT.json","component/REPORT.json","linked/REPORT.json","machine/REPORT.json")]
    assert prep["status"] == "PASS_FIXED_OWNER_FUSION_PREPARATION"
    assert component["status"] == "PASS_ONE_UNIT_AND_ALL254_MACHINE_RECORDS"
    assert link["status"] == "PASS_COMPLETE64_STACK_AND_ONE_ACTUAL_LINK"
    assert machine["status"] == "PASS_ALL64_MACHINE_STACK_AND_ORIGINAL_STARTUP"
    for obj in (prep,component,link,machine):
        assert obj["original14_limits"] == LIMITS
    assert component["native_compiler_invocations"] == 1
    assert link["compiler_processes_this_controller"] == 0 and link["linker_processes_this_controller"] == 1
    assert link["objects_from_parent_build"] == 63 and not link["fresh65_qualification"]
    assert not machine["fresh65_qualification"] and not machine["application_executed"] and not machine["runtime_qualified"]
    for name, obj, stream in (("component",component,"OBJECT.after.o"),("linked",link,"link.stdout")):
        proc = js(name+"/PROCESS.json")
        assert proc == obj["process"] and proc["returncode"] == 0 and not proc["timed_out"]
        assert proc["waited_and_reaped"] and proc["stdout_EOF"] and proc["stderr_EOF"]
        assert proc["original_timeout_seconds"] == 120 and proc["elapsed_seconds"] < 120
        assert proc["child_user_cpu_seconds"] + proc["child_system_cpu_seconds"] < 120
        want(read(name+"/"+stream),proc["stdout"])
        assert read(name+("/compiler.stderr" if name=="component" else "/link.stderr")) == b""
        observed = js(name+"/OBSERVED_LIMITS.json")
        assert observed == obj["observed_limits"]
        assert observed["cpu_seconds"] == [120,120] and observed["address_space_bytes"] == [1073741824,1073741824]
        assert observed["nice"] == 19 and observed["wall_alarm_seconds"] == 150
        assert observed["proc_self_cgroup"] == "0::"+UNIT+"\n"
    assert request["trigger"]["candidate_complete_unit"]["git_blob_sha"] == "82deeb877312b20f848f129b6c37daebfc8bbb95"
    candidate = want(read("component/SOURCE.after.hepta"),request["trigger"]["candidate_complete_unit"])
    assert hashlib.sha1(b"blob "+str(len(candidate)).encode()+b"\0"+candidate).hexdigest() == "82deeb877312b20f848f129b6c37daebfc8bbb95"
    assert pin(candidate) == prep["fused_unit"] == component["source_after"] == report["actual_source_candidate"]
    package = "prepared/package/"
    profile = decode(want(read(package+"PROFILE.json"),prep["successor_profile"]))
    for path,row in profile["files"].items():
        want(read(package+path),row)
    builder = want(read(package+"tools/current_runtime/build.py"),dict(bytes=18797,sha256="e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"))
    ns = {"__name__":"_readback_original_builder","__file__":str(ROOT/"virtual/package/tools/current_runtime/build.py")}
    exec(compile(builder,ns["__file__"],"exec"),ns)
    assert ns["LIMITS"] == LIMITS
    virtual = ROOT/"virtual/package"
    source_root = virtual/pathlib.PurePosixPath(profile["source_manifest"]).parent
    def bound(path,expected):
        return want(read(package+path.relative_to(virtual).as_posix()),
                    dict(bytes=catalog[package+path.relative_to(virtual).as_posix()]["bytes"],sha256=expected))
    runtime, checked, summary = ns["check_sources"](js(package+profile["source_manifest"]),source_root,bound)
    assert summary == prep["source_summary"] == link["source_summary"] == machine["source_summary"]
    assert pin(runtime) == prep["fused_runtime"]
    inspector = want(read("prepared/unit-inputs/inspect_stack.py"),dict(bytes=4962,sha256="71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"))
    ins = {"__name__":"_readback_original_inspector"}
    exec(compile(inspector,"<fixed-original-inspector>","exec"),ins)
    proof_raw = inflate(want(read("machine/COMPLETE64_MACHINE_STACK_PROOF.json.zlib"),machine["proof"]["compressed"]),machine["proof"]["decoded"])
    proof = decode(proof_raw)
    bindings = js("linked/ALL64_BINDINGS.json")
    archived_views = js("linked/FULL64_MACHINE.after.json")
    assert len(checked) == len(bindings) == len(archived_views) == len(proof["units"]) == 64
    objects,views = [],[]
    for (entry,source,parsed),binding,record in zip(checked,bindings,proof["units"]):
        assert entry["name"] == binding["name"] == record["name"]
        name = entry["name"]
        target = "component/OBJECT.after.o" if name=="scan3920v1_27" else "prepared/official/native/result/cold/"+name+".o"
        obj = read(target)
        assert absolute(record["object"]["path"]) == target
        assert pin(obj) == binding["object_after"] == {k:record["object"][k] for k in ("bytes","sha256")}
        assert pin(source) == binding["source_after"] == record["source"]
        if name!="scan3920v1_27":
            assert binding["source_after"] == binding["source_before"] and binding["object_after"] == binding["object_before"]
        view = ins["inspect"](source,obj)
        assert view == record["decoded"]
        assert len(source)<=LIMITS["source_bytes"] and len(obj)<=LIMITS["object_bytes"]
        views.append(view);objects.append(obj)
    assert views == archived_views
    stack = ins["longest"](views)
    assert stack == js("linked/FULL_STACK.after.json") == proof["complete_stack"]
    assert {k:v for k,v in stack.items() if k!="per_function_path_bytes"} == link["after_stack"] == machine["stack"]
    payload = b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in objects)
    assert payload == read("linked/link.request.bin")
    assert pin(payload) == link["new_request"] == proof["complete_link_payload"] and len(payload)<=LIMITS["link_bytes"]
    image = read("linked/link.stdout")
    assert pin(image) == link["native"] == machine["native"] == proof["native"]
    assert len(image)<=LIMITS["image_bytes"] and image[:6]==b"\x7fELF\x02\x01"
    startup_raw = want(read("machine/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json"),machine["complete_startup"])
    startup = decode(startup_raw)
    assert startup == proof["complete_startup"] and startup["whole_actual_HIA_header_executed"]
    header = bytes.fromhex(startup["complete_header_hex"])
    assert len(header)==4096 and header==image[:4096] and pin(header)==startup["complete_header"]
    assert startup["current_native"] == pin(image)
    assert startup["maximum_path_bytes"] == stack["maximum_path_bytes"] <= LIMITS["stack_path_bytes"]
    assert startup["required_stack_bytes"] == stack["required_stack_bytes"] <= LIMITS["stack_bytes"]
    for item in startup["current_immediates"]:
        assert struct.unpack_from("<I",image,item["offset"])[0] == item["value"]
    for item in startup["current_callsite_relocations"]:
        assert image[item["offset"]:item["offset"]+4].hex()==item["bytes_hex"]
        displacement=struct.unpack_from("<i",image,item["offset"])[0]
        assert displacement==item["signed_rel32"]
        assert item["offset"]+4+displacement==item["target_file_offset"]
        at=item["target_file_offset"]
        assert image[at:at+4].hex()==item["target_prologue_hex"]

    transport = js("LOG_TRANSPORT_MANIFEST.json")
    assert transport["decoded_bytes_cap"]==67108864 and transport["emitted_bytes_cap"]==25165824
    assert transport["decoded_bytes"]<=transport["decoded_bytes_cap"] and transport["emitted_bytes"]<=transport["emitted_bytes_cap"]
    assert not transport["execution_budgets_changed"] and len(transport["files"])==3
    decoded_total=0; critical_files=None
    for row in transport["files"]:
        path=row["name"] if row["name"]=="CRITICAL_REPORTS.json.gz" else "log-transport/"+row["name"]
        packed=want(read(path),row["compressed"])
        offset=0
        for index,part in enumerate(row["parts"]):
            assert part["index"]==index and part["offset"]==offset and part["bytes"]<=49152
            want(packed[offset:offset+part["bytes"]],part)
            offset+=part["bytes"]
        assert offset==len(packed) and len(row["parts"])==row["part_count"]
        value=inflate(packed,row["decoded"],31);decoded_total+=len(value)
        if "original_path" in row:
            assert value==read(row["original_path"])
        else:
            critical=decode(value);critical_files=critical["files"]
            for name,item in critical_files.items():
                body=want(base64.b64decode(item["data_base64"],validate=True),item)
                assert body==read(name)
    assert decoded_total==transport["decoded_bytes"]
    required={n for n in catalog if n.startswith(prefix+"payloads/") or n.startswith(prefix+"mutants/") or n.startswith(prefix+"fusion-mutants/")}
    required|={prefix+n for n in ("REPORT.json","CASES.jsonl","CASE_INDEX.json","INPUTS.json")}
    assert required<=set(critical_files)
    z.close()
    st_after=ZIP.stat()
    assert (st_before.st_dev,st_before.st_ino,st_before.st_size,st_before.st_mtime_ns,st_before.st_ctime_ns)==(st_after.st_dev,st_after.st_ino,st_after.st_size,st_after.st_mtime_ns,st_after.st_ctime_ns)
    audit=dict(schema="heptatorch.owner-fusion.independent-complete-evidence-audit.v1",status="PASS",
        run_id=53062821900,attempt=1,head_sha=request["ci_identifiers"]["GITHUB_SHA"],
        archive=census["archive"],complete_artifact_readback=pin(census_raw),
        whole_members=4932,whole_member_bytes=325131509,independently_cross_bound_member_count=len(read_members),
        original_official_members_whole_equal=543,resource_observation_count=len(observations),
        original_outer_wall_seconds=600,actual_outer_wall_seconds=report["elapsed_seconds"],
        actual_cgroup=reference["path"],memory_max_bytes=4294967296,
        peak_memory_bytes=max(int(row["memory.peak"]) for row in observations),memory_events_delta_zero=True,
        phase_count=5,all_phase_real_pipe_EOF_and_quiescent_records_bound=True,
        preflight=dict(actual_pipe_cases=4,synthetic_resource_refusals=26,synthetic_resources_are_not_actual_cgroup_evidence=True),
        vm=dict(cases=dict(statistics),input_output_payloads=4143,complete_payload_decoded_bytes=payload_bytes,
                complete_event_decoded_bytes_including_mutants=decoded_event_bytes,
                all_payload_zlib_crc_eof=True,all_three_event_streams_and_outcomes_equal=True,
                event_replay_produces_every_complete_output_byte=True,negative_mutants_rejected=mutant_count,
                original_closure_functions=395,VM_reexecuted_by_this_audit=False),
        source_summary=summary,all64_original_source_checks_recomputed=True,all64_original_machine_decodes_recomputed=True,
        full_stack_recomputed={k:v for k,v in stack.items() if k!="per_function_path_bytes"},
        original14_limits=LIMITS,native=pin(image),unit27_object=component["new_object"],
        actual_native_compilers_in_CI=1,actual_native_linkers_in_CI=1,reused_objects=63,
        complete_machine_proof=machine["proof"],critical_complete_file_count=len(critical_files),
        transport_decoded_bytes=decoded_total,transport_gzip_crc_single_stream_eof_verified=True,
        job_log_connector_status="Two fetch attempts returned Transport closed; full bytes recovered from the exact official artifact",
        extraction_attempt_status="Initial duplicate extraction stopped with ENOSPC; only own partial extraction removed; full streaming readback then passed",
        native_reexecuted_by_this_audit=False,application_executed=False,fresh65_qualified=False,
        runtime_qualified=False,full_PyTorch_rewrite_complete=False,whole_worker_speedup_measured=False,
        elapsed_wall_seconds=time.monotonic()-begin)
    out=ROOT/"INDEPENDENT_COMPLETE_EVIDENCE_AUDIT.json"
    data=(json.dumps(audit,indent=2,sort_keys=True)+"\n").encode()
    out.write_bytes(data)
    print(json.dumps(dict(status=audit["status"],report=dict(path=str(out),**pin(data)),
        elapsed_seconds=audit["elapsed_wall_seconds"],VM_cases=statistics["cases"],
        complete_payloads=4143,critical_complete_files=len(critical_files),native=pin(image))))

if __name__=="__main__":
    main()

