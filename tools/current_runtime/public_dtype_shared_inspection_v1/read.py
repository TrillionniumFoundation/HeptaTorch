#!/usr/bin/env python3
"""Read complete original shared artifacts without loading or executing retained code.

All ZIP/TAR members are authenticated before any selected data is evaluated.
Original numeric/process predicates use explicit archive I/O edits.
Historical mapped inode witnesses are never relabelled as current file inodes.
"""
import argparse
import ast
from decimal import Decimal
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import struct
import sys
import tarfile
import types
import zipfile

ROOT = Path(__file__).resolve().parents[3]
ARTIFACT = dict(id=16983143813, bytes=490825450,
    sha256="03db09154edbe56dd611385aaa3a47ddd012a1c6004e04cc0241678e402df157",
    run_id=49764759962, job_id=153308276847,
    head_sha="8b01ce8b77292266a364bd2d637f51e73a80d93c")
TAR_SHA = "4f64793265cf34a53dec2d15d2f13f3ab6b1fcfc4e26eb97566f3c3cc92a502f"
PREFIX = "runner-temp/hia-public-dtype-shared/"
PARENT_PREFIX = "runner-temp/hia-public-dtype-sysv/"
PINS = json.loads(r'''{"tests/public_dtype_sysv_v1/reference.py":"32dfe59f514d14982ba6b73a1d66edbfc2b8db86e5015b8f6d05aa26164712c5","tests/public_dtype_sysv_v1/elf.py":"0d15d5ec87d6274b008582cc6925fffb0bc88e4e4f797761319aec67796e787b","tests/public_dtype_sysv_v1/cases.py":"98ce32bc73e77c9e62b7ba3f8f0c2bb9e242ef4059834b8b25ffb209114fbc1f","tests/public_dtype_sysv_v1/readback.py":"fa3a54344c90cc0c90cb3d4662b4cf86ecdf8876bfd96855b47e9fd36aea4b55","tools/current_runtime/public_dtype_sysv_v1/build.py":"c439f8354c0c2f94f2b3d32d0f7d8590ca5047c5ee5806db47861840c8adf19f","tests/public_dtype_shared_linker_v1/elf.py":"c537c544a8e003edd3ee168b3ad6e3bcb1cfa90121107b83fcd5d8d4e6b35f0a","tests/public_dtype_shared_linker_v1/cases.py":"e5d2d99046a0b94095635e65032c2da373dbaa6b2d707fe7bb46032c47727d3d","tests/public_dtype_shared_linker_v1/readback.py":"b6dff93eee4379dce9e6f64a842c8c2fdd1ba689b623b703656ce3d65035e68f","tools/current_runtime/public_dtype_shared_linker_v1/build.py":"70c4d7bee0e94929f12dd55a6aedeb019ba9ca88fff4c2574b5a62b252fd2fbf","tools/current_runtime/public_dtype_shared_linker_v1/linker.hepta":"458b174010db1108cafcf7ec546c8ba8a7c30de2a81724246eb2ca4332ba5a11","tools/current_runtime/public_dtype_shared_linker_v1/source-contract.json":"9738691e7cf695171218cab1f1a617e1e097b12f6d228bfca43aa175dc88afe8","tools/current_runtime/public_dtype_rules_v1/exports.hepta":"d701a35c9f4c057ff81c6cd8a9c13f0609ef3f5766d436962a8d903290b3f919","tools/current_runtime/public_dtype_rules_v1/heptatorch_dtype.h":"5a2d4ce54b793612f57b7be911c07e6bfef4a7919c532b35e6330a347e23bbbe","tools/current_runtime/public_dtype_rules_v1/domain.json":"3de92979559283c0b6ff2add04ea89f61263137477c667ccd89ebeb38bcd76e1","tools/current_runtime/public_dtype_sysv_inspection_v1/read.py":"93b3ba7b3b7a63cc9e1658aeb4d228eb891b7250528577594cad7dcc00313408"}''')
HELPER_LEDGER = json.loads(r'''[{"name":"flat","source_path":"tests/public_dtype_shared_linker_v1/readback.py","whole_source":{"bytes":26927,"sha256":"b6dff93eee4379dce9e6f64a842c8c2fdd1ba689b623b703656ce3d65035e68f"},"original":{"bytes":3137,"sha256":"a89aeb9fb32956de41be9e12c8401e5f2b14e563fa6a0f3fb2d6a789fae8b4b0"},"receiving":{"bytes":3101,"sha256":"5bdda9ebf0a5d7b0102b47960708ddb081454ab0b3ec8f87afb5ae11e073b727"},"edits":[{"before":"directory,image = Path(directory).resolve(strict=True),Path(image).resolve(strict=True)","after":"directory,image = original_path(directory),original_path(image)"},{"before":"produced = Path(produced).resolve(strict=True)","after":"produced = original_path(produced)"}]},{"name":"owned","source_path":"tests/public_dtype_shared_linker_v1/readback.py","whole_source":{"bytes":26927,"sha256":"b6dff93eee4379dce9e6f64a842c8c2fdd1ba689b623b703656ce3d65035e68f"},"original":{"bytes":2856,"sha256":"5aacc2dc9e1438700e74f48e878dfef9cb921a23cffce9655f203667f411a5b2"},"receiving":{"bytes":2841,"sha256":"67674f3330a1151244b901ad3851946691f55dc4807c1245b90e1c41a76ad23f"},"edits":[{"before":"directory = Path(directory).resolve(strict=True)","after":"directory = original_path(directory)"},{"before":"inputs.read(Path(argv[0]))","after":"inputs.custody(argv[0])"}]},{"name":"cold","source_path":"tests/public_dtype_shared_linker_v1/readback.py","whole_source":{"bytes":26927,"sha256":"b6dff93eee4379dce9e6f64a842c8c2fdd1ba689b623b703656ce3d65035e68f"},"original":{"bytes":9681,"sha256":"8b5526aa8f5503eb6298bf84fec390f50deee68e3ee88790ede0057e3a9e1b9f"},"receiving":{"bytes":9706,"sha256":"ec1def6b6e1f9543474f439643479c954b7d92b91619a50524fcdf9d76a81858"},"edits":[{"before":"directory = Path(directory).resolve(strict=True)","after":"directory = original_path(directory)"},{"before":"parent = Path(expected[\"parent\"]).resolve(strict=True)","after":"parent = original_path(expected[\"parent\"])"},{"before":"argv = [sys.executable,\"-I\",\"-S\",\"-B\",","after":"argv = [inputs.json(process_directory / \"owner.json.request.json\")[\"command\"][0],\"-I\",\"-S\",\"-B\","},{"before":"host = Path(row[\"foreign_compiler\"]).resolve(strict=True)","after":"host = original_path(row[\"foreign_compiler\"])"},{"before":"inputs.read(host)","after":"inputs.custody(host)"}]},{"name":"verify_loader","source_path":"tests/public_dtype_shared_linker_v1/cases.py","whole_source":{"bytes":16670,"sha256":"e5d2d99046a0b94095635e65032c2da373dbaa6b2d707fe7bb46032c47727d3d"},"original":{"bytes":3157,"sha256":"cd7dafcdc06057f483a0df02851f49e4c7856db50870fa81b23e3f5ddfa45c72"},"receiving":{"bytes":3232,"sha256":"4d724625fa2167a792b7e43266a32b7f7990bce0d1fa097e68d8bf52621ea985"},"edits":[{"before":"directory,library = Path(directory).resolve(strict=True),Path(library).resolve(strict=True)","after":"directory,library = original_path(directory),original_path(library)"},{"before":"info = library.stat()","after":"original_mapping_identity = inputs.historical_mapping_identity(library)"},{"before":"row[\"inode\"] == info.st_ino\n                     and row[\"major\"] == os.major(info.st_dev)\n                     and row[\"minor\"] == os.minor(info.st_dev)","after":"row[\"inode\"] == original_mapping_identity[\"inode\"]\n                     and row[\"major\"] == original_mapping_identity[\"major\"]\n                     and row[\"minor\"] == original_mapping_identity[\"minor\"]"}]}]''')

