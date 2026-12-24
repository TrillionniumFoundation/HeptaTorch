#!/usr/bin/env python3
"""Bind a readonly bridge request to current common or canonical caller programs.

The actual process validator remains context_bridge.verify_context. No caller
may supply an environment mapping, and this module never mutates os.environ.
"""
import hashlib
import json
import os
import re
from pathlib import Path
import stat
import types

SCHEMA = "heptatorch.current-job.complete-supervised-context-request.v1"
COMMON_PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-common-v1/native-context-v1/"
CANONICAL_PREFIX = "continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-v1/"
REQUEST_PATH = "continuation/current_job_supervised_context_v1/context_request.py"
BRIDGE = json.loads("{\"path\":\"continuation/current_job_supervised_context_v1/context_bridge.py\",\"blob_sha\":\"9df5bfdc81669ae450016ddbb8729c11fb785349\",\"bytes\":27137,\"sha256\":\"1893fabd9931960c11afd80baf9871f0cf1e0fa88bdef8b16ea141d26279afd9\"}")
MAXIMUM_BYTES = 8 * 1024 * 1024
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(value, message):
    if not value:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def decode(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "duplicate complete context request field")
            result[key] = value
        return result
    def constant(value):
        raise ValueError("non-finite complete context request")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)


def pin_identity(pin):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
         and type(pin["path"]) is str and pin["path"]
         and type(pin["bytes"]) is int and 0 < pin["bytes"] <= MAXIMUM_BYTES,
         "closed complete context request source pin")
    for name, length in (("blob_sha", 40), ("sha256", 64)):
        need(type(pin[name]) is str and len(pin[name]) == length
             and all(char in "0123456789abcdef" for char in pin[name]),
             "complete context request source identity")
    return {name: pin[name] for name in ("blob_sha", "bytes", "sha256")}


def whole_pin(pin):
    wanted = pin_identity(pin)
    path = Path(pin["path"])
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "canonical whole context request source")
    info = path.lstat()
    before = {name: getattr(info, name) for name in STAT_FIELDS}
    need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1
         and info.st_size == wanted["bytes"], "ordinary complete context request source")
    with path.open("rb") as stream:
        need({name: getattr(os.fstat(stream.fileno()), name) for name in STAT_FIELDS} == before,
             "same complete context request source opened")
        raw = stream.read(wanted["bytes"] + 1)
        need({name: getattr(os.fstat(stream.fileno()), name) for name in STAT_FIELDS} == before,
             "same complete context request source while read")
    need(identity(raw) == wanted
         and {name: getattr(path.lstat(), name) for name in STAT_FIELDS} == before,
         "entire context request source bytes and physical identity")
    return raw, dict(path=str(path), identity=identity(raw), stat=before)


def load_bridge(producer_root, sources):
    root = Path(producer_root)
    need(root.is_absolute() and root.resolve(strict=True) == root and root.is_dir(),
         "canonical original context producer root")
    pin = dict(BRIDGE, path=str(root / BRIDGE["path"]))
    need(type(sources) is dict and sources.get("bridge") == pin,
         "fixed bridge source under the actual producer checkout")
    raw, fact = whole_pin(pin)
    module = types.ModuleType("whole_actual_parent_context_bridge")
    module.__file__ = pin["path"]
    exec(compile(raw, module.__file__, "exec", dont_inherit=True, optimize=0), module.__dict__)
    module.need(module.same_value(sources["bridge"], pin), "same typed complete bridge pin")
    return module


def request_value(value, path):
    need(type(value) is dict and set(value) == {
        "schema", "request_path", "record", "producer_root", "producer_pin", "purpose", "sources",
    } and value["schema"] == SCHEMA and value["request_path"] == str(path),
         "closed exact complete supervised context request")
    need(type(value["producer_root"]) is str and type(value["purpose"]) is str
         and type(value["producer_pin"]) is dict and type(value["sources"]) is dict,
         "complete supervised context request caller fields")
    return value


