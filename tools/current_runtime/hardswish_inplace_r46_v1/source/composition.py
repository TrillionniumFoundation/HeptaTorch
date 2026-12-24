"""Complete-source composition with unchanged builders and source-unit limits."""
import hashlib
import json
from pathlib import Path
import types

BUILDER_SHA = "7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


class Composition:
    def __init__(self, parent, expected_source=None, expected_manifest=None):
        self.parent = Path(parent).resolve(strict=True)
        self.source = self.parent / "tools/current_runtime/source"
        self.inputs = {}
        path = self.parent / "tools/current_runtime/build.py"
        raw = self.bind(path, BUILDER_SHA)
        self.builder = types.ModuleType("fixed_complete_runtime_builder")
        self.builder.__file__ = str(path)
        exec(compile(raw, str(path), "exec"), self.builder.__dict__)
        self.manifest_raw = self.bind(self.source / "manifest.json", expected_manifest)
        self.manifest = json.loads(self.manifest_raw)
        self.runtime, rows, self.parent_summary = self.builder.check_sources(self.manifest, self.source, self.bind)
        require(expected_source is None or sha(self.runtime) == expected_source, "complete parent source differs")
        self.old = self.builder.parse_source(self.runtime)["definitions"]
        self.definitions = dict(self.old)
        self.rows = {entry["name"]: (entry, raw, parsed) for entry, raw, parsed in rows}
        self.ownership = {name: unit for unit, (_, _, parsed) in self.rows.items()
                          if unit not in self.builder.SUPPORT for name in parsed["definitions"]}
        self.original_ownership = dict(self.ownership)
        self.new_units = []
        self.support = {name: raw for unit, (_, _, parsed) in self.rows.items()
                        if unit in self.builder.SUPPORT for name, raw in parsed["definitions"].items()}

    def bind(self, path, expected=None):
        path = Path(path)
        require(path.is_file() and not path.is_symlink(), "regular source required: " + str(path))
        raw = path.read_bytes()
        require(expected is None or sha(raw) == expected, "input SHA differs: " + str(path))
        require(path not in self.inputs or self.inputs[path] == raw, "input changed during composition")
        self.inputs[path] = raw
        return raw

    def replace(self, name, before, after):
        raw = self.definitions[name]
        require(raw.count(before) == 1 and before != after, "ambiguous delta: " + name)
        changed = raw.replace(before, after)
        require(changed.replace(after, before) == raw, "noninvertible delta: " + name)
        self.definitions[name] = changed

    def add(self, name, raw, owner):
        require(name not in self.definitions and owner in self.rows, "invalid function placement: " + name)
        parsed = self.builder.parse_source(b"hia-asm.v1 hepta.hia.program.v8 declared_delta\n" + raw)
        require(list(parsed["definitions"]) == [name], "unexpected added function")
        self.definitions[name] = raw
        self.ownership[name] = owner

    def add_unit(self, name):
        import re
        require(re.fullmatch(self.builder.NAME, name.encode()) and name not in self.rows,
                "invalid or existing compilation unit")
        entry = {"name": name, "path": "units/" + name + ".hepta"}
        header = b"hia-asm.v1 hepta.hia.program.v8 " + name.encode() + b"\n"
        self.rows[name] = (entry, header, {"definitions": {}, "imports": {}, "exports": [], "calls": {}})
        self.new_units.append(entry)

    def unit(self, unit, definitions=None, ownership=None):
        definitions = self.definitions if definitions is None else definitions
        ownership = self.ownership if ownership is None else ownership
        _, old_raw, parsed = self.rows[unit]
        require(unit not in self.builder.SUPPORT, "pinned support unit cannot change")
        local = {name: definitions[name] for name in parsed["definitions"]
                 if name in definitions and ownership[name] == unit}
        local.update({name: raw for name, raw in definitions.items() if ownership[name] == unit and name not in local})
        if local == parsed["definitions"]:
            return old_raw
        needed = {target.decode() for body in local.values() for target in self.builder.CALL.findall(body)} - set(local)
        bodies = {**self.support, **definitions}
        headers = []
        for name in sorted(needed):
            require(name in bodies, "missing dependency: " + name)
            match = self.builder.HEADER.match(bodies[name])
            require(match is not None, "missing signature: " + name)
            headers.append(b"fn " + match[1] + b"(" + match[2] + b") -> (" + match[3]
                           + b") effects(" + match[4] + b") external()\n")
        raw = old_raw.split(b"\n", 1)[0] + b"\nexports(" + ",".join(sorted(local)).encode() + b")\n"
        raw += b"".join(headers) + b"".join(local.values())
        try:
            self.builder.parse_source(raw, unit=True)
        except ValueError as error:
            raise ValueError(unit + ": " + str(error)) from error
        return raw

    def write(self, output, suffix, details):
        output = Path(output).absolute()
        require(not output.exists() and not output.is_symlink(), "output must be new")
        require(set(self.definitions) == set(self.ownership), "incomplete placement map")
        runtime = self.runtime.split(b"\n", 1)[0] + b"\n" + b"".join(self.definitions.values())
        parsed = self.builder.parse_source(runtime)
        manifest = json.loads(self.manifest_raw)
        manifest.pop("expected_native_sha256", None)
        manifest["name"] += suffix
        for entry in self.new_units:
            manifest["units"].insert(len(manifest["units"]) - 1, dict(entry))
        manifest["runtime"] = {"path": "runtime.hepta", "sha256": sha(runtime),
                               **{key: parsed[key] for key in ("functions", "blocks", "instructions")}}
        generated, changed = {}, []
        for entry in manifest["units"]:
            unit = entry["name"]
            raw = self.rows[unit][1] if unit in self.builder.SUPPORT else self.unit(unit)
            generated[entry["path"]] = raw
            if raw != self.rows[unit][1]:
                changed.append(unit)
                entry["sha256"] = sha(raw)
                entry.pop("expected_object_sha256", None)
        for relative in ("tools/current_runtime/build.py", "tools/stack_budget/inspect_stack.py"):
            self.bind(self.parent / relative)
        basis = output / "basis"
        source = basis / "tools/current_runtime/source"
        source.mkdir(parents=True)
        for relative in ("tools/current_runtime/build.py", "tools/stack_budget/inspect_stack.py"):
            destination = basis / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(self.inputs[self.parent / relative])
        (source / "runtime.hepta").write_bytes(runtime)
        for relative, raw in generated.items():
            destination = source / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(raw)
        (source / "manifest.json").write_bytes(encoded(manifest))
        _, _, summary = self.builder.check_sources(manifest, source, self.builder.read_file)
        require(all(path.read_bytes() == raw for path, raw in self.inputs.items()),
                "an input changed during complete source composition")
        report = {
            "schema": "heptatorch.joint-session-source.v1", "status": "PASS_COMPLETE_SOURCE",
            "parent_source_sha256": sha(self.runtime), "parent_manifest_sha256": sha(self.manifest_raw),
            "source_sha256": sha(runtime), "manifest_sha256": sha(encoded(manifest)),
            "builder_sha256": BUILDER_SHA, "changed_units": changed,
            "added_functions": [name for name in self.definitions if name not in self.old],
            "replaced_functions": [name for name in self.old if self.definitions[name] != self.old[name]],
            "preserved_parent_functions": sum(self.definitions[name] == raw for name, raw in self.old.items()),
            "moved_functions": {name: {"from": self.original_ownership[name], "to": owner}
                                for name, owner in self.ownership.items()
                                if name in self.original_ownership and self.original_ownership[name] != owner},
            "inputs": {str(path): {"bytes": len(raw), "sha256": sha(raw)} for path, raw in self.inputs.items()},
            "limits": self.builder.LIMITS, "summary": summary, "all_inputs_unchanged": True,
            "native_build_executed": False, "default_runtime_changed": False,
            "full_pytorch_rewrite_complete": False, **details,
        }
        (output / "source-report.json").write_bytes(encoded(report))
        return report
