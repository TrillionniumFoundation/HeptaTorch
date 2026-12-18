"""Append the actual source domain to every complete original Owner decode.

Both the original decoder and its entire verifier execute before the extra
source-domain check. The original snapshot is returned unchanged. Every raw
Owner byte is retained, then independently decoded and checked by readback.
"""
import gzip
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = "a38b5f15071959f8b092a04730012ce0266d1ab084c535908c036c7749305569"
IMAGE = "37a0ae3f3efbc56c7343628eefe16fc4e7feaa8ba4e0c40f97f25c65c7bd95b3"
DOMAIN = "11343eb90b2482a499f53a2c32d00a04932fd18270df32a24d4dc4ca9dd31cb4"


def need(value, message):
    if not value:
        raise ValueError("actual resource Owner domain: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode()


def save(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def identity(path, bind):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not path.is_symlink(),
         "one ordinary complete evidence file")
    raw = bind(path)
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before, name) == getattr(after, name) for name in fields)
         and len(raw) == after.st_size, "whole evidence file stable during read")
    return raw, dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode))


def load(path, bind, name):
    raw, row = identity(path, bind)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(bind(path) == raw, "entire source reader unchanged through import")
    return module, row


def source_domain(bind):
    path = HERE / "resource_owner_domain.py"
    bind(path, DOMAIN)
    audit, row = load(path, bind, "actual_original7_owner_source_domain")
    need(row["sha256"] == DOMAIN, "entire independently checked original Owner domain helper")
    extra_path = HERE / "resource_extended_owner_domain.py"
    bind(extra_path, "63caec81198e034dbd278fb6aee8bd1ab0ed132f714794a3089071fb4065338a")
    extra, extra_row = load(extra_path, bind, "actual_original7_complete_extra_owner_domains")
    need(extra_row["sha256"] == "63caec81198e034dbd278fb6aee8bd1ab0ed132f714794a3089071fb4065338a",
         "whole explicit additional Owner domain composer")
    extended, dependencies = extra.configure(audit, bind)
    return extended, dict(original_audit_source=row, complete_extra_domain_source=extra_row,
                          complete_extra_domain_dependencies=dependencies)


def owner_reader(directory, proof, bind):
    need(proof["whole_byte_inverse_exact"] is True
         and set(proof["changed_definitions"]) == {"pin_profile", "decode_owner"},
         "the whole original Owner file only has its existing identity/tag adaptation")
    relative = proof["derived_path"]
    need(Path(relative).name == relative, "one confined derived Owner source name")
    path = directory / relative
    raw = bind(path, proof["derived_sha256"])
    restored = raw
    for edit in reversed(proof["edits"]):
        old, new = bytes.fromhex(edit["before_hex"]), bytes.fromhex(edit["after_hex"])
        need(restored.count(new) == edit["count"], "every original Owner identity inverse is unique")
        restored = restored.replace(new, old, edit["count"])
    need(sha(restored) == proof["original_sha256"]
         and bind(Path(proof["original_path"]), proof["original_sha256"]) == restored,
         "the entire physical original Owner reader is recovered without predicate changes")
    module, row = load(path, bind, "actual_original7_full_owner_reader")
    need(module.SOURCE == SOURCE and module.IMAGE == IMAGE,
         "this exact actual2831 Owner reader")
    return module, row