def relative_pin(pin, root):
    path = Path(pin["path"])
    need(path.is_absolute() and root in path.parents, "complete source is under its actual producer checkout")
    return dict(pin, path=path.relative_to(root).as_posix())


def checked_scope(B, request, proof):
    purpose = request["purpose"]
    need(purpose in ("common-build", "canonical-finite"), "one exact production parent-context purpose")
    context = proof["context"]
    workspace = B.canonical_directory(Path(context["GITHUB_WORKSPACE"]))
    root = B.canonical_directory(Path(request["producer_root"]))
    sources = request["sources"]
    expected_relative = ".native-active" if purpose == "common-build" else ".canonical-source"
    need(root == workspace / expected_relative, "exact distinct current producer checkout")
    head_raw, head_fact = B.whole(root / ".git/HEAD")
    need(head_raw == (context["GITHUB_SHA"] + "\n").encode("ascii"),
         "same detached current-head producer checkout")
    required = {"bridge", "context_request", "supervisor"}
    required |= ({"gate", "build", "fixture", "source_guard"} if purpose == "common-build"
                 else {"driver", "execution_input", "numeric_fixture"})
    need(set(sources) == required, "closed complete production bridge source set")
    need(sources["context_request"]["path"] == str(root / REQUEST_PATH)
         and sources["supervisor"]["path"] == str(root / "tests/current_runtime_process.py"),
         "exact current adapter and original supervisor paths")
    request_raw, request_fact = B.whole(sources["context_request"]["path"], sources["context_request"])
    own_raw = Path(__file__).resolve(strict=True).read_bytes()
    need(B.identity(own_raw) == B.identity(request_raw), "same complete executing request adapter body")
    record, record_fact = B.readonly_record(request["record"])
    if purpose == "common-build":
        need(request["producer_pin"]["path"] == COMMON_PREFIX + "gate.py"
             and B.same_value(relative_pin(sources["gate"], root), request["producer_pin"])
             and sources["build"]["path"] == str(root / COMMON_PREFIX / "build.py")
             and sources["fixture"]["path"] == str(root / COMMON_PREFIX / "fixture-input.json")
             and sources["source_guard"]["path"] == str(root / COMMON_PREFIX / "require_build_source.py"),
             "whole exact current common producer and child source paths")
        raw, unused = B.whole(sources["fixture"]["path"], sources["fixture"])
        fixture = B.decode(raw)
        need(fixture["schema"] == "heptatorch.public-logical-reductions.tracked-common.native-fixture-input.v1"
             and B.same_value(fixture["programs"]["gate"], request["producer_pin"])
             and B.same_value(fixture["programs"]["build"], relative_pin(sources["build"], root))
             and B.same_value(fixture["dependencies"]["current_build_source_gate"], relative_pin(sources["source_guard"], root))
             and B.same_value(fixture["dependencies"]["current_context_bridge"], relative_pin(sources["bridge"], root))
             and B.same_value(fixture["dependencies"]["current_context_request"], relative_pin(sources["context_request"], root))
             and [row["role"] for row in record["children"]] == ["common-build"]
             and record["children"][0]["program"] == "build",
             "exact full common fixture and single declared original build child")
    else:
        need(request["producer_pin"]["path"] == CANONICAL_PREFIX + "finite/driver.py"
             and B.same_value(relative_pin(sources["driver"], root), request["producer_pin"])
             and sources["execution_input"]["path"] == str(root / CANONICAL_PREFIX / "native-execution-input.json"),
             "whole exact current canonical producer and execution declaration")
        raw, unused = B.whole(sources["execution_input"]["path"], sources["execution_input"])
        execution = B.decode(raw)
        need(execution["schema"] == "heptatorch.public-logical.current-native-execution-input.v1"
             and execution["prefix"] == CANONICAL_PREFIX
             and B.same_value(execution["numeric_driver"], request["producer_pin"])
             and B.same_value(execution["context_bridge"], relative_pin(sources["bridge"], root))
             and B.same_value(execution["context_request"], relative_pin(sources["context_request"], root))
             and sum(B.same_value(row, relative_pin(sources["numeric_fixture"], root))
                     for row in execution["numeric_fixtures"].values()) == 1
             and [row["role"] for row in record["children"]] == ["torch", "native-a", "native-b"]
             and all(row["program"] == "driver" for row in record["children"]),
             "one whole current family input and exact three original finite children")
    for child in record["children"]:
        need(child["dynamic_files"].get("request") == request["request_path"],
             "every original child binds this whole late-created request by SHA")
    return dict(producer_detached_HEAD=head_fact, complete_request_adapter=request_fact)