ARCHIVE_LEDGER = json.loads(r'''{"source_path":"tools/current_runtime/public_dtype_sysv_inspection_v1/read.py","whole_source":{"bytes":17428,"sha256":"93b3ba7b3b7a63cc9e1658aeb4d228eb891b7250528577594cad7dcc00313408"},"original":{"bytes":6984,"sha256":"d1bb874358269a6d672901a1606f2e36134297c0748ed49e164c9a20260bdd66"},"receiving":{"bytes":7226,"sha256":"10798cc4291148b5c6c10db40350179c5c497c552f33845a2fdac7c6215e8d28"},"edits":[{"before":"len(rows) == 1372\n             and len({row[\"path\"] for row in rows}) == 1372, \"all1372 original manifest members\")","after":"len(rows) == 2179\n             and len({row[\"path\"] for row in rows}) == 2179, \"all2179 original manifest members\")\n        selected.update(row[\"path\"] for row in rows\n                        if row[\"path\"].startswith(PREFIX) and row[\"kind\"] == \"file\")"},{"before":"len(records) == 1372, \"whole original member population consumed exactly once\"","after":"len(records) == 2179, \"whole original member population consumed exactly once\""},{"before":"payload_bytes == 567375702","after":"payload_bytes == 717121609"},{"before":"for path, digest in PINS.items():\n        need(sha(retained[\"workspace/\" + path]) == digest","after":"for path, digest in PINS.items():\n        if path == \"tools/current_runtime/public_dtype_sysv_inspection_v1/read.py\":\n            continue\n        need(sha(retained[\"workspace/\" + path]) == digest"}]}''')


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def original_path(value):
    text = str(value)
    path = PurePosixPath(text)
    need(path.is_absolute() and str(path) == text and "\0" not in text
         and ".." not in path.parts, "exact original path without current physical lookup")
    return Path(text)


