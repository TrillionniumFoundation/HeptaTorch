"""Pure byte-level inverse helpers for the fixed joint source review."""
import copy
import hashlib


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def envelope(raw, parsed):
    """Keep the full original header/import block and every complete body."""
    bodies = list(parsed["definitions"].values())
    joined = b"".join(bodies)
    assert raw.endswith(joined)
    prefix = raw[:len(raw) - len(joined)]
    assert prefix + joined == raw
    return prefix, list(parsed["definitions"])


def source_inverse(B, runtime, old_runtime, units, old_units,
                   expected_changed, expected_added, expected_moves):
    parsed = B.parse_source(runtime)
    old = B.parse_source(old_runtime)
    defs = parsed["definitions"]
    olddefs = old["definitions"]
    assert len(olddefs) == 3829 and len(defs) == 3841
    assert olddefs.keys() <= defs.keys()
    changed = [name for name in olddefs if defs[name] != olddefs[name]]
    added = [name for name in defs if name not in olddefs]
    assert len(changed) == 29 and set(changed) == set(expected_changed)
    assert len(added) == 12 and set(added) == set(expected_added)
    assert len(set(expected_changed)) == len(expected_changed)
    assert len(set(expected_added)) == len(expected_added)
    assert [name for name in defs if name in olddefs] == list(olddefs)
    for name in olddefs:
        assert parsed["signatures"][name] == old["signatures"][name], name
    prefix, order = envelope(runtime, parsed)
    oldprefix, oldorder = envelope(old_runtime, old)
    assert prefix == oldprefix
    restored = dict(defs)
    for name in changed:
        restored[name] = olddefs[name]
    for name in added:
        del restored[name]
    assert set(restored) == set(olddefs)
    assert oldprefix + b"".join(restored[n] for n in oldorder) == old_runtime
    forward = dict(restored)
    for name in changed + added:
        forward[name] = defs[name]
    assert prefix + b"".join(forward[n] for n in order) == runtime
    oldowners, owners = {}, {}
    for records, table in ((old_units, oldowners), (units, owners)):
        for entry, raw, unit in records:
            if entry["name"] in B.SUPPORT:
                continue
            for name in unit["definitions"]:
                assert name not in table
                table[name] = entry["name"]
    assert set(oldowners) == set(olddefs) and set(owners) == set(defs)
    actual_moves = sorted((name, oldowners[name], owners[name])
                          for name in olddefs if oldowners[name] != owners[name])
    assert actual_moves == sorted(tuple(row) for row in expected_moves)
    assert len(actual_moves) == 6
    rows = []
    assert len(units) == len(old_units) == 31
    for (entry, raw, unit), (oe, oldraw, oldunit) in zip(units, old_units):
        assert entry["name"] == oe["name"] and entry["path"] == oe["path"]
        name = entry["name"]
        if name in B.SUPPORT:
            assert raw == oldraw and entry == oe
            rows.append({"unit": name, "before": pin(oldraw), "after": pin(raw),
                         "support_identity_inverse": True})
            continue
        currentprefix, currentorder = envelope(raw, unit)
        previousprefix, previousorder = envelope(oldraw, oldunit)
        assert set(currentorder) == {n for n, owner in owners.items() if owner == name}
        assert set(previousorder) == {n for n, owner in oldowners.items() if owner == name}
        inverse = previousprefix + b"".join(restored[n] for n in previousorder)
        rebuilt = currentprefix + b"".join(forward[n] for n in currentorder)
        assert inverse == oldraw and rebuilt == raw
        # All full import declarations and order are part of the reversible prefix.
        assert B.parse_source(inverse, unit=True) == oldunit
        assert B.parse_source(rebuilt, unit=True) == unit
        rows.append({"unit": name, "before": pin(oldraw), "after": pin(raw),
                     "before_prefix": pin(previousprefix), "after_prefix": pin(currentprefix),
                     "before_order": previousorder, "after_order": currentorder,
                     "imports_before": sorted(oldunit["imports"]),
                     "imports_after": sorted(unit["imports"]),
                     "whole_inverse": True, "whole_forward": True})
    return {"changed": changed, "added": added, "moves": actual_moves,
            "unchanged_functions": len(olddefs) - len(changed), "rows": rows,
            "old_definitions": olddefs, "definitions": defs,
            "old_owners": oldowners, "owners": owners}


def manifest_inverse(B, manifest, old_manifest, raw, old_raw, units, old_units):
    assert B.json_bytes(manifest) == raw and B.json_bytes(old_manifest) == old_raw
    assert set(manifest) == set(old_manifest)
    assert manifest["schema"] == old_manifest["schema"]
    reverse = copy.deepcopy(manifest)
    reverse["name"] = old_manifest["name"]
    reverse["runtime"] = old_manifest["runtime"]
    forward = copy.deepcopy(old_manifest)
    forward["name"] = manifest["name"]
    forward["runtime"] = manifest["runtime"]
    for i, ((entry, body, _), (oe, oldbody, _)) in enumerate(zip(units, old_units)):
        assert {k: v for k, v in entry.items() if k != "sha256"} == {
            k: v for k, v in oe.items() if k != "sha256"}
        assert entry["sha256"] == pin(body)["sha256"]
        assert oe["sha256"] == pin(oldbody)["sha256"]
        reverse["units"][i]["sha256"] = oe["sha256"]
        forward["units"][i]["sha256"] = entry["sha256"]
    assert B.json_bytes(reverse) == old_raw and B.json_bytes(forward) == raw