class Capture:
    def __init__(self, owner, repository, evidence, group, proof, bind):
        need(__debug__ and not sys.flags.optimize and group in ("r4", "backward", "r3"),
             "complete asserted original recipe group")
        need(HERE == Path(repository).resolve(strict=True) / "tools/current_runtime/original35_a38_dispatch_r151_v1",
             "the actual source-bound isolated observer repository")
        self.evidence, self.bind = Path(evidence), bind
        self.root = self.evidence / "actual-owner-domains"
        self.root.mkdir(exist_ok=False)
        (self.root / "raw").mkdir()
        (self.root / "observations").mkdir()
        self.original_decode, self.original_verify = owner.decode_owner, owner.verify_snapshot
        original, reader_row = owner_reader(self.evidence, proof, bind)
        need(self.original_decode.__code__ == original.decode_owner.__code__
             and self.original_verify.__code__ == original.verify_snapshot.__code__,
             "the installed actual original decoder and every original verification assertion")
        self.audit, audit_row = source_domain(bind)
        bind(Path(__file__).resolve())
        self.count = 0
        self.records = []
        self.raw_identity = {}
        self.header = dict(schema="heptatorch.actual2831.original7-complete-owner-domain-capture.v1",
            group=group, source_sha256=SOURCE, native_sha256=IMAGE,
            original_owner_derivation=proof, derived_owner_source=reader_row,
            audit_source=audit_row, observer_source=dict(bytes=Path(__file__).stat().st_size,
                                                        sha256=sha(bind(Path(__file__).resolve()))),
            original_decoder_and_verifier_executed_before_additional_domain=True,
            original_decoder_returned_unchanged=True, original_cases_modified=False,
            native_or_Torch_executed_by_capture=False)
        save(self.root / "source.json", encoded(self.header))

    def __call__(self, raw, pointer=0):
        need(type(raw) is bytes and type(pointer) is int and 0 <= pointer < 1 << 64,
             "actual original whole raw Owner and pointer")
        digest = sha(raw)
        path = self.root / "raw" / (digest + ".owner.gz")
        if digest not in self.raw_identity:
            with path.open("xb") as target:
                with gzip.GzipFile(filename="", mode="wb", fileobj=target, compresslevel=1, mtime=0) as stream:
                    stream.write(raw)
            compressed = self.bind(path)
            self.raw_identity[digest] = dict(path="raw/" + path.name, bytes=len(raw), sha256=digest,
                gzip_bytes=len(compressed), gzip_sha256=sha(compressed))
        snapshot = self.original_decode(raw, pointer)
        need(snapshot["full_sha256"] == digest and snapshot["length"] == len(raw)
             and snapshot["pointer"] == pointer, "complete original decoded subject")
        unchanged = encoded(snapshot)
        verified = self.original_verify(snapshot)
        certificate = self.audit.certify_owner_domain(snapshot)
        need(encoded(snapshot) == unchanged
             and snapshot["source_sha256"] == SOURCE and snapshot["native_sha256"] == IMAGE,
             "all original decoded fields remain unchanged after both complete verifiers")
        need(certificate["original_owner_full_sha256"] == digest
             and certificate["original_owner_bytes"] == len(raw), "the domain is bound to every actual raw byte")
        self.count += 1
        record = dict(index=self.count, raw=self.raw_identity[digest], pointer=pointer,
            decoded_snapshot=snapshot, complete_original_verification=verified,
            added_source_domain=certificate)
        relative = "observations/%08d.json.gz" % self.count
        raw_record = encoded(record)
        save(self.root / relative, gzip.compress(raw_record, compresslevel=1, mtime=0))
        self.records.append(dict(path=relative, json_bytes=len(raw_record), json_sha256=sha(raw_record),
                                 gzip_bytes=(self.root / relative).stat().st_size,
                                 gzip_sha256=sha(self.bind(self.root / relative))))
        return snapshot

    def finish(self):
        value = dict(self.header, observations=self.records, observation_count=self.count,
                     raw_owners=list(self.raw_identity.values()), unique_raw_owners=len(self.raw_identity),
                     all_original_decode_calls_recorded=True)
        save(self.root / "manifest.json", encoded(value))
        return readback(self.root, self.bind, require_observations=False)


def install(owner, repository, evidence, group, proof, bind):
    capture = Capture(owner, repository, evidence, group, proof, bind)
    owner.decode_owner = capture
    return capture