def load(path, name):
    raw = (ROOT / path).read_bytes()
    need(sha(raw) == PINS[path], "whole current pure reader: " + path)
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(ROOT / path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need((ROOT / path).read_bytes() == raw, "whole source unchanged during pure import")
    return value


def definition(raw, name):
    text = raw.decode("utf-8")
    tree = ast.parse(text)
    matches = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(matches) == 1, "one complete original function: " + name)
    node = matches[0]
    result = "\n".join(text.splitlines()[node.lineno-1:node.end_lineno]) + "\n"
    return result.encode()


def derive_helpers():
    bodies, proof = {}, []
    for row in HELPER_LEDGER:
        raw = (ROOT / row["source_path"]).read_bytes()
        need(identity(raw) == row["whole_source"] and sha(raw) == PINS[row["source_path"]],
             "entire fixed original pure predicate source")
        before = definition(raw, row["name"])
        need(identity(before) == row["original"], "complete original function identity")
        current = before
        for edit in row["edits"]:
            old, new = edit["before"].encode(), edit["after"].encode()
            need(current.count(old) == 1, "one explicit archive I/O edit")
            current = current.replace(old, new, 1)
        reverse = current
        for edit in reversed(row["edits"]):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(reverse.count(new) == 1, "one complete inverse archive edit")
            reverse = reverse.replace(new, old, 1)
        need(reverse == before and identity(current) == row["receiving"],
             "all complete original predicates recover from the receiving function")
        compile(current, row["source_path"], "exec", dont_inherit=True, optimize=0)
        bodies[row["name"]] = current
        proof.append(dict(name=row["name"], original=row["original"], receiving=row["receiving"],
            complete_inverse=True, edits=len(row["edits"])))
    need(len(proof) == 4 and sum(row["edits"] for row in proof) == 12,
         "four complete originals and all twelve archive-location/custody edits")
    return bodies, proof


def source_check():
    for path, digest in PINS.items():
        raw = (ROOT / path).read_bytes()
        need(sha(raw) == digest, "whole exact current pure input: " + path)
        if path.endswith(".py"):
            ast.parse(raw, filename=path)
            compile(raw, path, "exec", dont_inherit=True, optimize=0)
    bodies, helper_proofs = derive_helpers()
    old = (ROOT / ARCHIVE_LEDGER["source_path"]).read_bytes()
    need(identity(old) == ARCHIVE_LEDGER["whole_source"],
         "entire previously successful object-inspection reader")
    current = Path(__file__).read_bytes()
    start, end = b'    retained, records = {}, {}\n', b'    roots = manifest["source_roots"]\n'
    def whole_walk(raw):
        need(raw.count(start) == 1, "one complete archive-walk beginning")
        first = raw.index(start)
        need(raw[first:].count(end) == 1, "one complete archive-walk end")
        return raw[first:raw.index(end, first)]
    before, after = whole_walk(old), whole_walk(current)
    need(identity(before) == ARCHIVE_LEDGER["original"]
         and identity(after) == ARCHIVE_LEDGER["receiving"],
         "whole old and current archive predicates")
    derived = before
    for edit in ARCHIVE_LEDGER["edits"]:
        left, right = edit["before"].encode(), edit["after"].encode()
        need(derived.count(left) == 1, "one explicit archive population/selection edit")
        derived = derived.replace(left, right, 1)
    need(derived == after, "full archive walker reconstructed from complete original")
    for edit in reversed(ARCHIVE_LEDGER["edits"]):
        left, right = edit["before"].encode(), edit["after"].encode()
        need(derived.count(right) == 1, "one explicit whole archive inverse")
        derived = derived.replace(right, left, 1)
    need(derived == before, "every original ZIP/TAR/member/payload assertion retained")
    return bodies, dict(status="PASS_COMPLETE_ACTUAL_SHARED_INSPECTION_SOURCE",
        complete_inputs=len(PINS)+1, helper_inverses=helper_proofs,
        archive_walk_inverse=ARCHIVE_LEDGER, archive_walk_edits=4,
        original_numeric_and_resource_predicates_unchanged=True,
        historical_paths_not_current_files=True, native_or_Torch_executed=False)