"""Read existing cold products only; never launch a compiler or tensor image."""
import hashlib
import stat
import struct
import types


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def products(B, I, read, source, native, toolchain, build_raw, build,
             runtime, manifest_raw, manifest, units, old_units, limits, expected_image):
    records = build["units"]
    processes = build["processes"]
    assert len(units) == len(old_units) == len(records) == 31
    assert len(processes) == 32 and build["units_planned"] == 31 <= limits["objects"]
    assert read(native / "runtime.hepta") == runtime
    assert read(native / "manifest.json") == manifest_raw
    product_rows = {"build.json": pin(build_raw), "manifest.json": pin(manifest_raw),
                    "runtime.hepta": pin(runtime)}
    objects, views, rows = [], [], []
    total_calls = old_total_calls = 0
    for (entry, raw, parsed), (oldentry, oldraw, oldparsed), record, proc in zip(units, old_units, records, processes):
        name = entry["name"]
        assert name == oldentry["name"] == record["name"] == proc["name"]
        assert entry["path"] == oldentry["path"]
        assert raw == read(native / (name + ".hepta"))
        assert pin(raw)["sha256"] == entry["sha256"] == record["source_sha256"] == proc["input_sha256"]
        assert len(raw) == proc["input_bytes"] <= limits["source_bytes"]
        obj = read(native / (name + ".o"))
        assert pin(obj)["sha256"] == record["object_sha256"] == proc["stdout_sha256"]
        assert len(obj) == record["object_bytes"] == proc["stdout_bytes"] <= limits["object_bytes"]
        if "expected_object_sha256" in entry:
            assert pin(obj)["sha256"] == entry["expected_object_sha256"]
        assert obj[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<HH", obj, 16) == (1, 62)
        err = read(native / (name + ".stderr"))
        assert err == b"" and proc["stderr_bytes"] == record["compiler_stderr_bytes"] == 0
        assert proc["stderr_sha256"] == pin(err)["sha256"]
        assert proc["started"] and proc["exit_code"] == record["compiler_exit"] == 0
        assert proc["stdout_EOF"] and proc["stderr_EOF"]
        for key in ("functions", "blocks", "instructions"):
            assert record[key] == parsed[key], (name, key)
        view = I.inspect(raw, obj)
        assert view["function_count"] == len(parsed["signatures"]) <= limits["functions"]
        views.append(view)
        offset = struct.unpack_from("<Q", obj, 40)[0]
        count = struct.unpack_from("<H", obj, 60)[0]
        assert struct.unpack_from("<H", obj, 58)[0] == 64 and offset + count * 64 <= len(obj)
        sections = [struct.unpack_from("<IIQQQQIIQQ", obj, offset + 64 * i) for i in range(count)]
        reloc = [section for section in sections if section[1] == 4]
        assert len(reloc) == 1 and reloc[0][9] == 24 and reloc[0][5] % 24 == 0
        assert reloc[0][4] + reloc[0][5] <= len(obj)
        calls = sum(target.decode() not in parsed["definitions"] for target in B.CALL.findall(raw))
        oldcalls = sum(target.decode() not in oldparsed["definitions"] for target in B.CALL.findall(oldraw))
        assert reloc[0][5] // 24 == calls, (name, calls, reloc[0][5] // 24)
        total_calls += calls
        old_total_calls += oldcalls
        objects.append(obj)
        product_rows[name + ".hepta"] = pin(raw)
        product_rows[name + ".o"] = pin(obj)
        rows.append({"unit": name, "source": pin(raw), "object": pin(obj),
                     "signatures": len(parsed["signatures"]), "imports": len(parsed["imports"]),
                     "definitions": len(parsed["definitions"]), "blocks": parsed["blocks"],
                     "instructions": parsed["instructions"], "external_calls": calls,
                     "old_external_calls": oldcalls, "actual_relocations": calls})
    assert total_calls == 32734 <= 32768
    assert old_total_calls == 32504
    stack = I.longest(views)
    assert {k: v for k, v in stack.items() if k != "per_function_path_bytes"} == build["stack"]
    assert stack["maximum_path_bytes"] <= limits["stack_path_bytes"]
    assert stack["required_stack_bytes"] <= limits["stack_bytes"]
    assert stack["reserved_helper_and_startup_bytes"] == limits["stack_reserve_bytes"]
    link = b"HIACGS01" + struct.pack("<3Q", 31, 4, 0) + b"step"
    link += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
    assert link == read(native / "link.request.bin") and len(link) <= limits["link_bytes"]
    proc = processes[-1]
    assert proc["name"] == "link"
    assert pin(link) == {"bytes": proc["input_bytes"], "sha256": proc["input_sha256"]}
    image = read(native / "heptatorch", expected_image)
    assert len(image) <= limits["image_bytes"]
    assert image[:6] == b"\x7fELF\x02\x01" and struct.unpack_from("<HH", image, 16) == (2, 62)
    assert stat.S_IMODE((native / "heptatorch").stat().st_mode) == 0o500
    assert pin(image) == {"bytes": proc["stdout_bytes"], "sha256": proc["stdout_sha256"]}
    assert build["native_bytes"] == len(image) and build["native_sha256"] == pin(image)["sha256"]
    assert proc["started"] and proc["exit_code"] == build["link_exit"] == 0
    assert proc["stdout_EOF"] and proc["stderr_EOF"]
    err = read(native / "link.stderr")
    assert err == b"" and proc["stderr_bytes"] == 0 and proc["stderr_sha256"] == pin(err)["sha256"]
    product_rows["heptatorch"] = pin(image)
    assert len(product_rows) == 66
    for name, expected, key in (("stack-module-compiler", B.COMPILER, "compiler_sha256"),
                                ("stack-linker-session", B.LINKER, "linker_sha256")):
        raw = read(toolchain / name, expected)
        assert raw == read(native / "toolchain" / name, expected)
        assert build[key] == expected
        assert stat.S_IMODE((native / "toolchain" / name).stat().st_mode) == 0o500
    return {"product_rows": product_rows, "units": rows, "stack": stack,
            "external_calls": total_calls, "baseline_external_calls": old_total_calls,
            "link_request": pin(link), "image": pin(image)}


"""Verify the frozen joint source and existing cold products. Never run compiler/native/Torch."""
import argparse, copy, gzip, hashlib, io, json, os, re, stat, struct, sys, tarfile, time, types
from pathlib import Path, PurePosixPath
FUSION=Path('/var/tmp/HeptaTorch-root-env6-axis-copy-mse-fusion-v1')
BASIS=Path('/var/tmp/HeptaTorch-root-env6-loadstate286-v1/primary-entry-v1/replay/basis/candidate')
LIMITS={'source_bytes':1048576,'object_bytes':1048576,'functions':256,'blocks':2560,'blocks_per_function':256,'instructions':8192,'parameters':16,'results':3,'objects':64,'link_bytes':33554432,'image_bytes':16777216,'stack_path_bytes':8384512,'stack_bytes':8388608,'stack_reserve_bytes':4096}
PINS={
 'runtime':(12460427,'dc379c65973cf7fde23fe33eca12188b421a162d879feea4b53bbe3349473aad'),
 'basis_runtime':(12347960,'6120f4f22f1cf22a50db53d165390e4193597d3645408caf6bfcdf6dc7672066'),
 'manifest':(6457,'d27d390a8827dad664245e127db1f5c8ed99f49891f29f601283589e3a37b800'),
 'basis_manifest':(6419,'897a07f5d0e4e5ce80ce5e311f3f3658cb992a8b0e464464b406d746b5b6a24d'),
 'image':(14381056,'b411c04f153e2f2662ac1bd0ba35cbfc6e76ef6841b5df5be01c65ea9c92f385'),
 'build':(49648,'d046c48300ffc64ec940768bb73e1e48d16716537b7d98f0f8a451767076ff40'),
 'builder':(18797,'7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'),
 'inspector':(4962,'71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'),
 'fusion_request':(14508,'8559148ada345c5ddec08d8434364e3d42d7916b69eda4dcd9ea4141022d3a65'),
 'composition':(2860,'1bedffde43d187d24b8396a17c4e3521507b8912328b38bd22d077e319a98007'),
 'cold_request':(1430,'fbe7890a9eea44b1287afb043d77adfaa9fe7245c7d0d23da9bbc81f6b2832ae'),
 'cold_terminal':(894,'c843f02d17a4f52df9d493a2373fa31458c9cbe0a91f665ecff02fd189f12aed'),
 'source_report':(21474,'df4628fe230aac4abebdb4d0e224c925a0c034f0261f8d9cbbb98c1d2b272285')}
PHYSICAL_FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')

def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def physical(path):
    s=path.lstat();assert stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink==1,str(path)
    return [getattr(s,k) for k in PHYSICAL_FIELDS]
def save(path,obj):
    raw=(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
    with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
def deny_execution(event,args):
    if event in {'subprocess.Popen','os.system','os.posix_spawn','os.exec','os.fork','os.forkpty','pty.spawn'}:raise RuntimeError('read-only joint checker cannot execute: '+event)
    if event=='import' and args and str(args[0]).split('.')[0]=='torch':raise RuntimeError('read-only checker cannot import Torch')

# Explicit restored-identity adapter. Historical source and product gates stay fixed.
HISTORICAL_CHECKER = FUSION/'scan-verify-joint-products-v2.py'
HISTORICAL_CHECKER_PIN = (28264, '6560ae986851e9691973329b1f2fde7a783056221d745ed26ad89e9a8b21ee00')
HISTORICAL_INPUTS_SOURCE = FUSION/'scan-independent-products-v2/inputs.json'
HISTORICAL_INPUTS_PIN = (88643, '295036d11969d6c7ac4705ad345d49229b530303f91da9c60f73647ac119e804')
MANIFEST_PHYSICAL_FIELDS = PHYSICAL_FIELDS + ('st_uid', 'st_gid')

class PortableIdentity:
    def __init__(self, manifest_path, historical_inputs_path, fusion, basis):
        self.aux = {}; self.used = {}; self.by_source = {}; self.by_current = {}
        self.control_paths = []
        self.manifest_path = Path(manifest_path).resolve(strict=True)
        raw = self.read_aux(self.manifest_path, 'identity_manifest')
        self.manifest_pin = pin(raw)
        value = json.loads(raw, object_pairs_hook=self.unique_object)
        assert isinstance(value, dict) and isinstance(value.get('files'), list)
        assert isinstance(value.get('restore_root'), str)
        self.restore_root = Path(value['restore_root']).resolve(strict=True)
        assert self.restore_root.is_dir()
        assert fusion.is_relative_to(self.restore_root) and basis.is_relative_to(self.restore_root)
        assert fusion != basis and not fusion.is_relative_to(basis) and not basis.is_relative_to(fusion)
        self.root_mapping = ((FUSION, fusion), (BASIS, basis))
        for row in value['files']:
            assert isinstance(row, dict)
            assert all(k in row for k in ('source', 'path', 'bytes', 'sha256', 'mode', 'physical'))
            src = row['source']; rel = row['path']
            assert isinstance(src, str) and '\\' not in src
            assert Path(src).is_absolute() and str(Path(src)) == src and '..' not in Path(src).parts
            assert isinstance(rel, str) and rel and '\\' not in rel
            q = PurePosixPath(rel)
            assert q.parts and not q.is_absolute() and str(q) == rel and '..' not in q.parts and '.' not in q.parts
            assert type(row['bytes']) is int and row['bytes'] >= 0
            assert isinstance(row['sha256'], str) and re.fullmatch('[0-9a-f]{64}', row['sha256'])
            assert type(row['mode']) is int and 0 <= row['mode'] <= 0o7777
            ph = row['physical']
            assert isinstance(ph, dict) and set(ph) == set(MANIFEST_PHYSICAL_FIELDS)
            assert all(type(ph[k]) is str and str(int(ph[k])) == ph[k] and int(ph[k]) >= 0 for k in ph)
            assert stat.S_ISREG(int(ph['st_mode'])) and int(ph['st_nlink']) >= 1
            assert stat.S_IMODE(int(ph['st_mode'])) == row['mode'] and int(ph['st_size']) == row['bytes']
            current = self.restore_root / rel
            assert current.is_relative_to(self.restore_root)
            assert src not in self.by_source and str(current) not in self.by_current
            self.by_source[src] = (current, row)
            self.by_current[str(current)] = (current, row)
        historical_inputs_path = Path(historical_inputs_path).resolve(strict=True)
        oldraw = self.read_aux(historical_inputs_path, 'pinned_historical_224_input_ledger')
        assert (len(oldraw), pin(oldraw)['sha256']) == HISTORICAL_INPUTS_PIN
        old_inputs = json.loads(oldraw, object_pairs_hook=self.unique_object)
        assert isinstance(old_inputs, list) and len(old_inputs) == 224
        self.expected = {}
        scope_counts = {str(FUSION): 0, str(BASIS): 0}
        for previous in old_inputs:
            assert set(previous) == {'path', 'bytes', 'sha256', 'mode', 'physical'}
            assert previous['path'] not in self.expected
            current, row = self.entry(previous['path'])
            assert row['source'] == previous['path']
            assert {k: row[k] for k in ('bytes', 'sha256', 'mode')} == {
                k: previous[k] for k in ('bytes', 'sha256', 'mode')}
            assert self.historical_physical(previous['path']) == previous['physical']
            assert int(row['physical']['st_nlink']) == 1
            old = Path(row['source'])
            matches = [(oldroot, newroot) for oldroot, newroot in self.root_mapping if old.is_relative_to(oldroot)]
            assert len(matches) == 1
            oldroot, newroot = matches[0]
            assert current == newroot / old.relative_to(oldroot)
            assert current.resolve(strict=True) == current
            scope_counts[str(oldroot)] += 1
            self.expected[previous['path']] = previous
        assert scope_counts == {str(FUSION): 189, str(BASIS): 35}
        assert str(HISTORICAL_CHECKER) in self.expected

    @staticmethod
    def unique_object(pairs):
        result = {}
        for k, v in pairs:
            assert k not in result, ('duplicate JSON member', k)
            result[k] = v
        return result

    @staticmethod
    def full_physical(path):
        physical(path)  # Original regular-file/no-symlink/nlink==1 gate.
        s = path.lstat()
        return {k: str(getattr(s, k)) for k in MANIFEST_PHYSICAL_FIELDS}

    def read_aux(self, path, role):
        path = Path(path); before = self.full_physical(path); raw = path.read_bytes()
        assert self.full_physical(path) == before
        row = {'path': str(path), 'role': role, **pin(raw),
               'mode': stat.S_IMODE(int(before['st_mode'])), 'physical': before}
        assert str(path) not in self.aux or self.aux[str(path)] == row
        self.aux[str(path)] = row
        return raw

    def entry(self, path):
        text = str(Path(path))
        if text in self.by_source:
            return self.by_source[text]
        assert text in self.by_current, ('path absent from explicit identity manifest', text)
        return self.by_current[text]

    def current_path(self, path):
        current, row = self.entry(path)
        assert row['source'] in self.expected
        assert current.resolve(strict=True) == current
        return current

    def historical_path(self, path):
        return self.entry(path)[1]['source']

    def historical_physical(self, path):
        row = self.entry(path)[1]
        return [int(row['physical'][k]) for k in PHYSICAL_FIELDS]

    def map_tree(self, original):
        original = Path(original)
        matches = [(old, new) for old, new in self.root_mapping if original.is_relative_to(old)]
        assert len(matches) == 1, ('directory outside explicit roots', str(original))
        old, new = matches[0]
        current = new / original.relative_to(old)
        assert current.resolve(strict=True) == current
        return current

    def record_cold_paths(self, request, candidate, source, toolchain, native, builder):
        current_cwd = self.map_tree(request['cwd'])
        assert current_cwd == candidate
        argv = request['argv']; mapped = list(argv)
        expected = {4: builder, 6: source/'manifest.json', 8: source,
                    10: toolchain/'stack-module-compiler', 12: toolchain/'stack-linker-session', 14: native}
        for index, path in expected.items():
            current = self.map_tree(argv[index])
            assert current == path
            if index in (4, 6, 10, 12):
                assert current == self.current_path(argv[index])
            else:
                assert current.is_dir()
            mapped[index] = str(current)
        self.control_paths.append({'role': 'original_cold_command_record',
                                   'historical_cwd': request['cwd'], 'mapped_cwd': str(current_cwd),
                                   'historical_argv': argv, 'mapped_path_argv': mapped,
                                   'original_interpreter_is_evidence_only': True,
                                   'mapped_command_executed': False})

    def check_read(self, path, raw, before):
        current, row = self.entry(path)
        assert current == path and row['source'] in self.expected
        assert pin(raw) == {k: row[k] for k in ('bytes', 'sha256')}
        assert stat.S_IMODE(before[2]) == row['mode']
        actual = self.full_physical(current)
        assert [int(actual[k]) for k in PHYSICAL_FIELDS] == before
        record = {'source': row['source'], 'path': str(current), **pin(raw), 'mode': row['mode'],
                  'historical_physical': row['physical'], 'current_physical': actual,
                  'original_seven_fields_equal': self.historical_physical(current) == before}
        assert row['source'] not in self.used or self.used[row['source']] == record
        self.used[row['source']] = record

    def complete(self, ledger, prelaunch):
        assert set(self.used) == set(self.expected) and len(self.used) == len(ledger) == 224
        assert {r['path'] for r in self.used.values()} == set(ledger)
        for record in self.used.values():
            path = Path(record['path'])
            assert self.full_physical(path) == record['current_physical']
            assert pin(path.read_bytes()) == {k: record[k] for k in ('bytes', 'sha256')}
        for name, record in self.aux.items():
            path = Path(name)
            assert self.full_physical(path) == record['physical']
            assert pin(path.read_bytes()) == {k: record[k] for k in ('bytes', 'sha256')}
        assert len(prelaunch) == 37 and len(self.control_paths) == 1
        same = all(self.used[r['path']]['original_seven_fields_equal'] for r in prelaunch)
        return {'schema': 'heptatorch.joint.products.explicit-restored-identity.v1',
                'manifest': {'path': str(self.manifest_path), **self.manifest_pin},
                'restore_root': str(self.restore_root),
                'root_mappings': [{'source': str(old), 'path': str(new)} for old, new in self.root_mapping],
                'historical_input_ledger': dict(zip(('bytes', 'sha256'), HISTORICAL_INPUTS_PIN)),
                'historical_input_ledger_source': str(HISTORICAL_INPUTS_SOURCE),
                'original_224_complete_bytes_modes_and_seven_physical_fields_bound': True,
                'historical_manifest_nine_fields_preserved': True,
                'historical_fields_independently_pinned': list(PHYSICAL_FIELDS),
                'current_nine_fields_measured_and_unchanged': True,
                'original_37_current_physical_equal': same,
                'historical_input_count': 224, 'auxiliary_input_count': len(self.aux),
                'cold_path_mappings': self.control_paths,
                'historical_reads': [self.used[k] for k in sorted(self.used)],
                'auxiliary_reads': [self.aux[k] for k in sorted(self.aux)]}


def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--fusion',type=Path,default=FUSION);p.add_argument('--basis',type=Path,default=BASIS)
    p.add_argument('--source-report',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    p.add_argument('--identity-manifest',type=Path,required=True)
    p.add_argument('--historical-inputs',type=Path,default=Path(__file__).with_name('historical-inputs.json'))
    a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    root=a.fusion.resolve(strict=True);basis=a.basis.resolve(strict=True)
    candidate=root/'fusion-source/candidate';source=candidate/'tools/current_runtime/source'
    toolchain=root/'fusion-source/toolchain';cold=root/'fusion-cold-v1';native=cold/'native'
    oldsource=basis/'tools/current_runtime/source';out=a.output.resolve();assert not out.exists()
    for r in (candidate,native,basis,toolchain):assert r!=out and r not in out.parents
    out.mkdir(parents=True);sys.addaudithook(deny_execution);started=time.monotonic();ledger={};identity=None
    def read(path,expected=None):
        path=identity.current_path(path);before=physical(path);raw=path.read_bytes();assert physical(path)==before,('changed during read',str(path))
        identity.check_read(path,raw,before)
        row={'path':str(path),**pin(raw),'mode':stat.S_IMODE(before[2]),'physical':before}
        assert str(path) not in ledger or ledger[str(path)]==row;ledger[str(path)]=row
        if expected is not None:
            actual=pin(raw)
            if isinstance(expected,str):assert actual['sha256']==expected,(str(path),actual,expected)
            elif isinstance(expected,tuple):assert (actual['bytes'],actual['sha256'])==expected,(str(path),actual,expected)
            else:assert actual==expected,(str(path),actual,expected)
        return raw
    try:
        identity=PortableIdentity(a.identity_manifest,a.historical_inputs,root,basis)
        self_raw=identity.read_aux(Path(__file__).resolve(),'portable_checker_source')
        original_self_raw=read(HISTORICAL_CHECKER,HISTORICAL_CHECKER_PIN)
        builder_path=candidate/'tools/current_runtime/build.py'
        builder_raw=read(builder_path,PINS['builder']);assert builder_raw==read(basis/'tools/current_runtime/build.py',PINS['builder'])
        B=types.ModuleType('fixed_joint_readonly_builder');B.__file__=str(builder_path)
        exec(compile(builder_raw,str(builder_path),'exec'),B.__dict__);assert B.LIMITS==LIMITS and len(LIMITS)==14
        request_raw=read(root/'fusion-request.json',PINS['fusion_request']);request=json.loads(request_raw,object_pairs_hook=B.unique_object)
        composition_raw=read(root/'fusion-composition.json',PINS['composition']);composition=json.loads(composition_raw,object_pairs_hook=B.unique_object)
        proof_raw=read(a.source_report.resolve(strict=True),PINS['source_report']);proof=json.loads(proof_raw,object_pairs_hook=B.unique_object)
        assert proof['status']=='PASS_SOURCE_AND_WHOLE_INVERSE' and proof['limits']==LIMITS
        assert all(proof[k] is True for k in ('whole_runtime_inverse','whole_unit_inverse','whole_manifest_inverse','call_graph_acyclic','all_inputs_unchanged'))
        assert all(proof[k] is False for k in ('native_executed','Torch_executed','source33_qualified','original35_qualified','default_promoted'))
        assert set(request)=={'added','basis_runtime_sha256','modified','moves','name'}
        assert request['basis_runtime_sha256']==PINS['basis_runtime'][1]
        assert len(request['modified'])==29 and len(request['added'])==12 and len(request['moves'])==6
        assert proof['modified']==list(request['modified']) and proof['added']==list(request['added']) and proof['moves']==request['moves']
        assert composition['all_function_sets_disjoint'] and composition['semantic_bodies_not_rewritten']
        groups=[set(composition[k]) for k in ('axis_modified','copy_modified','mse_modified')]
        assert [len(g) for g in groups]==[26,2,1] and set().union(*groups)==set(request['modified'])
        assert sum(len(g) for g in groups)==len(set().union(*groups))
        assert set(composition['axis_added'])|set(composition['copy_added'])==set(request['added'])
        assert len(composition['axis_added'])==9 and len(composition['copy_added'])==3
        assert not set(request['modified'])&set(request['added'])
        build_raw=read(native/'build.json',PINS['build']);build=json.loads(build_raw)
        assert build['status']=='PASS_NATIVE_BUILD_ONLY' and build['all_inputs_unchanged']
        for flag in ('objects_reused','historical_runtime_executed','result_executable_executed','torch_executed','runtime_qualified','full_pytorch_rewrite_complete'):assert build[flag] is False,flag
        assert build['limits']==LIMITS
        pre=json.loads(read(cold/'inputs-before.json'));post=json.loads(read(cold/'inputs-after.json'))
        assert pre['input_count']==len(pre['inputs'])==len(build['inputs'])==37
        assert pre['limits']==LIMITS and post['all_unchanged'] and pre['inputs']==post['inputs']
        paths=[r['path'] for r in pre['inputs']];assert len(set(paths))==37 and set(paths)==set(build['inputs'])
        for row in pre['inputs']:
            path=Path(row['path']);raw=read(path,{k:row[k] for k in ('bytes','sha256')})
            assert identity.historical_physical(path)==row['physical'],('historical physical differs from pinned manifest',str(path));assert build['inputs'][str(path)]==pin(raw)
        cold_request=json.loads(read(cold/'request.json',PINS['cold_request']));terminal=json.loads(read(cold/'terminal.json',PINS['cold_terminal']))
        assert terminal['exit_code']==0 and terminal['process_stopped'] and terminal['stdout_EOF'] and terminal['stderr_EOF'] and not terminal['timed_out'] and terminal['all_37_inputs_unchanged']
        assert cold_request['limits']==LIMITS and cold_request['objects_reused'] is False and cold_request['stdin_bytes']==0 and cold_request['cwd']==str(FUSION/'fusion-source/candidate')
        argv=cold_request['argv'];assert argv[0]=='/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/bin/python3.12'
        assert argv[1:]==['-I','-S','-B',str(FUSION/'fusion-source/candidate/tools/current_runtime/build.py'),'--manifest',str(FUSION/'fusion-source/candidate/tools/current_runtime/source/manifest.json'),'--source-root',str(FUSION/'fusion-source/candidate/tools/current_runtime/source'),'--compiler',str(FUSION/'fusion-source/toolchain/stack-module-compiler'),'--linker',str(FUSION/'fusion-source/toolchain/stack-linker-session'),'--output',str(FUSION/'fusion-cold-v1/native')]
        identity.record_cold_paths(cold_request,candidate,source,toolchain,native,builder_path)
        for stream in ('stdout','stderr'):
            path=cold/(stream+'.bin');raw=read(path,{k:terminal[stream][k] for k in ('bytes','sha256')})
            assert terminal[stream]['path']==identity.historical_path(path) and identity.historical_physical(path)==terminal[stream]['physical']
            if stream=='stderr':assert raw==b''
        mraw=read(source/'manifest.json',PINS['manifest']);oldmraw=read(oldsource/'manifest.json',PINS['basis_manifest'])
        manifest=json.loads(mraw,object_pairs_hook=B.unique_object);oldmanifest=json.loads(oldmraw,object_pairs_hook=B.unique_object)
        runtime,units,summary=B.check_sources(manifest,source,read)
        oldruntime,oldunits,oldsummary=B.check_sources(oldmanifest,oldsource,read)
        assert pin(runtime)==dict(zip(('bytes','sha256'),PINS['runtime']))
        assert pin(oldruntime)==dict(zip(('bytes','sha256'),PINS['basis_runtime']))
        for key,value in summary.items():assert build[key]==value,key
        assert summary==proof['complete_source_summary'] and pin(runtime)==proof['runtime'] and pin(mraw)==proof['manifest']
        assert summary['functions']==summary['complete_core_bodies_matched']==3841
        assert oldsummary['functions']==oldsummary['complete_core_bodies_matched']==3829
        assert build['manifest_sha256']==pin(mraw)['sha256'] and build['profile']==manifest['name']
        moves=[(r['function'],r['from'],r['to']) for r in request['moves']]
        inverse=source_inverse(B,runtime,oldruntime,units,oldunits,request['modified'],request['added'],moves)
        defs,olddefs=inverse['definitions'],inverse['old_definitions'];body_rows=[]
        for name,record in request['modified'].items():
            assert pin(olddefs[name])['sha256']==record['before_sha256'],name
            after=read(record['path'],record['sha256']);assert after==defs[name]
            body_rows.append({'function':name,'before':pin(olddefs[name]),'after':pin(after),'after_path':record['path']})
        for name,record in request['added'].items():
            body=read(record['path'],record['sha256']);assert body==defs[name] and inverse['owners'][name]==record['unit']
            body_rows.append({'function':name,'added':pin(body),'path':record['path'],'unit':record['unit']})
        assert len(body_rows)==41
        assert [(r['function'],r['from'],r['to']) for r in composition['whole_function_moves']]==moves
        for row in composition['whole_function_moves']:
            name=row['function'];assert defs[name]==olddefs[name] and pin(defs[name])=={k:row[k] for k in ('bytes','sha256')}
        manifest_inverse(B,manifest,oldmanifest,mraw,oldmraw,units,oldunits)
        inspector_path=candidate/'tools/stack_budget/inspect_stack.py';inspector_raw=read(inspector_path,PINS['inspector'])
        assert inspector_raw==read(basis/'tools/stack_budget/inspect_stack.py',PINS['inspector'])
        I=types.ModuleType('fixed_joint_readonly_inspector');exec(compile(inspector_raw,str(inspector_path),'exec'),I.__dict__)
        result=products(B,I,read,source,native,toolchain,build_raw,build,runtime,mraw,manifest,units,oldunits,LIMITS,PINS['image'])
        assert proof['external_calls']==result['external_calls'] and proof['functions']==3841 and len(proof['units'])==31
        for actual,original in zip(result['units'],proof['units']):
            assert actual['unit']==original['unit'] and actual['source']=={k:original[k] for k in ('bytes','sha256')}
            for key in ('blocks','definitions','instructions','signatures','external_calls'):assert actual[key]==original[key]
        assert build['stack_inspector_sha256']==PINS['inspector'][1]
        for path,row in ledger.items():
            assert physical(Path(path))==row['physical']
            assert pin(Path(path).read_bytes())=={k:row[k] for k in ('bytes','sha256')}
        identity_report=identity.complete(ledger,pre['inputs'])
        save(out/'identity-mapping.json',identity_report)
        save(out/'inputs.json',list(ledger.values()));save(out/'whole-unit-inverses.json',inverse['rows'])
        save(out/'function-delta.json',body_rows);save(out/'products.json',result['product_rows']);save(out/'stack-paths.json',result['stack'])
        report={'schema':'heptatorch.scan.joint-axis-copy-mse.portable-review.v1',
          'portable_identity_manifest':identity_report['manifest'],'original_checker':pin(original_self_raw),
          'original_224_complete_closure':True,'auxiliary_inputs_read':identity_report['auxiliary_input_count'],
          'historical_identity_policy':'Seven fields independently pinned; nine historical manifest fields preserved; current nine fields separately measured',
          'status':'PASS_COMPLETE_JOINT_SOURCE_AND_66_COLD_PRODUCTS','seconds':time.monotonic()-started,
          'fusion':str(root),'basis':str(basis),'checker':pin(self_raw),'fusion_request':pin(request_raw),
          'composition':pin(composition_raw),'producer_source_report':pin(proof_raw),
          'source':pin(runtime),'basis_runtime':pin(oldruntime),'manifest':pin(mraw),'basis_manifest':pin(oldmraw),
          'image':result['image'],'build':pin(build_raw),'functions':3841,'baseline_functions':3829,
          'changed_functions':inverse['changed'],'added_functions':inverse['added'],
          'unchanged_functions':inverse['unchanged_functions'],'whole_function_moves':inverse['moves'],
          'all31_whole_unit_inverse':True,'whole_runtime_forward_inverse':True,'whole_manifest_forward_inverse':True,
          'exact_import_signature_provider_and_module_DAG_checks':True,'support_files_byte_unchanged':True,
          'original_limits':LIMITS,'source_summary':summary,'units':result['units'],
          'external_calls':result['external_calls'],'baseline_external_calls':result['baseline_external_calls'],
          'external_call_limit':32768,'external_call_headroom':32768-result['external_calls'],
          'prelaunch_inputs':37,'original_before_after_inputs_physical_equal':True,'current_original_37_physical_equal':identity_report['original_37_current_physical_equal'],
          'original_37_historical_physical_equal_to_manifest':True,'current_identity_is_separately_measured':True,
          'tool_count':32,'product_count':66,'all_tool_exit0_doubleEOF_stderr0':True,
          'stack':build['stack'],'link_request':result['link_request'],'inputs_read':len(ledger),
          'all_current_read_inputs_unchanged':True,'read_execution_is_new':True,'native_executed':False,
          'compiler_executed':False,'linker_executed':False,'Torch_executed':False,
          'numerical_sessions_reexecuted_or_requalified':False,'source33_qualified':False,'original35_qualified':False,'default_promoted':False}
        save(out/'report.json',report)
        originals={path.name:path.read_bytes() for path in sorted(out.iterdir()) if path.is_file()}
        archive_buffer=io.BytesIO()
        with gzip.GzipFile(fileobj=archive_buffer,mode='wb',mtime=0) as compressed:
            with tarfile.open(fileobj=compressed,mode='w|',format=tarfile.PAX_FORMAT) as archive:
                for name,raw in originals.items():
                    item=tarfile.TarInfo(name);item.size=len(raw);item.mode=0o644;item.mtime=0
                    archive.addfile(item,io.BytesIO(raw))
        archive_raw=archive_buffer.getvalue()
        with (out/'complete-report.tar.gz').open('xb') as stream:
            stream.write(archive_raw);stream.flush();os.fsync(stream.fileno())
        with tarfile.open(fileobj=io.BytesIO(archive_raw),mode='r:gz') as archive:
            members=archive.getmembers();assert [x.name for x in members]==list(originals)
            for item in members:assert item.isfile() and item.mode==0o644 and archive.extractfile(item).read()==originals[item.name]
        save(out/'report-custody.json',{'schema':'heptatorch.scan.readonly-report-custody.v1','archive':pin(archive_raw),'members':{name:pin(raw) for name,raw in originals.items()},'all_members_full_readback':True})
        print(json.dumps({k:report[k] for k in ('status','seconds','functions','unchanged_functions','external_calls','external_call_headroom','tool_count','product_count','prelaunch_inputs','inputs_read')},sort_keys=True))
        return 0
    except BaseException as error:
        save(out/'failure.json',{'status':'FAIL_READONLY_JOINT_CHECK','type':type(error).__name__,'error':str(error),'seconds':time.monotonic()-started,'inputs':list(ledger.values()),'native_compiler_linker_torch_executed':False})
        raise

if __name__=='__main__':raise SystemExit(main())
