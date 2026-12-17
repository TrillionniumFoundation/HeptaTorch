"""Complete independent identities for unchanged standard original35 sessions.

The fixed resource7 identity implementation performs the live-child observation
and complete wire replay. This adapter installs it only for one original
constructor, then restores the original public protocol class before returning.
Every numerical, Owner, transport and original finish method remains inherited.
"""
import hashlib
import json
from pathlib import Path
import stat
import sys
import traceback
import types

BASIS_SHA = "e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b"
SCHEMA = "heptatorch.original35.standard-process-identity.v1"
ACTIVE_WIRES = set()


def need(value, message):
    if not value:
        raise ValueError("original35 standard process identity: " + message)


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def same(left, right):
    return encoded(left) == encoded(right)


def source_paths():
    path = Path(__file__).resolve()
    return [path, path.with_name("resource_process_identity.py")]


def whole(path, bind, expected=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path, "canonical whole source or record")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "single-link regular source or record")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, name) == getattr(after, name) for name in fields)
         and len(raw) == before.st_size, "whole physical input unchanged during read")
    digest = sha(raw)
    need(expected is None or digest == expected, "complete fixed input SHA")
    if bind is not None:
        need(bind(path, digest) == raw, "caller binds the same complete input")
    return raw, dict(path=str(path), bytes=len(raw), sha256=digest,
                     mode=stat.S_IMODE(before.st_mode))


def basis(bind):
    path = source_paths()[1]
    raw, identity = whole(path, bind, BASIS_SHA)
    value = types.ModuleType("original35_fixed_complete_original_client_identity")
    value.__file__ = str(path)
    sys.modules[value.__name__] = value
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(value.CLIENT_SHA == "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
         and value.PROTOCOL_SHA == "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9",
         "same complete original client and protocol")
    return value, identity


def construct_session(wire, *args, capture_directory, expected_image_sha256, bind, **kwargs):
    """Run the original constructor once and retain the original client object.

    capture_directory is new and outside the original raw transport directory.
    All original positional and keyword arguments are passed without changes.
    """
    need(__debug__ and not sys.flags.optimize, "all original assertions enabled")
    need(type(expected_image_sha256) is str and len(expected_image_sha256) == 64
         and all(c in "0123456789abcdef" for c in expected_image_sha256), "explicit native SHA")
    need("directory" in kwargs and kwargs["directory"] is not None,
         "the original standard session retains its complete raw transport")
    transport = Path(kwargs["directory"]).absolute()
    need(transport.parent.resolve(strict=True) == transport.parent and not transport.exists(),
         "original new canonical transport directory")
    target = Path(capture_directory).absolute()
    need(target.parent.resolve(strict=True) == target.parent and not target.exists()
         and target != transport and not target.is_relative_to(transport)
         and not transport.is_relative_to(target), "independent new capture directory")
    reader, fixed_reader = basis(bind)
    _, producer = whole(__file__, bind)
    before = reader.pin_wire(wire, bind)
    original = wire.Session
    key = id(wire)
    need(key not in ACTIVE_WIRES, "one original constructor at a time for a protocol module")
    target.mkdir(exist_ok=False)
    ACTIVE_WIRES.add(key)
    child = None
    changed = False
    try:
        reader.bind_session(wire, capture_directory=target / "original-client",
                            expected_image_sha256=expected_image_sha256, bind=bind)
        changed = True
        wrapped = wire.Session
        need(wrapped.__bases__ == (original,), "only the fixed identity subclass surrounds the original class")
        try:
            child = wrapped(*args, **kwargs)
        finally:
            need(wire.Session is wrapped, "the installed class remained unchanged during construction")
            wire.Session = original
            changed = False
        after = reader.pin_wire(wire, bind)
        need(same(after, before) and wire.Session is original,
             "all original loaded methods and the public class restored exactly")
        need(child.directory.absolute() == transport and child.exit_code is None,
             "the same original live child and original transport directory")
        reader.dump(target / "binding.json", dict(
            schema=SCHEMA, status="CAPTURED_ORIGINAL_CONSTRUCTOR_AND_CLASS_RESTORATION",
            producer=producer, fixed_identity_reader=fixed_reader,
            transport_directory=str(transport), expected_image_sha256=expected_image_sha256,
            original_constructor_calls=1, original_arguments_forwarded_unchanged=True,
            original_protocol_class_restored=True, original_loaded_sources=before,
            original_loaded_sources_after=after,
            original_protocol_or_transport_body_modified=False,
            original_numeric_or_Owner_predicates_modified=False,
            identity_from_hardware_trace=False))
        return child
    except BaseException:
        failure = dict(schema=SCHEMA, status="FAIL_CAPTURE", error=traceback.format_exc())
        if child is not None and getattr(child, "_resource_original_finish_calls", 0) == 0:
            try:
                child.finish()
                failure["original_own_child_cleanup_completed"] = True
            except BaseException:
                failure["original_own_child_cleanup_error"] = traceback.format_exc()
        reader.dump(target / "failure.json", failure)
        raise
    finally:
        if changed:
            wire.Session = original
        ACTIVE_WIRES.remove(key)