class ArchiveInputs:
    def __init__(self, roots, records, retained, facts, shared_cases):
        self.roots, self.records, self.retained = roots, records, retained
        self.facts, self.cases = facts, shared_cases
        self.checked, self.external, self.mapping_identities = {}, {}, {}

    def member(self, value):
        path = str(original_path(value))
        matches = []
        for label, root in self.roots.items():
            prefix = root.rstrip("/") + "/"
            if path.startswith(prefix):
                name = label + "/" + path[len(prefix):]
                if name in self.records:
                    matches.append(name)
        need(len(matches) == 1, "one complete actual archived path without root ambiguity: " + path)
        return matches[0]

    def fact(self, value, expected=None):
        path = str(original_path(value))
        row = self.records[self.member(path)]
        need(row["kind"] == "file", "entire recorded ordinary input")
        fact = dict(bytes=row["size"], sha256=row["sha256"], mode=int(row["mode"], 8))
        if expected is not None:
            need(all(key in fact and fact[key] == item for key, item in expected.items()),
                 "every original source/stream field equals the whole archive")
        need(path not in self.checked or self.checked[path] == fact,
             "repeated complete archive input remains identical")
        self.checked[path] = fact
        return fact

    def read(self, value, expected=None):
        fact = self.fact(value, expected)
        name = self.member(value)
        need(name in self.retained, "entire required raw input selected: " + name)
        raw = self.retained[name]
        need(identity(raw) == {key: fact[key] for key in ("bytes", "sha256")},
             "every selected byte remains identical to the full TAR payload")
        return raw

    def json(self, value):
        return json.loads(self.read(value))

    def custody(self, value):
        path = str(original_path(value))
        need(path in self.facts, "whole original external/source custody input exists")
        fact = self.facts[path]
        if any(path.startswith(root.rstrip("/") + "/") for root in self.roots.values()):
            return self.fact(path, fact)
        need(set(fact) == {"bytes", "sha256", "mode"}
             and type(fact["bytes"]) is int and fact["bytes"] > 0
             and type(fact["mode"]) is int and 0 <= fact["mode"] <= 0o7777
             and type(fact["sha256"]) is str and len(fact["sha256"]) == 64,
             "complete historical external host identity; no current byte or inode claim")
        self.external[path] = fact
        return fact

    def historical_mapping_identity(self, value):
        library = original_path(value)
        identities = set()
        for extension in ("c", "cpp"):
            directory = library.parent / ("dynamic-" + extension) / "loader"
            for phase in range(2):
                rows = self.cases.maps(self.read(directory / ("maps-%d-loaded.txt" % phase)))
                selected = [row for row in rows if row["path"].startswith(str(library))]
                need(len(selected) == 3 and all(row["path"] == str(library)
                     and type(row["inode"]) is int and row["inode"] > 0 for row in selected),
                     "every exact original loaded-library mapping is retained")
                identities.update((row["inode"], row["major"], row["minor"]) for row in selected)
        need(len(identities) == 1, "four historical load phases share one original file witness")
        inode, major, minor = next(iter(identities))
        result = dict(inode=inode, major=major, minor=minor)
        self.mapping_identities[str(library)] = result
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated host pure archive reader")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh canonical diagnostic output")
    output.mkdir(parents=True)
    bodies, source_proof = source_check()
    helper_proofs = source_proof["helper_inverses"]
    transport = load("tests/public_dtype_sysv_v1/reference.py", "fixed_whole_archive_transport")
    elf = load("tests/public_dtype_shared_linker_v1/elf.py", "fixed_whole_shared_ELF_reader")
    old_elf = load("tests/public_dtype_sysv_v1/elf.py", "fixed_whole_scalar_object_reader")
    cases = load("tests/public_dtype_shared_linker_v1/cases.py", "fixed_whole_dynamic_call_reader")
    builder = load("tools/current_runtime/public_dtype_sysv_v1/build.py", "fixed_original_owner_reader")
    scalar_reader = load("tests/public_dtype_sysv_v1/readback.py", "fixed_original_actual_reference_mapping")
    # The full original download implementation is unchanged. Only its explicit
    # metadata parameter names this successful shared artifact.
    transport.ARTIFACT = dict(ARTIFACT)
    metadata = transport.download(output)
    zip_path = output / "artifact.zip"
    zip_fact = transport.file_identity(zip_path)
    need(zip_fact["bytes"] == ARTIFACT["bytes"] and zip_fact["sha256"] == ARTIFACT["sha256"],
         "entire successful native shared ZIP")
    selected = {PREFIX + "qualification.json", PREFIX + "application/report.json",
                "upstream/tools/hia_selfhost_process_owner.py"}
    for cold in ("cold-first", "cold-second"):
        for name in ("public-dtype.o", "seed/B3.image.bin", "seed/native-compiler",
                     "flat-compilation/native-filter-packer.image.bin"):
            selected.add(PARENT_PREFIX + cold + "/" + name)
    selected.update("workspace/" + path for path in PINS
                    if path != "tools/current_runtime/public_dtype_sysv_inspection_v1/read.py")
    retained, records = {}, {}
    payload_bytes = regular = directories = symlinks = hardlinks = 0
    with zipfile.ZipFile(zip_path) as bundle:
        infos = bundle.infolist()
        need(len(infos) == 3 and {item.filename for item in infos} ==
             {"native-evidence.tar", "manifest.json", "SHA256SUMS"}
             and all(not item.is_dir() and not (item.flag_bits & 1) for item in infos),
             "complete unique unencrypted ZIP triplet")
        with bundle.open("manifest.json") as stream:
            manifest_raw = transport.bounded(stream, 64 << 20)
        with bundle.open("SHA256SUMS") as stream:
            sums = transport.bounded(stream, 4096)
        manifest = json.loads(manifest_raw)
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only" and manifest["missing_inputs"] == []
             and manifest["archive"]["path"] == "native-evidence.tar"
             and manifest["archive"]["sha256"] == TAR_SHA
             and set(manifest["source_roots"]) == {"runner-temp", "workspace", "upstream"}
             and manifest["source_roots"]["upstream"] == manifest["source_roots"]["workspace"] + "/upstream",
             "exact original complete successful archive and source roots")
        for root in manifest["source_roots"].values():
            path = PurePosixPath(root)
            need(path.is_absolute() and str(path) == root and ".." not in path.parts,
                 "canonical recorded original root")
        need(sums == (TAR_SHA + "  native-evidence.tar\n" + sha(manifest_raw)
                      + "  manifest.json\n").encode("ascii")
             and bundle.getinfo("native-evidence.tar").file_size == manifest["archive"]["size"],
             "full original checksum list and ZIP/TAR extent")
        rows = manifest["members"]
        need(type(rows) is list and len(rows) == 2179
             and len({row["path"] for row in rows}) == 2179, "all2179 original manifest members")
        selected.update(row["path"] for row in rows
                        if row["path"].startswith(PREFIX) and row["kind"] == "file")
        with bundle.open("native-evidence.tar") as stream:
            full = transport.HashReader(stream)
            with tarfile.open(fileobj=full, mode="r|", encoding="utf-8", errors="surrogateescape") as tar:
                for index, member in enumerate(tar):
                    need(index < len(rows), "no extra original member")
                    row = rows[index]
                    name = transport.relative(member.name)
                    need(name.parts[0] in manifest["source_roots"] and len(name.parts) >= 2
                         and member.name == row["path"] and format(member.mode, "04o") == row["mode"]
                         and member.uid == row["uid"] and member.gid == row["gid"]
                         and member.uname == member.gname == ""
                         and int(Decimal(member.pax_headers["mtime"]) * Decimal(1000000000)) == row["mtime_ns"]
                         and set(member.pax_headers) <= {"mtime", "path", "linkpath"},
                         "complete original member order, path, mode, owner and nanosecond time")
                    common = {"path", "mode", "uid", "gid", "mtime_ns", "kind"}
                    if member.isdir():
                        need(row["kind"] == "directory" and member.size == 0 and set(row) == common,
                             "complete original directory")
                        directories += 1
                    elif member.issym():
                        need(row["kind"] == "symlink" and member.size == 0
                             and row["target"] == member.linkname
                             and row["target_sha256"] == sha(os.fsencode(member.linkname))
                             and set(row) == common | {"target", "target_sha256"}
                             and member.name not in selected,
                             "whole original symlink data; never followed or executed")
                        symlinks += 1
                    elif member.islnk():
                        target = str(transport.relative(member.linkname))
                        need(row["kind"] == "file" and member.size == 0
                             and row["hardlink_to"] == target and target in records
                             and records[target]["kind"] == "file"
                             and {key: row[key] for key in ("size", "sha256")} ==
                                 {key: records[target][key] for key in ("size", "sha256")}
                             and set(row) == common | {"size", "sha256", "hardlink_to"}
                             and member.name not in selected,
                             "whole original hardlink to preceding fully hashed payload")
                        hardlinks += 1
                    else:
                        need(member.isreg() and row["kind"] == "file"
                             and member.size == row["size"]
                             and set(row) == common | {"size", "sha256"},
                             "complete regular original payload")
                        payload = tar.extractfile(member)
                        need(payload is not None, "complete regular payload stream")
                        keep = member.name in selected
                        need(not keep or member.size <= 128 << 20, "bounded entire selected metadata/object")
                        state, size, chunks = hashlib.sha256(), 0, []
                        with payload:
                            for block in iter(lambda: payload.read(1 << 20), b""):
                                state.update(block)
                                size += len(block)
                                if keep:
                                    chunks.append(block)
                        need(size == row["size"] and state.hexdigest() == row["sha256"],
                             "all original regular bytes fully hashed from TAR")
                        regular += 1
                        payload_bytes += size
                        if keep:
                            retained[member.name] = b"".join(chunks)
                    records[member.name] = row
                need(len(records) == 2179, "whole original member population consumed exactly once")
            for _ in iter(lambda: full.read(1 << 20), b""):
                pass
            need(full.size == manifest["archive"]["size"] and full.digest.hexdigest() == TAR_SHA,
                 "whole TAR including final padding and ZIP CRC")
    need(payload_bytes == 717121609 and set(retained) == selected,
         "all original payload bytes and exact selected member population")
    need(transport.file_identity(zip_path) == zip_fact, "complete ZIP unchanged after readback")
    for path, digest in PINS.items():
        if path == "tools/current_runtime/public_dtype_sysv_inspection_v1/read.py":
            continue
        need(sha(retained["workspace/" + path]) == digest
             and retained["workspace/" + path] == (ROOT / path).read_bytes(),
             "entire current fixed reader equals actual archived source: " + path)
    roots = manifest["source_roots"]
    qualification = json.loads(retained[PREFIX + "qualification.json"])
    producer = json.loads(retained[PREFIX + "application/report.json"])
    counts = dict(original_static_actual_calls=26912, actual_shared_scalar_calls=53824,
        actual_dlopen_calls=8, actual_dlclose_calls=8, actual_dlsym_export_calls=16,
        actual_missing_symbol_refusals=8, cold_builds=2, valid_calls_per_phase=4418,
        invalid_raw_calls_per_phase=2310, bounded_linker_flat_calls=98,
        native_compile_and_pack_flat_calls=4, total_new_flat_native_calls=102,
        invalid_object_controls=82, no_space_controls=12, exact_capacity_controls=2,
        standalone_invalid_controls=2)
    need(qualification["schema"] == "heptatorch.public-dtype.bounded-shared.qualification.v1"
         and qualification["status"] == "PASS_COMPLETE_NATIVE_HIA_SHARED_TWO_COLD_C_CPP_DLOPEN_AND_ACTUAL30186"
         and producer["schema"] == "heptatorch.public-dtype.native-shared-build.v1"
         and producer["status"] == "PASS_COMPLETE_PUBLIC_DTYPE_SHARED_BUILD_AND_ACTUAL_CALLS"
         and all(type(value[key]) is int and value[key] == number
                 for value in (qualification, producer) for key, number in counts.items()),
         "complete recorded final/producer scopes and all exact original populations")
    for value in (qualification, producer):
        need(value["production_shared_bytes_generated_by_native_HIA_only"] is True
             and value["production_shared_host_linker_used"] is False
             and value["production_shared_host_ELF_writer_used"] is False
             and value["original_B0_Python_GNU_ld_dependency_retained"] is True
             and value["public_Python_API_qualified"] is False
             and value["CPython_frontend_qualified"] is False
             and value["all_complete_inputs_unchanged"] is True
             and value["foreign_languages"] == ["C11", "C++17"],
             "entire original production and hosted-boundary assertions remain explicit")
    need(qualification["pure_HIA_bounded_ET_DYN_linker_qualified"] is True
         and qualification["general_dynamic_linker_qualified"] is False
         and qualification["external_imports_relocations_TLS_GOT_PLT_supported"] is False
         and qualification["registry_changed"] is False
         and qualification["pure_reader_native_executed"] is False
         and qualification["actual_valid_calls"] == 35344
         and qualification["actual_invalid_raw_calls"] == 18480
         and qualification["native_children_new_flat"] == 102
         and qualification["native_owned_stage_invocations"] == 14,
         "full original qualified finite domain and exact original raw acceptance")
    need(canonical(qualification["source_preflight"]) == canonical(producer["source_preflight"])
         and qualification["source_preflight"]["status"] == "PASS_COMPLETE_PUBLIC_DTYPE_SHARED_SOURCE_ONLY",
         "complete unchanged current/ancestor source evidence joins both original reports")
    all_facts = {}
    for value in (producer, qualification):
        for path, fact in value["inputs"].items():
            need(set(fact) == {"bytes", "sha256", "mode"}
                 and type(fact["bytes"]) is int and fact["bytes"] >= 0
                 and type(fact["mode"]) is int and 0 <= fact["mode"] <= 0o7777
                 and type(fact["sha256"]) is str and len(fact["sha256"]) == 64
                 and all(char in "0123456789abcdef" for char in fact["sha256"]),
                 "complete original input identity fields")
            need(path not in all_facts or all_facts[path] == fact,
                 "complete original producer/final input identities agree")
            all_facts[path] = fact
    case_namespace = dict(cases.__dict__)
    case_namespace["original_path"] = original_path
    exec(compile(bodies["verify_loader"], str(ROOT / "tests/public_dtype_shared_linker_v1/cases.py"),
                 "exec", dont_inherit=True, optimize=0), case_namespace)
    cases = types.SimpleNamespace(**case_namespace)
    inputs = ArchiveInputs(roots, records, retained, all_facts, cases)
    for path in all_facts:
        inputs.custody(path)
    application = original_path(roots["runner-temp"]) / "hia-public-dtype-shared/application"
    expected_files = sorted(name[len(PREFIX + "application/"):] for name, row in records.items()
        if name.startswith(PREFIX + "application/") and row["kind"] == "file"
        and name != PREFIX + "application/report.json" and not name.endswith(".tmp"))
    need(expected_files == producer["complete_retained_artifact_paths"],
         "every complete original shared application file is present in the whole archive")
    helpers = dict(globals(), ROOT=original_path(roots["workspace"]),
                   same=lambda left, right: canonical(left) == canonical(right))
    for name in ("flat", "owned", "cold"):
        exec(compile(bodies[name], str(ROOT / "tests/public_dtype_shared_linker_v1/readback.py"),
                     "exec", dont_inherit=True, optimize=0), helpers)
    upstream = original_path(roots["upstream"])
    source = retained["workspace/tools/current_runtime/public_dtype_shared_linker_v1/linker.hepta"]
    need(len(producer["cold"]) == 2, "both complete original native shared builds")
    actual = []
    for name, row, parent_name in zip(("first", "second"), producer["cold"], ("cold-first", "cold-second")):
        need(row["directory"] == str(application / name)
             and row["parent"] == roots["runner-temp"] + "/hia-public-dtype-sysv/" + parent_name,
             "entire original shared and scalar application location joins")
        actual.append(helpers["cold"](application / name, row, inputs, builder,
                                      cases, elf, old_elf, upstream, source))
    need(all(canonical(actual[0][key]) == canonical(actual[1][key]) for key in
             ("library", "library_sha256", "object_sha256", "linker_sha256", "filter_sha256",
              "phases", "caller_source_inverse"))
         and canonical(qualification["actual_cold_libraries"]) ==
             canonical([{key: value[key] for key in
                ("library", "library_sha256", "object_sha256", "linker_sha256", "filter_sha256")}
                for value in actual]),
         "full original final report and independent cold raw-byte inspection agree exactly")
    primary_raw = None
    parent_reports = []
    for phase in ("before", "after"):
        item = producer["parent_" + phase]
        expected_path = application / ("parent-" + phase + ".json")
        need(item["report"] == str(expected_path), "original complete parent report location")
        parent_reports.append(inputs.json(expected_path))
    parent_reports.append(qualification["whole_original_parent_final"])
    for parent_report in parent_reports:
        need(parent_report["status"] == "PASS_COMPLETE_PUBLIC_DTYPE_SYSV_TWO_COLD_C_CPP_AND_ACTUAL30186_REFERENCE"
             and parent_report["actual_raw_calls"] == 26912
             and parent_report["actual_reference_primary_pairs"] == 4418
             and parent_report["actual_reference_all_pair_forms"] == 29768
             and parent_report["parser_dispatch_observations_retained"] == 418
             and parent_report["original_plain_mode_restoration_calls"] == 60372
             and parent_report["valid_expectations_from_actual_records_only"] is True
             and parent_report["original_private_and_full_process_predicates_retained"] is True
             and parent_report["all_complete_inputs_unchanged"] is True,
             "all three whole historical parent/private/reference gates and full populations")
        data = inputs.read(parent_report["actual_primary_records"],
                           parent_report["actual_primary_records_identity"])
        need(primary_raw is None or primary_raw == data,
             "every complete original primary Torch record is unchanged across all phases")
        primary_raw = data
    domain = json.loads(retained["workspace/tools/current_runtime/public_dtype_rules_v1/domain.json"])
    primary_records = json.loads(primary_raw)
    expected = {}
    for row in primary_records:
        observed = row["complete_actual_row"]
        recipe = observed["recipe"]
        key = tuple(row["request"])
        need(set(row) == {"actual_index", "request", "packed", "complete_actual_row"}
             and len(key) == 3 and key not in expected
             and key == (("can_cast", "promote_types").index(recipe["function"]),
                         recipe["left_id"], recipe["right_id"])
             and row["actual_index"] == recipe["index"] and recipe["kind"] == "pair"
             and recipe["form"] == "positional"
             and recipe["left"] == "dtype:" + domain["types"][key[1]]["primary"]
             and recipe["right"] == "dtype:" + domain["types"][key[2]]["primary"]
             and observed["actual_torch_executed"] is True and observed["native_executed"] is False
             and observed["dispatch_events"] == []
             and observed["plain_before"] == observed["plain_after"]
             and row["packed"] == scalar_reader.public_word(recipe, observed["outcome"], domain),
             "every complete actual primary row and original pure C-error mapping")
        expected[key] = row["packed"]
    need(len(primary_records) == len(expected) == 4418
         and set(expected) == {(api, a, b) for api in range(2) for a in range(47) for b in range(47)},
         "all original actual primary pairs, not a generated numeric table")
    valid = invalid = 0
    for value in actual:
        for language in value["phases"]:
            for phase in language:
                for row in phase:
                    key = (row["function"], row["left"], row["right"])
                    if row["left"] < 47 and row["right"] < 47:
                        need(row["packed"] == expected[key], "entire original actual reference/native value")
                        valid += 1
                    else:
                        need(row["packed"] == 1 << 32, "exact original raw invalid-ID C contract")
                        invalid += 1
    need((valid, invalid) == (35344, 18480), "all53824 complete actual native scalar records")
    kept = {}
    for name, raw in retained.items():
        path = output / "selected" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(raw)
        path.chmod(0o600)
        need(path.read_bytes() == raw, "complete selected original bytes retained as non-executed data")
        kept[name] = dict(path=str(path), **identity(raw), original_mode=records[name]["mode"],
                          extracted_data_mode="0600")
    libraries = []
    for name, value in zip(("first", "second"), actual):
        member = PREFIX + "application/" + name + "/libheptatorch_dtype.so"
        raw = retained[member]
        libraries.append(dict(cold=name, original_member=member, bytes=len(raw),
            sha256=sha(raw), original_mode=records[member]["mode"], full_elf=value["library"],
            original_object_sha256=value["object_sha256"], linker_sha256=value["linker_sha256"],
            filter_sha256=value["filter_sha256"], entire_library_hex=raw.hex()))
    need(libraries[0]["entire_library_hex"] == libraries[1]["entire_library_hex"],
         "both complete original shared-library byte payloads are identical")
    (output / "actual-primary-records.json").write_bytes(primary_raw)
    need("torch" not in sys.modules
         and all(sha((ROOT / path).read_bytes()) == value for path, value in PINS.items()),
         "no native/Torch execution and every complete current pure source unchanged")
    result = dict(schema="heptatorch.public-dtype.actual-shared-archive-readback.v1",
        status="PASS_COMPLETE_ACTUAL_SHARED_LIBRARIES_RAW_CALLS_AND_ORIGINAL_RECEIPTS",
        artifact=metadata, whole_zip=zip_fact, whole_tar=manifest["archive"],
        whole_manifest_sha256=sha(manifest_raw), full_members=2179,
        full_payload_bytes=payload_bytes, regular=regular, directories=directories,
        symlinks=symlinks, hardlinks=hardlinks, actual_cold_libraries=libraries,
        full_original_producer_report=kept[PREFIX + "application/report.json"],
        full_original_qualification=kept[PREFIX + "qualification.json"],
        full_original_qualification_fields=qualification,
        all_original_population_counts=counts, actual_valid_calls=valid,
        actual_invalid_raw_calls=invalid, actual_owned_stage_invocations=14,
        original_predicate_receiving_inverses=helper_proofs, source_preflight=source_proof,
        complete_selected_payloads=kept, complete_archived_input_identities=inputs.checked,
        original_external_host_identity_records=inputs.external,
        external_host_bytes_rehashed_or_reexecuted=False,
        historical_mapping_identities=inputs.mapping_identities,
        historical_mapping_inodes_not_relabelled_as_current=True,
        original_live_inode_assertion_retained_in_exact_original_source=True,
        original_live_inode_assertion_already_executed_in_original_successful_gate=True,
        historical_live_inode_not_recreated_by_this_reader=True,
        native_or_Torch_reexecuted=False, retained_code_executed=False,
        current_fixed_pure_predicates_only=True,
        actual_shared_library_bytes_recovered=True,
        no_source_model_bytes_or_expected_library_hash_used=True,
        public_Python_API_qualified=False, CPython_frontend_qualified=False,
        general_dynamic_linker_qualified=False, registry_changed=False)
    (output / "report.json").write_text(canonical(result) + "\n")
    print(canonical(result), flush=True)


if __name__ == "__main__":
    main()
