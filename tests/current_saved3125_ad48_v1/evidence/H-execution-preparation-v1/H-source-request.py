#!/usr/bin/env python3
"""Restore exact frozen source, then source-check only; never invoke native or Torch."""
import hashlib, importlib.util, json, os, stat, sys, time, traceback, urllib.request
from pathlib import Path
CONFIG = json.loads("{\"schema\":\"heptatorch.current3125.ad48.observer-v2.H-source-preparation.v1\",\"root\":\"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch\",\"output\":\"/tmp/HeptaTorch-current3125-original48-source-preflight-v1\",\"inputs\":[{\"path\":\"tests/common2699_f64_factory_successor_v1/engine.py\",\"bytes\":9561,\"sha256\":\"347eeb1b6388f0e95c0083202fdd7bfdd814a1ad4f486e5dd45994ea9ca20adc\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/common2699_f64_factory_successor_v1/model.py\",\"bytes\":11341,\"sha256\":\"d79fd3fe4fea78da37b314f3176a24ae3616f355f503f7c39e8c42bbc6dd076f\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/common2699_f64_factory_successor_v1/source-lock.json\",\"bytes\":6780,\"sha256\":\"fd0766e164a310f9b7873c3152388d2a1342476edb817d11115dd11dfe56cd18\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/common2699_f64_factory_successor_v1/transport.py\",\"bytes\":2868,\"sha256\":\"d1eb6550440e610fac48db70843d7d59ede9c601ed6c82bd828c152a78622d44\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/current_runtime_process.py\",\"bytes\":9586,\"sha256\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/differentiable_view_native_review/owner_client.py\",\"bytes\":9780,\"sha256\":\"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/differentiable_view_native_review/protocol.py\",\"bytes\":4215,\"sha256\":\"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/f64_clone_autograd_smoke_v1/binding.py\",\"bytes\":7323,\"sha256\":\"b1db8fec245232e136c06ba4e580bfcd383e4685c384412eb318489f80d79d9b\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/f64_clone_autograd_smoke_v1/run.py\",\"bytes\":6530,\"sha256\":\"0ff7820f230d4141099690a94a90418e4aa156b451c141bff19c70335852af73\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/f64_inplace_ad_saved_v1/engine.py\",\"bytes\":9269,\"sha256\":\"8b6cd9292b82ffc9f819fb9e60c66ecad381ff5369838d7a8c4f6d4984ad4390\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/f64_inplace_ad_saved_v1/gate_stage.py\",\"bytes\":4479,\"sha256\":\"ebdb1166311b07497281e162f970d5e9c7483ed0b003c5f17adb82395751a9c4\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/f64_inplace_ad_saved_v1/model.py\",\"bytes\":10843,\"sha256\":\"ca746215f57d97123967f52c61a9ebbfd1cf0e5bc147cbc48e64a0b2fc67da76\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/f64_inplace_ad_saved_v2/adapter.py\",\"bytes\":4860,\"sha256\":\"2ec43bbc0a4c6d53aa62353b42ec6b1bfec5c77f4fd32d6e1115048acbb85f91\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/half_logical/__init__.py\",\"bytes\":83,\"sha256\":\"4c5fbdf0c7f8da54986ba8c0aef475abc92284941bcf215c0545a3528dc8b8fb\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/half_logical/native.py\",\"bytes\":29406,\"sha256\":\"9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/half_logical/reference.py\",\"bytes\":10182,\"sha256\":\"5bb6a3804717968dba37f3174809a7c1eee5b225f0a3085b44fcec7656155528\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/numeric_predicates/__init__.py\",\"bytes\":84,\"sha256\":\"7d9b42b2f3b86a533773fdb030f2cb539632f68ffdb22874a5071d0a4cc1b64f\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/numeric_predicates/cases.py\",\"bytes\":5237,\"sha256\":\"e69bebed091db88ef81eda2ea2052af6b2d88c74840909ee27e2cbdf6a9ec694\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/numeric_predicates/native.py\",\"bytes\":12082,\"sha256\":\"c0e9d1ba6f0dac5499f091333611a5bea0fb6f4a25e74faa39f35486fd404d2d\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/rankn_inplace_logical_ad_discovery_v2/model_v1/read_model.py\",\"bytes\":35908,\"sha256\":\"7cfed00195d0a120f6276dd6bb759e6047956172c6e28738a91d96125caa85d7\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tools/ci/common2699_original_groups_v1/resource.py\",\"bytes\":7709,\"sha256\":\"20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3\",\"ref\":\"dbf8f9955cc5644b8368302a552c9a5fbcfe26b3\"},{\"path\":\"tests/typed_training_inplace_ad48_v1/README.md\",\"bytes\":3197,\"sha256\":\"b96d433f09ccc44e83e7a559b47c4c29968da221b1c9dbedd6598cffc84ef590\",\"ref\":\"1b2da6df71182da4ca06aa65292a4cc2b6114fbd\"},{\"path\":\"tests/typed_training_inplace_ad48_v1/binding.py\",\"bytes\":7333,\"sha256\":\"2f03282274c9054623e5b4a88eb83d824900ae29b3822c8947b2c50cc253fb11\",\"ref\":\"1b2da6df71182da4ca06aa65292a4cc2b6114fbd\"},{\"path\":\"tests/typed_training_inplace_ad48_v1/check.py\",\"bytes\":3445,\"sha256\":\"75f221dba8638a1080baf875934893a599318e4358b2a046dc118d3e153911d6\",\"ref\":\"1b2da6df71182da4ca06aa65292a4cc2b6114fbd\"},{\"path\":\"tests/typed_training_inplace_ad48_v1/derive.py\",\"bytes\":1614,\"sha256\":\"91bf48f26fcae3baaff53756c54a52a74517222bcec7e027a4130acbe40f4ddf\",\"ref\":\"1b2da6df71182da4ca06aa65292a4cc2b6114fbd\"},{\"path\":\"tests/typed_training_inplace_ad48_v1/engine.py\",\"bytes\":17674,\"sha256\":\"7eceba02d30affc7839c553ab5c7d1f952555b8cb39b5fb1d78543aac7d59e66\",\"ref\":\"1b2da6df71182da4ca06aa65292a4cc2b6114fbd\"},{\"path\":\"tests/typed_training_inplace_ad48_v1/gate_stage.py\",\"bytes\":1719,\"sha256\":\"ce9b8774c19908d233ec82e8413f20555bba6586d9dbeb33ac092e2bd258a8f3\",\"ref\":\"1b2da6df71182da4ca06aa65292a4cc2b6114fbd\"},{\"path\":\"tests/typed_training_inplace_ad48_v1/model.py\",\"bytes\":18410,\"sha256\":\"aa125f8effe9eac8cc9ea40a38f7d44c5ec4917012cdedb04cff3df57d2795fe\",\"ref\":\"1b2da6df71182da4ca06aa65292a4cc2b6114fbd\"},{\"path\":\"tests/typed_training_inplace_ad48_v1/reference.py\",\"bytes\":8305,\"sha256\":\"7719cba9582ef7f8f87978c6ddc6b96a76d31164564987f447797c23cb94aa41\",\"ref\":\"1b2da6df71182da4ca06aa65292a4cc2b6114fbd\"},{\"path\":\"tests/typed_training_inplace_ad48_v1/run.py\",\"bytes\":4648,\"sha256\":\"a23052a7798b92e3aed589540a29d09d218137fd3004e888d4f36daf26668ece\",\"ref\":\"1b2da6df71182da4ca06aa65292a4cc2b6114fbd\"},{\"path\":\"tests/typed_training_inplace_ad48_v1/source-lock.json\",\"bytes\":3711,\"sha256\":\"641579dc38c4f6c9446b1fefb47ace4ec5380594d337003304dadd6c16f42b9f\",\"ref\":\"1b2da6df71182da4ca06aa65292a4cc2b6114fbd\"},{\"path\":\"tests/typed_training_inplace_ad48_v2/model_patch.py\",\"bytes\":5534,\"sha256\":\"9d22acda629fa0f94f4c2d1da5e4f536022f88150179b7765d69ab1c16f423b0\",\"ref\":\"cba38bf4147db1b0f98eacb6fcbbf996c0844ecd\"},{\"path\":\"tests/typed_training_inplace_ad48_v2/engine_patch.py\",\"bytes\":1278,\"sha256\":\"28a466d86af4ff43670343530956ed5cd3bf17f5a8ba7fc2008338ef1293a173\",\"ref\":\"cba38bf4147db1b0f98eacb6fcbbf996c0844ecd\"},{\"path\":\"tests/typed_training_inplace_ad48_v2/adapter.py\",\"bytes\":6114,\"sha256\":\"a5e7c125ee827a6caf3cece6e29a80b0709af207943c605d9ec554399c2ad386\",\"ref\":\"cba38bf4147db1b0f98eacb6fcbbf996c0844ecd\"},{\"path\":\"tests/typed_training_inplace_ad48_v2/run.py\",\"bytes\":297,\"sha256\":\"6717445faae539e96804c3304b44b88d904ab88209e7095362378a58b40bcc04\",\"ref\":\"cba38bf4147db1b0f98eacb6fcbbf996c0844ecd\"},{\"path\":\"tests/typed_training_inplace_ad48_v2/gate_stage.py\",\"bytes\":286,\"sha256\":\"c3f209355d0d29d254668b6df2d9b1d379e5f6bb5cc2698fc888a46306313767\",\"ref\":\"cba38bf4147db1b0f98eacb6fcbbf996c0844ecd\"},{\"path\":\"tests/typed_training_inplace_ad48_v2/check.py\",\"bytes\":4193,\"sha256\":\"8ace6b275789424e19c62f324b4a51b4d254ed7a3c947ca005548d9dfba3ee14\",\"ref\":\"cba38bf4147db1b0f98eacb6fcbbf996c0844ecd\"},{\"path\":\"tests/typed_training_inplace_ad48_v2/runtime-contract.json\",\"bytes\":9241,\"sha256\":\"0a9497d12cf7e1ac4f91f6c55ca825cfafb2f884dea776d836728a05ff70fc01\",\"ref\":\"cba38bf4147db1b0f98eacb6fcbbf996c0844ecd\"},{\"path\":\"tests/typed_training_inplace_ad48_v2/source-lock.json\",\"bytes\":2377,\"sha256\":\"2c99950a287249a350d6e44c864f8e83de21f6ca4b6d59dc6466e5c925168a8f\",\"ref\":\"cba38bf4147db1b0f98eacb6fcbbf996c0844ecd\"},{\"path\":\"tests/typed_training_inplace_ad48_v2/README.md\",\"bytes\":1700,\"sha256\":\"313914b0a1bb34c920451380d3fe780cc3a9c78f04153706c5a3377ef7a5b02a\",\"ref\":\"cba38bf4147db1b0f98eacb6fcbbf996c0844ecd\"},{\"path\":\"tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta\",\"bytes\":19708,\"sha256\":\"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e\",\"ref\":\"cba38bf4147db1b0f98eacb6fcbbf996c0844ecd\"},{\"path\":\"tests/current_saved3125_ad48_v1/runtime_bridge.py\",\"bytes\":9482,\"sha256\":\"defe88e5ec94258ce55ecd78766668cf7b0ddfa2fbf96178df698d6b565b5e4a\",\"ref\":\"7cb8630da0f69242e755bae25014830eafb09f03\"},{\"path\":\"tests/current_saved3125_ad48_v1/bridge-contract.json\",\"bytes\":21422,\"sha256\":\"a46dc954a6e34a59c7a979ea8593170d5b80b86546df55b4916bef893e9973ab\",\"ref\":\"7cb8630da0f69242e755bae25014830eafb09f03\"},{\"path\":\"tests/current_saved3125_ad48_v1/binding_patch.py\",\"bytes\":14449,\"sha256\":\"e7e080244a21165c9cf069f666374c69acfeefe752ef8f343a296d34a4778d20\",\"ref\":\"7cb8630da0f69242e755bae25014830eafb09f03\"},{\"path\":\"tests/current_saved3125_ad48_v1/adapter.py\",\"bytes\":8195,\"sha256\":\"c27a8922759230a65fb8fe6b482db008f5f59f8d0cf360fe393bbc70bf0b4623\",\"ref\":\"7cb8630da0f69242e755bae25014830eafb09f03\"},{\"path\":\"tests/current_saved3125_ad48_v1/run.py\",\"bytes\":291,\"sha256\":\"6cece533d807a09f47bfc3241592fa09c4327e98204c29716564e024e2c6c4a9\",\"ref\":\"7cb8630da0f69242e755bae25014830eafb09f03\"},{\"path\":\"tests/current_saved3125_ad48_v1/gate_stage.py\",\"bytes\":284,\"sha256\":\"7991446a68a27cae34ffed76a0be0622762c624ad5ad579afc89da154a6bf1c8\",\"ref\":\"7cb8630da0f69242e755bae25014830eafb09f03\"},{\"path\":\"tests/current_saved3125_ad48_v1/check.py\",\"bytes\":1116,\"sha256\":\"db94a18f73bbf26fe8b5a5b05932aac1b3db3bbb69dc872c5f04df70a7219131\",\"ref\":\"7cb8630da0f69242e755bae25014830eafb09f03\"},{\"path\":\"tests/current_saved3125_ad48_v1/execution-lock.json\",\"bytes\":1275,\"sha256\":\"f9006275ec0c0a56f0778b5b8abd06e9f6f8c16a178b93a7b8a57c3d411bbdc3\",\"ref\":\"7cb8630da0f69242e755bae25014830eafb09f03\"},{\"path\":\"tests/current_saved3125_ad48_v1/source-lock.json\",\"bytes\":14968,\"sha256\":\"cadacc9a219816b8933511b0071630de87014676d072a991157a187bf03dd8ff\",\"ref\":\"7cb8630da0f69242e755bae25014830eafb09f03\"},{\"path\":\"tests/current_saved3125_ad48_v1/README.md\",\"bytes\":2179,\"sha256\":\"1e87542d3e16c91ea8d0fbef4a821639572d0439f468cd0bf7c0d9d52761ac9d\",\"ref\":\"7cb8630da0f69242e755bae25014830eafb09f03\"}],\"aggregate\":\"/tmp/HeptaTorch-current-saved3125-paired-H-v1/paired-cold/build/composed/aggregate.hepta\",\"only_source_preflight\":true,\"native_or_Torch_executed\":false}")
def need(value, message):
    if not value:
        raise ValueError(message)