def readback(capture_directory, bind):
    """Recompute the complete original child, birth and all frame occurrences."""
    target = Path(capture_directory).absolute()
    need(target.resolve(strict=True) == target and target.is_dir() and not target.is_symlink(),
         "canonical complete capture root")
    need({p.name for p in target.iterdir()} == {"binding.json", "original-client"},
         "one complete successful capture without omitted failures or extra files")
    reader, reader_identity = basis(bind)
    binding_raw, binding_file = whole(target / "binding.json", bind)
    binding = reader.strict_json(binding_raw)
    _, producer = whole(__file__, bind)
    need(binding["schema"] == SCHEMA
         and binding["status"] == "CAPTURED_ORIGINAL_CONSTRUCTOR_AND_CLASS_RESTORATION"
         and type(binding["original_constructor_calls"]) is int
         and binding["original_constructor_calls"] == 1
         and binding["original_arguments_forwarded_unchanged"] is True
         and binding["original_protocol_class_restored"] is True
         and binding["original_protocol_or_transport_body_modified"] is False
         and binding["original_numeric_or_Owner_predicates_modified"] is False
         and binding["identity_from_hardware_trace"] is False,
         "complete explicit original-constructor scope")
    need(same(binding["producer"], producer)
         and same(binding["fixed_identity_reader"], reader_identity)
         and same(binding["original_loaded_sources"], binding["original_loaded_sources_after"]),
         "all unchanged complete producer and loaded-source records")
    proof = reader.readback(target / "original-client", bind)
    need(proof["complete_native_processes"] == 1 and len(proof["sessions"]) == 1
         and len(proof["expected_native_processes"]) == 1,
         "exactly the one original constructor in this capture")
    installation = proof["installation"]
    need(same(installation["sources"], binding["original_loaded_sources"])
         and installation["expected_image_sha256"] == binding["expected_image_sha256"],
         "the independently replayed complete original client is the installed client")
    session = proof["sessions"][0]
    need(session["launch"]["transport_directory"] == binding["transport_directory"]
         and session["expected_native_process"]["image_sha256"] == binding["expected_image_sha256"],
         "same entire original transport and actual executable")
    return dict(schema=SCHEMA, status="PASS_COMPLETE_STANDARD_ORIGINAL_SESSION",
                binding_file=binding_file, binding=binding, complete_original_identity=proof,
                transport_directory=binding["transport_directory"],
                expected_native_process=session["expected_native_process"],
                complete_request_frames=session["complete_request_frames"],
                complete_response_frames=session["complete_response_frames"],
                identity_from_hardware_trace=False, numeric_qualification_granted=False,
                family_observation_qualified=False, original35_qualified=False)


def readback_population(captures, transport_directories, bind):
    """Join an explicitly supplied original population, preserving multiplicity.

    The caller must obtain transport_directories from the unchanged original
    suite's complete case/session reader. No directory discovered from this
    capture or from the hardware observer can supply that independent census.
    """
    need(type(captures) is list and type(transport_directories) is list
         and captures and len(captures) == len(transport_directories),
         "complete independent nonempty original session population")
    capture_names = [str(Path(path).absolute()) for path in captures]
    transport_names = [str(Path(path).absolute()) for path in transport_directories]
    need(len(capture_names) == len(set(capture_names))
         and len(transport_names) == len(set(transport_names)),
         "each original transport and capture appears exactly once")
    rows, expected, seen = [], [], set()
    for capture, original_transport in zip(capture_names, transport_names, strict=True):
        path = Path(original_transport)
        need(path.resolve(strict=True) == path and path.is_dir() and not path.is_symlink(),
             "complete actual original transport directory")
        proof = readback(capture, bind)
        need(proof["transport_directory"] == original_transport,
             "one independent capture per unchanged original session in original order")
        row = proof["expected_native_process"]
        need(type(row["pid"]) is int and type(row["start_ticks"]) is int,
             "exact integer original child identity")
        key = (row["pid"], row["start_ticks"])
        need(key not in seen, "one distinct independently observed original child")
        seen.add(key)
        rows.append(proof)
        expected.append(row)
    return dict(schema="heptatorch.original35.standard-process-population.v1",
                status="PASS_COMPLETE_STANDARD_ORIGINAL_SESSION_POPULATION",
                captures=capture_names, original_transport_directories=transport_names,
                sessions=rows, expected_native_processes=expected,
                complete_native_processes=len(expected),
                complete_original_wire_occurrences=sum(row["minimum_entry_calls"] for row in expected),
                independent_original_transport_population_required=True,
                wire_multiplicity_preserved=True, identity_from_hardware_trace=False,
                numerical_qualification_transferred=False, family_observation_qualified=False,
                original35_qualified=False)