def create_request(path, *, record_pin, producer_root, producer_pin, purpose, sources):
    """Persist a complete request after the immutable parent record exists."""
    path = Path(path)
    B = load_bridge(producer_root, sources)
    B.checked_pin(record_pin, absolute=True)
    B.checked_pin(producer_pin, absolute=False)
    folder = B.canonical_directory(path.parent)
    need(path.is_absolute() and not path.exists() and not path.is_symlink()
         and not (stat.S_IMODE(folder.lstat().st_mode) & 0o022),
         "fresh canonical readonly request under its owned parent directory")
    request = dict(schema=SCHEMA, request_path=str(path), record=dict(record_pin),
        producer_root=str(producer_root), producer_pin=dict(producer_pin),
        purpose=purpose, sources=json.loads(json.dumps(sources)))
    proof = B.verify_context(record_pin, producer_root=producer_root,
        producer_pin=producer_pin, purpose=purpose, sources=sources, role="parent")
    checked_scope(B, request, proof)
    raw = B.encode(request)
    need(len(raw) <= MAXIMUM_BYTES, "bounded whole context request")
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC, 0o600)
    try:
        with os.fdopen(descriptor, "wb", closefd=False) as stream:
            need(stream.write(raw) == len(raw), "whole context request written")
            stream.flush()
            os.fchmod(descriptor, 0o444)
            os.fsync(descriptor)
    finally:
        os.close(descriptor)
    directory_descriptor = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_CLOEXEC)
    try:
        os.fsync(directory_descriptor)
    finally:
        os.close(directory_descriptor)
    pin = dict(path=str(path), **B.identity(raw))
    reread, fact = B.readonly_record(pin)
    need(B.same_value(reread, request), "whole readonly request complete typed readback")
    verified = verify_request(pin, record_path=record_pin["path"], record_sha256=record_pin["sha256"])
    need(verified["role"] == "parent", "only the actual producer creates its complete request")
    return pin


def verify_request(pin, *, record_path=None, record_sha256=None):
    """Verify a whole request and the same production bridge validator."""
    raw, initial_fact = whole_pin(pin)
    value = request_value(decode(raw), pin["path"])
    B = load_bridge(value["producer_root"], value["sources"])
    saved, fact = B.readonly_record(pin)
    need(B.same_value(saved, value) and B.same_value(fact, initial_fact),
         "same complete readonly typed request before process verification")
    B.checked_pin(value["record"], absolute=True)
    B.checked_pin(value["producer_pin"], absolute=False)
    need((record_path is None) is (record_sha256 is None),
         "both explicit original argv record bindings or neither")
    if record_path is not None:
        need(type(record_path) is str and type(record_sha256) is str
             and value["record"]["path"] == record_path and value["record"]["sha256"] == record_sha256,
             "complete request agrees with both original child record arguments")
    record, record_fact = B.readonly_record(value["record"])
    current = B.process_snapshot(os.getpid())
    if current["pid"] == record["producer"]["process"]["pid"]:
        role = "parent"
    else:
        roles = []
        for child in record["children"]:
            row, argv, dynamic = B.expanded_child(record, value["record"], child["role"])
            if current["argv"] == argv and current["cwd"] == row["cwd"]:
                roles.append(row["role"])
        need(len(roles) == 1, "one complete actual child command selects its declared role")
        role = roles[0]
    proof = B.verify_context(value["record"], producer_root=value["producer_root"],
        producer_pin=value["producer_pin"], purpose=value["purpose"], sources=value["sources"], role=role)
    scope = checked_scope(B, value, proof)
    need(B.same_value(B.readonly_record(pin)[1], fact)
         and B.same_value(B.readonly_record(value["record"])[1], record_fact),
         "whole request and parent record unchanged after actual process verification")
    return dict(
        schema=SCHEMA + ".verified",
        status="PASS_COMPLETE_PRODUCTION_PARENT_CONTEXT_ONLY",
        context=dict(proof["context"]),
        shared=dict(request=dict(pin=pin, fact=fact), record=proof["record"],
                    producer=proof["producer"], sources=proof["sources"], scope=scope),
        process=proof["consumer"],
        role=role,
        complete_bridge_verification=proof,
        authority=dict(B.AUTHORITY),
    )