def readback(directory, bind, require_observations=True):
    need(__debug__ and not sys.flags.optimize, "all original assertions remain enabled in pure readback")
    directory = Path(directory).resolve(strict=True)
    raw_manifest, manifest_pin = identity(directory / "manifest.json", bind)
    manifest = json.loads(raw_manifest)
    need(manifest["schema"] == "heptatorch.actual2831.original7-complete-owner-domain-capture.v1"
         and manifest["source_sha256"] == SOURCE and manifest["native_sha256"] == IMAGE
         and manifest["group"] in ("r4", "backward", "r3")
         and manifest["original_decoder_and_verifier_executed_before_additional_domain"] is True
         and manifest["original_decoder_returned_unchanged"] is True
         and manifest["original_cases_modified"] is False,
         "the complete explicit current-source observation boundary")
    need(json.loads(bind(directory / "source.json")) == {key:manifest[key] for key in
         ("schema", "group", "source_sha256", "native_sha256", "original_owner_derivation",
          "derived_owner_source", "audit_source", "observer_source",
          "original_decoder_and_verifier_executed_before_additional_domain", "original_decoder_returned_unchanged",
          "original_cases_modified", "native_or_Torch_executed_by_capture")}, "complete immutable pre-execution source header")
    owner, owner_pin = owner_reader(directory.parent, manifest["original_owner_derivation"], bind)
    audit, audit_pin = source_domain(bind)
    need(owner_pin == manifest["derived_owner_source"] and audit_pin == manifest["audit_source"],
         "exact original and additional entire reader implementations")
    reader_raw = bind(Path(__file__).resolve())
    need(manifest["observer_source"] == dict(bytes=len(reader_raw), sha256=sha(reader_raw)),
         "the complete actual capture and independent replayer implementation")
    count = manifest["observation_count"]
    need(type(count) is int and count >= (1 if require_observations else 0)
         and count == len(manifest["observations"]), "all complete actual Owner observations")
    raw_rows = {row["sha256"]:row for row in manifest["raw_owners"]}
    need(len(raw_rows) == len(manifest["raw_owners"]) == manifest["unique_raw_owners"], "all unique actual raw Owners")
    expected_paths = {"source.json", "manifest.json"}
    raw_seen, observed = set(), []
    for digest, row in raw_rows.items():
        need(row["path"] == "raw/" + digest + ".owner.gz", "digest-named confined raw Owner")
        compressed = bind(directory / row["path"], row["gzip_sha256"])
        raw = gzip.decompress(compressed)
        need(len(compressed) == row["gzip_bytes"] and len(raw) == row["bytes"] and sha(raw) == digest,
             "every compressed and uncompressed original Owner byte through gzip EOF")
        expected_paths.add(row["path"])
    for index, pin in enumerate(manifest["observations"], 1):
        need(pin["path"] == "observations/%08d.json.gz" % index, "complete ordered observation census")
        compressed = bind(directory / pin["path"], pin["gzip_sha256"])
        encoded_row = gzip.decompress(compressed)
        need(len(compressed) == pin["gzip_bytes"] and len(encoded_row) == pin["json_bytes"]
             and sha(encoded_row) == pin["json_sha256"], "entire recorded decoded Owner and domain certificate")
        row = json.loads(encoded_row)
        need(row["index"] == index and row["raw"] == raw_rows[row["raw"]["sha256"]],
             "every observation names one whole preserved raw Owner")
        raw = gzip.decompress(bind(directory / row["raw"]["path"], row["raw"]["gzip_sha256"]))
        snapshot = owner.decode_owner(raw, row["pointer"])
        need(snapshot == row["decoded_snapshot"], "all decoded original header, descriptor and table fields reproduce raw bytes")
        verified = owner.verify_snapshot(snapshot)
        need(verified == row["complete_original_verification"], "the entire original Owner verifier executes again")
        added = audit.certify_owner_domain(snapshot)
        need(added == row["added_source_domain"], "the complete observed source-domain census independently recomputes")
        raw_seen.add(row["raw"]["sha256"])
        expected_paths.add(pin["path"])
        observed.append(dict(index=index, raw_owner_sha256=row["raw"]["sha256"],
                             decoded_owner_sha256=sha(encoded(snapshot)),
                             original_verification_sha256=sha(encoded(verified)),
                             added_domain_sha256=sha(encoded(added))))
    need(raw_seen == set(raw_rows) and manifest["all_original_decode_calls_recorded"] is True,
         "every preserved raw Owner is covered by full original and additional verification")
    actual_paths = {p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file()}
    need(actual_paths == expected_paths and bind(directory / "manifest.json") == raw_manifest,
         "complete evidence population and unchanged whole manifest")
    return dict(schema="heptatorch.actual2831.original7-complete-owner-domain-readback.v1",
        status="PASS_ALL_ORIGINAL_OWNER_AND_ADDITIONAL_DOMAIN_CHECKS" if count else "PREPARED_NO_OWNER_OBSERVATIONS",
        group=manifest["group"], source_sha256=SOURCE, native_sha256=IMAGE,
        manifest=manifest_pin, observations=count, unique_raw_owners=len(raw_rows),
        unique_raw_owner_bytes=sum(row["bytes"] for row in raw_rows.values()),
        complete_observation_results=observed, original_Owner_assertions_modified=False,
        whole_raw_Owner_bytes_and_all_decoded_fields_recomputed=True,
        native_or_Torch_executed_by_readback=False, numerical_qualification_transferred=False)