def pin(path):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink(), "ordinary complete source")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
        need(stream.read(1) == b"", "complete source EOF")
    z = path.lstat()
    need(all(getattr(a, key) == getattr(z, key) for key in
             ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")),
         "whole source identity stable during read")
    return dict(bytes=z.st_size, sha256=digest)
def save(path, value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
root = Path(CONFIG["root"])
output = Path(CONFIG["output"])
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
     "actual isolated source-check flags")
output.mkdir(parents=True, exist_ok=False)
save(output / "configuration.json", CONFIG)
result = dict(schema=CONFIG["schema"], status="RUNNING", native_executed=False, Torch_executed=False)
restored = []
started = time.monotonic()
try:
    for item in CONFIG["inputs"]:
        path = root / item["path"]
        need(path.is_relative_to(root) and ".." not in path.parts, "exact declared source location")
        expected = {key: item[key] for key in ("bytes", "sha256")}
        if path.exists() or path.is_symlink():
            need(pin(path) == expected, "complete existing source bytes equal; never overwrite")
            restored.append(dict(path=str(path), source="existing-complete-equal", identity=expected))
            continue
        url = "https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/" + item["ref"] + "/" + item["path"]
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "HeptaTorch-exact-source"}), timeout=60) as response:
            need(response.status == 200, "fixed public Git source response")
            raw = response.read(item["bytes"] + 1)
            need(response.read(1) == b"", "bounded whole Git response EOF")
        need(len(raw) == item["bytes"] and hashlib.sha256(raw).hexdigest() == item["sha256"],
             "exact fixed complete source bytes")
        path.parent.mkdir(parents=True, exist_ok=True)
        need(path.parent.resolve() == path.parent, "no relocated source ancestors")
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
        need(pin(path) == expected, "actual new complete source readback")
        restored.append(dict(path=str(path), source="immutable-public-Git-create-only", identity=expected))
    save(output / "restoration.json", restored)
    before = {row["path"]: pin(row["path"]) for row in restored}
    save(output / "inputs-before.json", before)
    process_path = root / "tests/current_runtime_process.py"
    need(pin(process_path) == dict(bytes=9586, sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),
         "whole original source-only process supervisor")
    spec = importlib.util.spec_from_file_location("ad48_v2_source_only_original_process", process_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    gate = root / "tests/current_saved3125_ad48_v1"
    commands = [
        [sys.executable, "-I", "-S", "-B", str(gate / "check.py"),
         "--aggregate", CONFIG["aggregate"], "--output", str(output / "source")],
        [sys.executable, "-I", "-S", "-B", str(gate / "run.py"), "--help"],
        [sys.executable, "-I", "-S", "-B", str(gate / "gate_stage.py"), "--help"],
    ]
    processes = []
    for index, argv in enumerate(commands):
        control = output / ("control-%02d" % index)
        control.mkdir(exist_ok=False)
        receipt = module.execute(argv, control, 60, cwd=root, mirror_stderr=False)
        processes.append(receipt)
        need(receipt.get("started") is True and receipt.get("exit_code") == 0
             and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True
             and receipt.get("stderr_bytes") == 0 and not receipt.get("timed_out")
             and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors")
             and not receipt.get("running_descendants_after_cleanup") and not receipt.get("execution_error"),
             "complete actual source-check process and both CLI entry points")
    report = json.loads((output / "source/report.json").read_bytes())
    need(report["status"] == "PASS_COMPLETE_SOURCE_INVERSES_AND_VISITED_WORK_MODEL"
         and report["complete_runtime_contract"]["aggregate"]["sha256"]
             == "16456ce6bc379aca3f721c98f5e2fd059d9549bf3faa7d0d5641967ea38f14d5"
         and report["native_executed"] is False and report["Torch_executed"] is False,
         "actual full observer source-only admission")
    after = {path: pin(path) for path in before}
    save(output / "inputs-after.json", after)
    need(after == before, "all original/new source bytes unchanged through complete check")
    result.update(status="PASS_COMPLETE_OBSERVER_V2_SOURCE_PREPARATION_ONLY",
                  complete_source_check=report, source_report=pin(output / "source/report.json"),
                  processes=processes, all_inputs_unchanged=True)
except BaseException:
    result.update(status="FAIL_SOURCE_PREPARATION_RETAINED", traceback=traceback.format_exc(),
                  completed_restorations=restored)
    raise
finally:
    result["elapsed_seconds"] = time.monotonic() - started
    save(output / "report.json", result)
print(json.dumps(dict(status=result["status"], source_report=result["source_report"])), flush=True)