def request_from_arguments(path, sha256, record_path, record_sha256):
    """Read all original argv bindings before calling the actual validator."""
    need(type(sha256) is str and len(sha256) == 64
         and all(value in "0123456789abcdef" for value in sha256),
         "exact whole request SHA in the original child argv")
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path and not path.is_symlink(),
         "exact canonical request argv path")
    info = path.lstat()
    need(stat.S_ISREG(info.st_mode) and 0 < info.st_size <= MAXIMUM_BYTES,
         "bounded ordinary original request argv input")
    raw = path.read_bytes()
    need(len(raw) == info.st_size and identity(raw)["sha256"] == sha256,
         "complete caller-bound request bytes")
    pin = dict(path=str(path), **identity(raw))
    proof = verify_request(pin, record_path=str(record_path), record_sha256=record_sha256)
    return pin, proof


def current_baseline_context(activation, config, commit, scope, inputs, *, supervised_context=None):
    """Retain every original baseline predicate; use actual verified parent fields."""
    if supervised_context is None:
        return activation.current_context(config, commit, scope, inputs)
    verified = verify_request(supervised_context)
    return baseline_context_from_fields(activation, config, commit, scope, inputs, verified["context"])


def baseline_context_from_fields(activation, config, commit, scope, inputs, job_context):
    C = activation.C
    bind_checkout_layout = activation.bind_checkout_layout
    C.need(re.fullmatch(r"[0-9a-f]{40}", commit) is not None
           and job_context.get("GITHUB_ACTIONS") == "true"
           and job_context.get("GITHUB_SHA") == commit
           and job_context.get("GITHUB_REPOSITORY") == config["repository"]
           and job_context.get("GITHUB_WORKFLOW") == config["workflow_name"]
           and job_context.get("GITHUB_JOB") == "native"
           and job_context.get("GITHUB_REF") in config["allowed_refs"],
           "one explicitly bound current GitHub job and commit")
    run_id, attempt = job_context.get("GITHUB_RUN_ID", ""), job_context.get("GITHUB_RUN_ATTEMPT", "")
    C.need(re.fullmatch(r"[1-9][0-9]*", run_id) is not None
           and re.fullmatch(r"[1-9][0-9]*", attempt) is not None,
           "complete current run and attempt identities")
    layout = bind_checkout_layout(config, commit, Path(job_context["GITHUB_WORKSPACE"]),
                                  C.ROOT, inputs)
    head = inputs.bind(C.relative(C.ROOT, ".git/HEAD"))
    C.need(head == (commit + "\n").encode("ascii"), "exact detached current checkout HEAD")
    expected = C.relative(C.ROOT, "build/unified4005-scalar-native/" + run_id + "-" + attempt)
    C.need(scope == expected and scope.absolute() == scope and scope.resolve() == scope,
           "fresh same-run scope under the bound repository")
    return dict(repository=config["repository"], workflow=config["workflow_name"],
        ref=job_context["GITHUB_REF"], job="native", run_id=run_id, run_attempt=attempt,
        head_sha=commit, detached_HEAD=C.identity(head),
        relative_scope=scope.relative_to(C.ROOT).as_posix(), checkout_layout=layout)

