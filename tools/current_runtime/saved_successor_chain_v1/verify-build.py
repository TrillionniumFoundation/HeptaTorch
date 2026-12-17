def verify_build(build):
    """Bind the actual current image and every explicit complete ancestor."""
    build = Path(build).resolve(strict=True)
    config_path = HERE / "complete-cold-chain.json"
    config = json.loads(read(config_path))
    need(config["schema"] == "heptatorch.saved-successor.complete-cold-chain.v1"
         and config["target_profile"] == PROFILE
         and config["numerical_qualification_transferred"] is False,
         "explicit exact current target and complete ancestor scope")
    stages = config["stages"]
    need(len(stages) >= 3 and stages[0]["kind"] == "strict2831"
         and stages[0]["functions"] == 2831
         and Path(stages[-1]["build"]).resolve(strict=True) == build,
         "complete ordered2831-to-current actual cold chain")
    reader_path = HERE / "reader-repository/tools/current_runtime/linker_image16_v1/application_reader.py"
    original_reader = HERE / "reader-repository/tests/native_extensions_v3/cold_pair.py"
    need(identity(reader_path)["sha256"] == READER and identity(original_reader)["sha256"] == COLD_PAIR,
         "whole unchanged original artifact readers")
    proofs = []
    sources = []
    for index, stage in enumerate(stages):
        directory = Path(stage["build"]).resolve(strict=True)
        binding_path = HERE / stage["binding"]
        need(identity(binding_path)["sha256"] == stage["binding_sha256"],
             "whole fixed complete cold reader for every actual ancestor")
        implementation = load(binding_path, "saved_complete_chain_" + str(index))
        if stage["kind"] == "strict2831":
            proof = implementation.verify_build(directory)
            need(proof["profile"]["source"] == stage["source_sha256"]
                 and proof["profile"]["native"] == stage["native_sha256"]
                 and proof["all_cold_inputs_unchanged"] is True,
                 "complete original2831 cold proof with its complete source inverses")
            normalized = proof
        else:
            need(stage["kind"] == "complete-native", "explicit complete current reader")
            proof = implementation.bind(directory / "build.json", directory / "native/heptatorch",
                                        artifact_reader=reader_path)
            need(proof["functions"] == stage["functions"]
                 and proof["source_sha256"] == stage["source_sha256"]
                 and proof["native_sha256"] == stage["native_sha256"]
                 and proof["exact_full_artifact_reader"] is True
                 and proof["exact_source_reconstructed"] is True
                 and proof["independent_complete_parent_byte_inverse"] is True,
                 "every actual source, image, object, request, stream and producer")
            normalized = dict(proof, cold_root=str(directory),
                              actual_external_inputs=proof["original_inputs"])
        aggregate = read(directory / "aggregate.hepta")
        need(hashlib.sha256(aggregate).hexdigest() == stage["source_sha256"],
             "whole actual source in the ordered chain")
        bodies = {m[1].decode():m[0] for m in re.finditer(
            rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n", aggregate, re.M | re.S)}
        need(len(bodies) == stage["functions"]
             and len(re.findall(rb"^fn ", aggregate, re.M)) == stage["functions"],
             "all complete unique HIA functions")
        if index:
            top = json.loads(read(directory / "build.json"))
            parent = Path(top["parent"]["path"]).resolve(strict=True)
            need(read(parent) == sources[-1][0]
                 and record(top["parent"], parent)["sha256"] == stages[index-1]["source_sha256"],
                 "actual standalone parent bytes equal the preceding actual cold aggregate")
        sources.append((aggregate, bodies))
        proofs.append(normalized)
    expected = config["saved_function_pins"]
    need(set(expected) == {"to_view_root_retain", "to_view_base_node", "to_view_base_release",
         "to_view_audit", "publish_tensor", "retained_publish_original", "binary_saved_command",
         "saved_create", "saved_public_release", "tensor_row_release"},
         "all ten original Saved and ViewInfo production bodies")
    for name, row in expected.items():
        original = sources[0][1][name]
        need(dict(bytes=len(original),sha256=hashlib.sha256(original).hexdigest()) == row
             and all(bodies[name] == original for _, bodies in sources),
             "entire Saved and ViewInfo body unchanged throughout the actual chain")
    current = proofs[-1]
    before = census(build)
    top = json.loads(read(build / "build.json"))
    native = json.loads(read(build / "native/build.json"))
    need(top["schema"] == config["target_build_schema"]
         and top["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY"
         and top["functions"] == PROFILE["functions"]
         and top["units"] == PROFILE["units"]
         and top["native_processes"] == PROFILE["units"] + 1,
         "exact current actual cold population")
    need(top["all_inputs_unchanged"] is True and top["objects_reused"] is False
         and all(top[k] is False for k in ("native_executed", "Torch_executed", "runtime_qualified",
                  "component_numerical_qualification_transferred", "full_pytorch_rewrite_complete")),
         "original complete build-only scope")
    for role, path in (("source", build/"aggregate.hepta"), ("native", build/"native/heptatorch"),
                       ("native_build", build/"native/build.json"),
                       ("source_admission", build/"source-admission.json")):
        record(top[role], path)
    need(native["source_sha256"] == PROFILE["source"] and native["native_sha256"] == PROFILE["native"]
         and len(native["processes"]) == PROFILE["units"] + 1,
         "the exact actual current native image")
    parent = Path(top["parent"]["path"]).resolve(strict=True)
    composer = Path(top["composer"]["path"]).resolve(strict=True)
    builder = Path(top["builder"]["path"]).resolve(strict=True)
    support = Path(top["support_root"]).resolve(strict=True)
    partitioner = support / "tools/current_runtime/integrated_is_set_to1317_v1"
    portable = support / "tools/current_runtime/linker_image16_v1/portable.py"
    compiler = Path(top["tools"]["compiler"]["path"]).resolve(strict=True)
    linker = Path(top["tools"]["linker_image16"]["path"]).resolve(strict=True)
    rows = top["processes"]
    need(len(rows) == 3, "all complete current outer processes")
    flags = [rows[0]["argv"][0], "-I", "-S", "-B"]
    planned = [
        ("compose", 1200, [*flags, str(composer), "--parent", str(parent), "--output", str(build/"composed")]),
        ("partition", 1200, [*flags, str(partitioner/"partition_portable.py"), "--runtime", str(build/"aggregate.hepta"),
            "--rng", str(partitioner/"rng03.hepta"), "--owners", str(partitioner/"owners.hepta"),
            "--name", config["target_partition_name"], "--prefix", PROFILE["prefix"],
            "--output", str(build/"partition")]),
        ("cold-native", 1800, [*flags, str(portable), "--manifest", str(build/"partition/manifest.json"),
            "--source-root", str(build/"partition"), "--compiler", str(compiler), "--linker", str(linker),
            "--output", str(build/"native")])]
    outer = {}
    for (name, timeout, argv), terminal in zip(planned, rows, strict=True):
        directory = build/"processes"/name
        need(json.loads(read(directory/"terminal.json")) == terminal
             and terminal["argv"] == argv and terminal["exit_code"] == 0 and terminal["pid"] > 0
             and terminal["timed_out"] is False and terminal["stdout_EOF"] is True
             and terminal["stderr_EOF"] is True, "exact successful original outer request")
        need(json.loads(read(directory/"request.json")) ==
             dict(argv=argv, cwd=str(builder.parent.parents[2]), timeout_seconds=timeout),
             "complete exact original isolated process request")
        for stream in ("stdout", "stderr"):
            need(identity(directory/stream) == terminal[stream], "whole original process stream")
        need(terminal["stderr"]["bytes"] == 0, "clean original outer stderr")
        outer[name] = {f:identity(directory/f) for f in ("request.json", "terminal.json", "stdout", "stderr")}
    need(census(build) == before
         and all(census(Path(p["cold_root"])) == p["cold_census"]
                 and {path:identity(path) for path in p["actual_external_inputs"]} == p["actual_external_inputs"]
                 for p in proofs), "every current and ancestor cold artifact and full external input unchanged")
    return dict(profile=PROFILE, cold_root=str(build), cold_census=before,
        original_artifact_reader=current["native_artifact_binding"],
        source_admission=current["source_admission"], outer_processes=outer,
        complete_actual_Saved_and_ViewInfo_HIA_functions=expected,
        actual_external_inputs=current["actual_external_inputs"],
        all_cold_inputs_unchanged=True, source_recomposed_exactly=True,
        complete_original_artifact_reader=True, parent2831_complete_build=proofs[0],
        complete_ancestor_builds=proofs[:-1], independent_current_complete_build=current,
        complete_actual_cold_chain_config=identity(config_path),
        numerical_qualification_transferred=False)
