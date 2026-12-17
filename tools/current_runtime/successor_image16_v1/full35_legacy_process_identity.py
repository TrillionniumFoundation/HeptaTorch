"""Additional live-child identities for the original current35 and live32.

Only the original definition scope's subprocess global is temporarily proxied.
The original constructors, Popen arguments/object, protocol, numerical/Owner
assertions, close paths and cleanup remain unchanged.  This is an additional
identity/wire join, not a substitute for either original numerical reader.
"""
import ast
import collections
import copy
import hashlib
import json
import marshal
import os
from pathlib import Path
import select
import struct
import subprocess
import sys
import time
import traceback
import types

SCHEMA = "heptatorch.original35.legacy-process-identities.v1"
PACKET_SHA = "aba3fb3b0b179d79508ce19f74f8395bba9773743e496b71d69060a656e59e24"
FIXED = {
    "bridge": (17360, "c2888687f8876ad3505f0e13c9aecddc45695eff22bfdd9fa16d760f9aa3dac5"),
    "lifecycle": (10543, "4a195d07772123342ac3a33aa878aab1663ce0d0d1dbd8ea5ddb110438fd278c"),
    "owned": (28375, "ee3cf72154ac9dfa31055557b3facab8fdd3e14aad03ef6000ced55ccd75ed88"),
    "session": (20796, "35fa5fa3e1b740f901c11d46dca484079b77805004586c03ae42b35be2265577"),
    "support": (61783, "ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae"),
    "legacy": (30836, "281f1ea437046a9cd884de2c8da34f38649a3b6482ade23123ac4aa992faed64"),
    "entry": (9008, "149b41c455444edeb8d25d0ad98045e29683e780f37f7e210e7985242d359597"),
    "oracle32": (22577, "554671168c7a4a408dc1e1df89a19db15c3efcefcf4ae1a300af1b6dcae40160"),
    "capture32": (30229, "d736aa026f10ca5db6cbb887eab328412b1befb3c5788fce5269b128b3dae7f0"),
}


def need(value, message):
    if not value:
        raise ValueError("full35 legacy process identity: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


_packet_path = Path(__file__).absolute().with_name("full35_packet_process_identity.py")
_packet_raw = _packet_path.read_bytes()
need(len(_packet_raw) == 40738 and sha(_packet_raw) == PACKET_SHA, "complete original packet identity reader")
PACKET = types.ModuleType("_full35_legacy_packet_basis")
PACKET.__file__ = str(_packet_path)
exec(compile(_packet_raw, str(_packet_path), "exec", dont_inherit=True, optimize=0), PACKET.__dict__)
need(_packet_path.read_bytes() == _packet_raw, "packet reader unchanged while loading")
BASIS, same, integer, whole, canonical_path = PACKET.BASIS, PACKET.same, PACKET.integer, PACKET.whole, PACKET.canonical_path


def source_paths():
    return [Path(__file__).absolute(), *PACKET.source_paths()]


def dump(path, value):
    BASIS.dump(path, value)


def strict(raw):
    return BASIS.strict_json(raw)


def digest(value):
    need(type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value), "complete SHA256")
    return value


def code_identity(code):
    # Only debug locations differ when an unchanged definition is extracted
    # from its original module or a source adapter adds surrounding lines.
    # All opcodes, operands, constants, names, flags and exception tables stay.
    values = tuple(code_identity(v) if isinstance(v, types.CodeType) else v for v in code.co_consts)
    return code.replace(co_consts=values, co_filename="<original-code>", co_firstlineno=1, co_linetable=b"")


def code_sha(code):
    return sha(marshal.dumps(code_identity(code)))


def find_code(code, names):
    for name in names:
        rows = [v for v in code.co_consts if isinstance(v, types.CodeType) and v.co_name == name]
        need(len(rows) == 1, "unique original code path " + ".".join(names))
        code = rows[0]
    return code


def find_ast(tree, names):
    for name in names:
        rows = [v for v in tree.body if isinstance(v, (ast.FunctionDef, ast.ClassDef)) and v.name == name]
        need(len(rows) == 1, "unique original AST path " + ".".join(names))
        tree = rows[0]
    return tree


def pin_function(function, expected_code, node, namespace):
    need(type(function) is types.FunctionType and function.__globals__ is namespace and
         code_identity(function.__code__) == code_identity(expected_code), "whole original loaded function " + node.name)
    defaults = tuple(ast.literal_eval(v) for v in node.args.defaults) or None
    kwdefaults = {k.arg: ast.literal_eval(v) for k, v in zip(node.args.kwonlyargs, node.args.kw_defaults) if v is not None} or None
    need(same(function.__defaults__, defaults) and same(function.__kwdefaults__, kwdefaults),
         "unchanged original function defaults " + node.name)
    return code_sha(function.__code__)


def pin_class(actual, expected_code, node, namespace):
    need(type(actual) is type, "ordinary original class " + node.name)
    methods = [n for n in node.body if isinstance(n, ast.FunctionDef)]
    need(all(isinstance(n, (ast.FunctionDef, ast.Expr, ast.Pass)) for n in node.body), "no unexplained class statements")
    expected_names = {n.name for n in methods}
    need(set(vars(actual)) - {"__module__", "__doc__", "__dict__", "__weakref__"} == expected_names,
         "complete original declared method population " + node.name)
    codes = [c for c in expected_code.co_consts if isinstance(c, types.CodeType)]
    need(len(codes) == len(methods), "complete original method code population")
    result = {}
    for n, code in zip(methods, codes):
        need(code.co_name == n.name, "original method code order")
        value = vars(actual)[n.name]
        label = n.name
        if n.decorator_list:
            spelling = [ast.unparse(v) for v in n.decorator_list]
            need(type(value) is property and spelling in (["property"], [n.name + ".setter"]), "original property decorators")
            getter = spelling == ["property"]
            value = value.fget if getter else value.fset
            label += ".get" if getter else ".set"
        result[label] = pin_function(value, code, n, namespace)
    return result


def closure(function, name, expected):
    cells = dict(zip(function.__code__.co_freevars, function.__closure__ or ()))
    need(name in cells and cells[name].cell_contents is expected, "actual original closure " + name)


def static_module(raw, path, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def sources(paths, kind, bind=None):
    wanted = ({"bridge", "lifecycle", "owned", "session", "support", "legacy", "entry", "observer", "launcher"}
              if kind == "current35" else {"oracle32", "capture32", "loaded_capture32"})
    need(type(paths) is dict and set(paths) == wanted, "complete explicit original and actual source mapping")
    raw, records = {}, {}
    for name in sorted(paths):
        value, row = whole(paths[name], bind, FIXED[name][1] if name in FIXED else None)
        if name in FIXED:
            need(len(value) == FIXED[name][0], "whole original source size " + name)
        raw[name], records[name] = value, row
    return raw, records


def specification(kind, records, bind=None):
    raw, rows = sources({k: v["path"] for k, v in records.items()}, kind, bind)
    need(same(rows, records), "entire original/actual source identities reread")
    compiled = {k: compile(v, records[k]["path"], "exec", dont_inherit=True, optimize=0) for k, v in raw.items()}
    trees = {k: ast.parse(v) for k, v in raw.items()}
    if kind == "current35":
        # owner_accounting_to executes this entire unchanged definition as
        # an individual AST module. Reproduce that exact compile context:
        # CPython can select different attribute opcodes when it knows a
        # module-level import, even with an identical function AST.
        install_text = ast.get_source_segment(raw["legacy"].decode(), find_ast(trees["legacy"], ["install"]))
        install_node = ast.parse(install_text).body[0]
        compiled["legacy"] = compile(ast.fix_missing_locations(ast.Module(body=[install_node], type_ignores=[])),
                                     records["legacy"]["path"] + "::<explicit-672-Saved-binding>", "exec", dont_inherit=True, optimize=0)
        bridge = static_module(raw["bridge"], records["bridge"]["path"], "_independent_original_bridge")
        original, definitions, _, _, _, inverse = bridge.prepare_sources(
            records["owned"]["path"], records["session"]["path"], records["support"]["path"])
        defined_code = compile(definitions, "<reversible-v3-Session-overlay>", "exec", dont_inherit=True, optimize=0)
        life = static_module(raw["lifecycle"], records["lifecycle"]["path"], "_independent_original_lifecycle")
        plan = (inverse["inherited_overlay_audit"]["original_case_plan"] +
                [dict(case=n, rtol=r, atol=a, source="unchanged frozen owned-v2 extension") for n, _, r, a in original["EXTRA_CASES"]] +
                [dict(case=n, rtol=r, atol=a, source="new v3 object lifetime differential") for n, _, r, a in life.CASES])
        need(len(plan) == 35 and len({p["case"] for p in plan}) == 35, "complete independent original35 plan")
        return dict(raw=raw, rows=rows, codes=compiled, trees=trees, bridge=bridge,
                    definitions=definitions, definition_code=defined_code, plan=plan, inverse=inverse)
    capture = static_module(raw["capture32"], records["capture32"]["path"], "_independent_original_live32_capture")
    need(len(capture.PLAN) == len(set(capture.PLAN)) == 32, "complete original32 plan")
    return dict(raw=raw, rows=rows, codes=compiled, trees=trees, capture=capture, plan=list(capture.PLAN))


def expected_call_code(spec, kind):
    code = spec["definition_code"] if kind == "current35" else spec["codes"]["oracle32"]
    return find_code(code, ["Session" if kind == "current35" else "Native", "__init__"])


def expected_class_codes(code, node):
    methods = [n for n in node.body if isinstance(n, ast.FunctionDef)]
    codes = [c for c in code.co_consts if isinstance(c, types.CodeType)]
    need(len(methods) == len(codes), "entire declared original class code population")
    result = {}
    for method, child in zip(methods, codes):
        need(child.co_name == method.name, "entire declared original class code order")
        label = method.name
        if method.decorator_list:
            spellings = [ast.unparse(v) for v in method.decorator_list]
            need(spellings in (["property"], [method.name + ".setter"]), "original property declaration")
            label += ".get" if spellings == ["property"] else ".set"
        result[label] = code_sha(child)
    return result


def expected_loaded_codes(spec, kind):
    if kind == "current35":
        classes = {"Session": expected_class_codes(find_code(spec["definition_code"], ["Session"]),
                                                    find_ast(spec["definitions"], ["Session"]))}
        for name, source in (("ObjectSession", "bridge"), ("AccountedSession", "legacy")):
            classes[name] = expected_class_codes(find_code(spec["codes"][source], ["install", name]),
                                                 find_ast(spec["trees"][source], ["install", name]))
        return dict(classes=classes, caller_code_sha256=code_sha(expected_call_code(spec, kind)),
                    whole_original_case_body_sha256=code_sha(find_code(spec["definition_code"], ["case"])),
                    original_close_is_direct_base_delegation=True, original_overlay_inverse=spec["inverse"])
    classes = {"Native": expected_class_codes(find_code(spec["codes"]["oracle32"], ["Native"]),
                                              find_ast(spec["trees"]["oracle32"], ["Native"]))}
    for name in ("Audit", "ProcessTap", "StdinTap", "OSTap", "CapturedNative"):
        names = ["Audit", "native_class", name] if name == "CapturedNative" else [name]
        classes[name] = expected_class_codes(find_code(spec["codes"]["capture32"], names),
                                             find_ast(spec["trees"]["capture32"], names))
        actual_code = find_code(spec["codes"]["loaded_capture32"], names)
        need(code_identity(actual_code) == code_identity(find_code(spec["codes"]["capture32"], names)),
             "actual capture whole original class remains unchanged " + name)
    for name in ("need", "sha", "record", "save", "check_actual"):
        need(code_identity(find_code(spec["codes"]["capture32"], [name])) ==
             code_identity(find_code(spec["codes"]["loaded_capture32"], [name])), "actual capture whole original function " + name)
    values = {}
    for name in ("SOURCE", "IMAGE"):
        found = [ast.literal_eval(n.value) for n in spec["trees"]["loaded_capture32"].body
                 if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id == name]
        need(len(found) == 1, "explicit actual capture identity literal " + name)
        values[name] = digest(found[0])
    return dict(classes=classes, caller_code_sha256=code_sha(expected_call_code(spec, kind)),
                original_check_actual_sha256=code_sha(find_code(spec["codes"]["capture32"], ["check_actual"])),
                source_sha256=values["SOURCE"], image_sha256=values["IMAGE"], plan=spec["plan"], original_normal_close_timeout_seconds=30)


def pin_current(binding, *, initial):
    s, spec, observer = binding.scope, binding.spec, binding.observer
    account = s["Session"]
    need(len(account.__mro__) == 4, "complete AccountedSession/ObjectSession/original Session hierarchy")
    obj, base = account.__mro__[1:3]
    obs = observer.__dict__
    object_globals = obj.__init__.__globals__
    need(str(canonical_path(object_globals["__file__"])) == spec["rows"]["bridge"]["path"] and
         str(canonical_path(observer.__file__)) == spec["rows"]["observer"]["path"], "actual original loaded observer modules")
    classes = {
        "Session": pin_class(base, find_code(spec["definition_code"], ["Session"]),
                             find_ast(spec["definitions"], ["Session"]), s),
        "ObjectSession": pin_class(obj, find_code(spec["codes"]["bridge"], ["install", "ObjectSession"]),
                                   find_ast(spec["trees"]["bridge"], ["install", "ObjectSession"]), object_globals),
        "AccountedSession": pin_class(account, find_code(spec["codes"]["legacy"], ["install", "AccountedSession"]),
                                      find_ast(spec["trees"]["legacy"], ["install", "AccountedSession"]), obs),
    }
    pin_function(observer.install, find_code(spec["codes"]["legacy"], ["install"]),
                 find_ast(spec["trees"]["legacy"], ["install"]), obs)
    pin_function(s["case"], find_code(spec["definition_code"], ["case"]), find_ast(spec["definitions"], ["case"]), s)
    pin_function(s["_v2_assert_versions"], find_code(spec["codes"]["legacy"], ["install", "checked_version_gate"]),
                 find_ast(spec["trees"]["legacy"], ["install", "checked_version_gate"]), obs)
    closure(account.close, "OriginalSession", base)
    for method in (account.__init__, account._v3_begin, account._v3_commit, account.exchange, account.stop):
        closure(method, "__class__", account)
    for method in (obj.__init__, obj.program, obj.close, obj.stop):
        closure(method, "__class__", obj)
    cells = dict(zip(obj.__init__.__code__.co_freevars, obj.__init__.__closure__ or ()))
    need("trace_directory" in cells and Path(cells["trace_directory"].cell_contents).absolute() == binding.trace_directory,
         "original bridge writes to the explicitly bound trace root")
    need(s["EXE"] == Path(binding.image["path"]) and s["MIB"] == 1 << 20 and
         all(s[name] is value for name, value in {"struct": struct, "os": os, "time": time, "select": select}.items()),
         "unchanged original transport globals and image")
    need(obs["SESSIONS"] is binding.instances and s["ROWS"] is binding.original_rows and
         (not initial or not binding.instances and not binding.original_rows), "original session and row list identities")
    return dict(classes=classes, caller_code_sha256=code_sha(base.__init__.__code__),
                whole_original_case_body_sha256=code_sha(s["case"].__code__),
                original_close_is_direct_base_delegation=True, original_overlay_inverse=spec["inverse"])


def pin_live(binding, *, initial):
    s, spec, audit = binding.scope, binding.spec, binding.audit
    cls = s["Native"]
    need(len(cls.__mro__) == 3, "complete captured/original Native hierarchy")
    base = cls.__mro__[1]
    module = audit.native_class.__globals__
    need(type(audit).__module__ == module["__name__"] and audit.original is s and
         audit.binary == Path(binding.image["path"]) and module["IMAGE"] == binding.image["sha256"] and
         str(canonical_path(module["__file__"])) == spec["rows"]["loaded_capture32"]["path"], "actual original capture scope/image")
    classes = {"Native": pin_class(base, find_code(spec["codes"]["oracle32"], ["Native"]),
                                    find_ast(spec["trees"]["oracle32"], ["Native"]), s)}
    for name in ("Audit", "ProcessTap", "StdinTap", "OSTap"):
        classes[name] = pin_class(module[name], find_code(spec["codes"]["capture32"], [name]),
                                  find_ast(spec["trees"]["capture32"], [name]), module)
    classes["CapturedNative"] = pin_class(cls, find_code(spec["codes"]["capture32"], ["Audit", "native_class", "CapturedNative"]),
                                         find_ast(spec["trees"]["capture32"], ["Audit", "native_class", "CapturedNative"]), module)
    for name in ("need", "sha", "record", "save", "check_actual"):
        pin_function(module[name], find_code(spec["codes"]["capture32"], [name]), find_ast(spec["trees"]["capture32"], [name]), module)
    for name in ("packet",):
        pin_function(s[name], find_code(spec["codes"]["oracle32"], [name]), find_ast(spec["trees"]["oracle32"], [name]), s)
    closure(cls.__init__, "base", base)
    closure(cls.__init__, "audit", audit)
    closure(cls.run, "base", base)
    closure(cls.run, "audit", audit)
    closure(cls.close, "base", base)
    need(type(s["os"]) is module["OSTap"] and s["os"].original is os and s["os"].audit is audit and
         s["struct"] is struct and s["subprocess"] in (binding.real_subprocess, binding.proxy), "original complete read/write taps")
    need(audit.instances is binding.instances and audit.children is binding.original_rows and
         same(module["PLAN"], spec["plan"]) and (not initial or not binding.instances and not binding.original_rows),
         "original exact32 capture population")
    return dict(classes=classes, caller_code_sha256=code_sha(base.__init__.__code__),
                original_check_actual_sha256=code_sha(module["check_actual"].__code__),
                source_sha256=digest(module["SOURCE"]), image_sha256=digest(module["IMAGE"]), plan=list(module["PLAN"]),
                original_normal_close_timeout_seconds=30)


def parse_pair(request, response, *, expected_status=None, returned=None):
    q = BASIS.frames(request, b"HTOWNR01")
    a = BASIS.frames(response, b"HTOWNS01", response=True)
    need(len(q) == len(a) == 1, "one complete actual framed request and response")
    _, body = PACKET.frame_bytes(request, q[0])
    _, reply = PACKET.frame_bytes(response, a[0])
    commands = PACKET.request_body(body)
    magic, version, count, status = struct.unpack_from("<8sQQQ", reply)
    need(magic == b"HTORSP03" and version == 3, "complete actual v3 response")
    if expected_status is not None:
        need(integer(expected_status) and status == expected_status, "original expected response status")
    if status:
        need(count == 0 and len(reply) == 32, "whole original refusal response")
    else:
        need(returned is None or integer(returned), "original returned-record override type")
        need(count == (len(commands) if returned is None else returned) and count <= len(commands), "original response record population")
        at = 32
        for command in commands[:count]:
            need(at + 32 <= len(reply), "complete original response record header")
            op, error, _, size = struct.unpack_from("<4Q", reply, at)
            at += 32
            need(op == command[0] and error == 0 and size <= len(reply) - at, "original opcode/error/payload extent")
            at += size
        need(at == len(reply), "complete response EOF without trailing bytes")
    return dict(request=q[0], response=a[0], command_count=len(commands), command_opcodes=[r[0] for r in commands],
                response_status=status, response_records=count)


class Inputs:
    def __init__(self, bind=None):
        self.bind, self.rows, self.identities = bind, {}, {}

    def read(self, path, pin=None):
        p = canonical_path(path)
        before = p.stat()
        identity = (before.st_dev, before.st_ino, before.st_mode, before.st_size, before.st_mtime_ns, before.st_ctime_ns, before.st_nlink)
        raw, row = whole(p, self.bind, pin)
        after = p.stat()
        need(identity == (after.st_dev, after.st_ino, after.st_mode, after.st_size, after.st_mtime_ns, after.st_ctime_ns, after.st_nlink),
             "physical input unchanged during complete read")
        name = str(p)
        need(name not in self.rows or same(self.rows[name], row) and self.identities[name] == identity,
             "complete physical input unchanged across reads")
        self.rows[name], self.identities[name] = row, identity
        return raw, row

    def json(self, path):
        raw, row = self.read(path)
        return strict(raw), row

    def finish(self):
        for path in sorted(self.rows):
            self.read(path)
        return dict(self.rows)


class Binding:
    def __init__(self, kind, scope, *, capture_directory, binary, expected_image_sha256, paths, bind,
                 observer=None, trace_directory=None, audit=None):
        need(kind in ("current35", "live32") and type(scope) is dict and __debug__, "explicit original scope and assertions enabled")
        self.kind, self.scope, self.bind, self.observer, self.audit = kind, scope, bind, observer, audit
        self.real_subprocess = scope["subprocess"]
        need(self.real_subprocess is subprocess, "original standard subprocess global")
        self.real_popen = subprocess.Popen
        _, records = sources(paths, kind, bind)
        self.spec = specification(kind, records, bind)
        _, self.image = whole(binary, bind, digest(expected_image_sha256))
        self.instances = observer.SESSIONS if kind == "current35" else audit.instances
        self.original_rows = scope["ROWS"] if kind == "current35" else audit.children
        self.trace_directory = Path(trace_directory).absolute() if kind == "current35" else canonical_path(audit.output, directory=True)
        if kind == "current35":
            need(self.trace_directory.resolve(strict=False) == self.trace_directory and not self.trace_directory.is_symlink(), "canonical original trace destination")
            need(not self.trace_directory.exists() or self.trace_directory.is_dir() and not list(self.trace_directory.iterdir()), "empty original trace root before original cases")
        self.target = Path(capture_directory).absolute()
        need(not self.target.exists() and not self.target.is_symlink(), "fresh additional capture directory")
        self.target.mkdir(parents=True, exist_ok=False)
        canonical_path(self.target, directory=True)
        (self.target / "processes").mkdir()
        self.proxy = types.SimpleNamespace(**vars(self.real_subprocess))
        self.children, self.closed = [], False
        self.before = self.pin(initial=True)
        need(same(self.before, expected_loaded_codes(self.spec, kind)), "whole actual loaded code equals independently compiled original code")
        self.caller_code = expected_call_code(self.spec, kind)
        self.caller_sha = code_sha(self.caller_code)
        need(self.before["caller_code_sha256"] == self.caller_sha, "whole original actual Popen constructor")
        self.installation = dict(schema=SCHEMA, kind=kind, sources=records, image=self.image,
            source_files={str(p): whole(p, bind)[1] for p in source_paths()}, plan=self.spec["plan"],
            trace_directory=str(self.trace_directory), loaded_original_code=self.before,
            caller_code_sha256=self.caller_sha, original_class_methods_replaced=False,
            original_Popen_object_replaced=False, only_definition_scope_subprocess_proxied=True,
            identity_from_hardware_trace=False)
        dump(self.target / "installation.json", self.installation)

        def observed_popen(*args, **kwargs):
            caller = sys._getframe(1)
            try:
                return self.spawn(caller, args, kwargs)
            finally:
                del caller

        self.proxy.Popen = observed_popen
        scope["subprocess"] = self.proxy

    def pin(self, *, initial):
        return pin_current(self, initial=initial) if self.kind == "current35" else pin_live(self, initial=initial)

    def context(self, caller, args, kwargs, index):
        need(not self.closed and self.scope["subprocess"] is self.proxy and caller.f_globals is self.scope and
             code_identity(caller.f_code) == code_identity(self.caller_code), "exact original Popen callsite")
        expected_kwargs = dict(stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={"PATH": ""})
        if self.kind == "current35":
            expected_kwargs["bufsize"] = 0
        need(same(args, ([self.image["path"]],)) and same(kwargs, expected_kwargs), "unchanged complete original Popen arguments")
        instance = caller.f_locals["self"]
        need(type(instance) is self.scope["Session" if self.kind == "current35" else "Native"], "original actual instance class")
        if self.kind == "current35":
            row = caller.f_locals["row"]
            need(instance.row is row and index == len(self.instances) and row["case"] == self.spec["plan"][index]["case"], "original current35 construction order")
            case = row["case"]
        else:
            need(len(self.instances) == index + 1 and self.instances[index] is instance and
                 instance.audit_child is self.original_rows[index] and instance.audit_child["case"] == self.spec["plan"][index],
                 "original live32 actual construction order")
            case = instance.audit_child["case"]
        need(index < len(self.spec["plan"]), "no extra original process")
        return instance, dict(schema=SCHEMA, kind=self.kind, index=index, case=case,
                              argv=list(args[0]), original_kwargs=kwargs, caller_code_sha256=self.caller_sha,
                              real_popen_calls=1, same_original_object_returned=True)

    def spawn(self, caller, args, kwargs):
        index = len(self.children)
        directory = self.target / "processes" / ("%06d" % index)
        directory.mkdir(exist_ok=False)
        entry = dict(directory=directory, child=None, instance=None)
        self.children.append(entry)
        try:
            instance, context = self.context(caller, args, kwargs, index)
            entry["instance"], entry["context"] = instance, context
            dump(directory / "context.json", context)
            child = self.real_popen(*args, **kwargs)
            entry["child"] = child
        except BaseException as error:
            dump(directory / "spawn-failure.json", dict(schema=SCHEMA, error=repr(error), traceback=traceback.format_exc()))
            raise
        # Do not strand a successfully created child before the unchanged
        # constructor receives it. Any observation failure is retained and
        # prevents qualification; the original finally still owns cleanup.
        try:
            raw = Path("/proc/%d/stat" % child.pid).read_bytes()
            identity = BASIS.birth(raw, child.pid, os.getpid())
            BASIS.write(directory / "birth.proc-stat.bin", raw)
            dump(directory / "launch.json", dict(schema=SCHEMA, pid=child.pid, parent_pid=os.getpid(),
                 birth=identity, birth_file=whole(directory / "birth.proc-stat.bin")[1],
                 original_object_returned=True, real_popen_calls=1, caller_code_sha256=self.caller_sha))
        except BaseException as error:
            entry["identity_error"] = repr(error)
            try:
                dump(directory / "identity-failure.json", dict(schema=SCHEMA, error=repr(error),
                     pid=child.pid, original_cleanup_ownership_retained=True, traceback=traceback.format_exc()))
            except BaseException as second:
                entry["identity_recording_error"] = repr(second)
        return child

    def restore(self):
        need(not self.closed and self.scope["subprocess"] is self.proxy, "single original binding restore")
        self.scope["subprocess"] = self.real_subprocess
        self.closed = True

    def abort(self, error):
        if not self.closed:
            self.restore()
        dump(self.target / "aborted.json", dict(schema=SCHEMA, status="FAIL", error=repr(error),
             all_actual_attempts_retained=True, original_cleanup_not_replaced=True))

    def finish(self, original_report_path, population_report_path):
        try:
            need(not self.closed and len(self.children) == len(self.spec["plan"]) == len(self.instances) == len(self.original_rows),
                 "complete original live-child and trajectory bijection")
            after = self.pin(initial=False)
            need(same(after, self.before), "all original loaded method code and closures unchanged")
            for index, entry in enumerate(self.children):
                instance, child = entry["instance"], entry["child"]
                need(instance is self.instances[index] and child is not None and "identity_error" not in entry,
                     "all original constructor identities captured")
                if self.kind == "current35":
                    need(instance.row is self.original_rows[index] and instance.process is child and
                         all(v is None or v.closed for v in (instance.trace_requests, instance.trace_responses)),
                         "original current35 cleanup and trace close completed")
                else:
                    need(instance.process.real is child and instance.audit_child is self.original_rows[index],
                         "original captured Popen identity retained")
                need(child.returncode == 0 and (child.stdin is None or child.stdin.closed), "original normal exit and stdin EOF already completed")
                dump(entry["directory"] / "terminal.json", dict(schema=SCHEMA, index=index,
                     case=entry["context"]["case"], pid=child.pid, exit_code=child.returncode,
                     stdin_closed=True, original_instance_identity_retained=True,
                     original_cleanup_executed_before_identity_finish=True))
            self.restore()
            _, current = sources({k: v["path"] for k, v in self.installation["sources"].items()}, self.kind, self.bind)
            need(same(current, self.installation["sources"]) and same(whole(self.image["path"], self.bind)[1], self.image),
                 "whole original sources and image unchanged after all cases")
            dump(self.target / "completion.json", dict(schema=SCHEMA, status="PASS_ORIGINAL_CLEANUP_AND_IDENTITIES_CAPTURED",
                 actual_Popen_calls=len(self.children), original_module_binding_restored=True,
                 all_original_loaded_code_before_after_equal=True, loaded_original_code_after=after,
                 original_report=str(canonical_path(original_report_path)), population_report=str(canonical_path(population_report_path))))
            proof = readback_population(self.target, original_report_path, population_report_path, bind=self.bind)
            dump(self.target / "proof.json", proof)
            return proof
        except BaseException as error:
            self.abort(error)
            raise


def bind_current35(scope, *, observer_module, trace_directory, capture_directory, binary,
                   expected_image_sha256, source_paths, bind=None):
    return Binding("current35", scope, observer=observer_module, trace_directory=trace_directory,
                   capture_directory=capture_directory, binary=binary,
                   expected_image_sha256=expected_image_sha256, paths=source_paths, bind=bind)


def bind_live32(scope, *, audit, capture_basis, capture_directory, binary, expected_image_sha256, bind=None):
    actual = audit.native_class.__globals__["__file__"]
    return Binding("live32", scope, audit=audit, capture_directory=capture_directory, binary=binary,
                   expected_image_sha256=expected_image_sha256,
                   paths=dict(oracle32=scope["__file__"], capture32=capture_basis, loaded_capture32=actual), bind=bind)


def safe_child(root, relative):
    need(type(relative) is str and not Path(relative).is_absolute() and ".." not in Path(relative).parts,
         "original relative capture path")
    p = (root / relative).absolute()
    need(p.resolve(strict=True) == p and p.is_relative_to(root) and not p.is_symlink(), "original capture stays within root")
    return p


def read_birth(directory, installation, index, case, inputs):
    need(directory.is_dir() and not directory.is_symlink() and
         {p.name for p in directory.iterdir()} == {"context.json", "birth.proc-stat.bin", "launch.json", "terminal.json"},
         "exact complete successful additional process records")
    context, _ = inputs.json(directory / "context.json")
    launch, _ = inputs.json(directory / "launch.json")
    terminal, _ = inputs.json(directory / "terminal.json")
    raw, row = inputs.read(directory / "birth.proc-stat.bin")
    need(set(context) == {"schema", "kind", "index", "case", "argv", "original_kwargs", "caller_code_sha256", "real_popen_calls", "same_original_object_returned"} and
         set(launch) == {"schema", "pid", "parent_pid", "birth", "birth_file", "original_object_returned", "real_popen_calls", "caller_code_sha256"},
         "complete additional launch/context fields")
    need(integer(index) and same(context["index"], index) and context["case"] == case and context["schema"] == SCHEMA and
         context["kind"] == installation["kind"] and context["argv"] == [installation["image"]["path"]] and
         context["caller_code_sha256"] == installation["caller_code_sha256"] and
         context["real_popen_calls"] == 1 and type(context["real_popen_calls"]) is int and
         context["same_original_object_returned"] is True, "original case, constructor and argv identity")
    kwargs = dict(stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env={"PATH": ""})
    if installation["kind"] == "current35":
        kwargs["bufsize"] = 0
    need(same(context["original_kwargs"], kwargs), "whole original Popen keyword arguments")
    need(integer(launch["pid"], 1) and integer(launch["parent_pid"], 1), "actual live parent/child integer identities")
    birth = BASIS.birth(raw, launch["pid"], launch["parent_pid"])
    need(launch["schema"] == SCHEMA and same(launch["birth"], birth) and same(launch["birth_file"], row) and
         launch["original_object_returned"] is True and same(launch["real_popen_calls"], 1) and
         launch["caller_code_sha256"] == installation["caller_code_sha256"], "complete original live birth record")
    need(same(terminal, dict(schema=SCHEMA, index=index, case=case, pid=birth["pid"], exit_code=0,
         stdin_closed=True, original_instance_identity_retained=True,
         original_cleanup_executed_before_identity_finish=True)), "whole original cleanup terminal")
    return dict(context=context, launch=launch, terminal=terminal, identity=birth)


def current_wires(spec, installation, original, population, original_file, inputs):
    plan = spec["plan"]
    need(original["schema"] == "heptatorch.live-pytorch-owned-tensor-objects-v3.v1" and original["status"] == "PASS" and
         same(original["cases"], 35) and same(original["expected_cases"], 35) and same(original["failed_cases"], 0) and
         same(original["case_plan"], plan) and original["native_executable_sha256"] == installation["image"]["sha256"],
         "complete unchanged original35 numerical report and independent plan")
    need(original["native_unchanged_during_run"] is True and
         all(v is True for v in original["source_files_unchanged_during_run"].values()), "original numeric source/image custody")
    need(population["schema"] == "heptatorch.frozen35-private-node-accounted-run.v1" and population["status"] == "PASS" and
         same(population["original_entry_return_code"], 0) and population["exception"] is None and
         population["all_original_EOF_and_post_close_Version_gates_executed"] is True and
         population["numeric_oracle_rows_reclassified_by_wrapper"] is False and
         population["observer_overlay"]["inverse_runtime_restoration_checked_after_execution"] is True and
         all(v is True for v in population["source_files_unchanged_during_run"].values()), "complete original accounted final report")
    need(set(population["source_custody"]) == set(population["source_files_unchanged_during_run"]),
         "complete original accounted source custody population")
    for name, declared in population["source_custody"].items():
        actual = inputs.read(declared["path"])[1]
        need(set(declared) == {"path", "bytes", "sha256"} and
             same(declared, {k: actual[k] for k in ("path", "bytes", "sha256")}), "whole original accounted source " + name)
    inner = population["original_oracle_report"]
    need(inner["path"] == original_file["path"] and inner["bytes"] == original_file["bytes"] and inner["sha256"] == original_file["sha256"] and
         all(same(inner[k], original[k]) for k in ("status", "cases", "failed_cases", "frames", "compared_values")), "whole original inner report joined")
    rows = original["rows"]
    need(len(rows) == 35 and [r["case"] for r in rows] == [p["case"] for p in plan], "every original35 case exactly once in order")
    need(same(population["observer_cases"], [dict(case=r["case"], **r["private_node_observer"]) for r in rows]),
         "all original accounted case fields retained")
    root = canonical_path(installation["trace_directory"], directory=True)
    expected_directories, results = set(), []
    for row in rows:
        name = sha(row["case"].encode())[:16]
        need(name not in expected_directories, "no original trace directory collision")
        expected_directories.add(name)
        directory = safe_child(root, name)
        need(directory.is_dir() and {p.name for p in directory.iterdir()} == {"requests.frames.bin", "responses.frames.bin"},
             "complete original trace files")
        request, rq = inputs.read(directory / "requests.frames.bin")
        response, rp = inputs.read(directory / "responses.frames.bin")
        qs, rs = BASIS.frames(request, b"HTOWNR01"), BASIS.frames(response, b"HTOWNS01", response=True)
        need(row["status"] == "PASS" and integer(row["frames"], 1) and len(qs) == len(rs) == row["frames"] and
             same(row["request_bytes"], len(request)) and same(row["response_bytes"], len(response)) and
             row["all_responses_before_stdin_eof"] is True and row["single_native_process"] is True, "original case whole stream census")
        owner = row["private_node_observer"]
        need(owner["status"] == "PASS" and same(owner["frames_checked"], len(qs)) and
             owner["eof_exit_assertions_executed"] is True and owner["post_close_parameter_version_assertions_executed"] is True,
             "original full Owner, EOF and Version assertions completed")
        chain, pairs = bytes(32), []
        for q, r in zip(qs, rs):
            framed_q, _ = PACKET.frame_bytes(request, q)
            framed_r, _ = PACKET.frame_bytes(response, r)
            pair = parse_pair(framed_q, framed_r)
            chain = hashlib.sha256(chain + framed_q + framed_r).digest()
            pairs.append(pair)
        need(pairs[-1]["command_opcodes"] == [54] and pairs[-1]["response_status"] == 0 and
             row["v3_bridge"]["ordered_wire_sha256"] == chain.hex(), "original accounted final54 and complete ordered wire chain")
        results.append(dict(case=row["case"], files=dict(requests=rq, responses=rp), frames=pairs,
                            request_stream_sha256=sha(request), response_stream_sha256=sha(response)))
    need({p.name for p in root.iterdir()} == expected_directories, "bidirectional complete original35 trace population")
    need(same(original["frames"], sum(len(r["frames"]) for r in results)), "complete original35 frame aggregate")
    return results


def live_wires(spec, installation, original, population, original_file, inputs):
    capture = spec["capture"]
    capture.IMAGE = installation["image"]["sha256"]
    capture.SOURCE = installation["loaded_original_code"]["source_sha256"]
    children = population["native_children_actual"]
    need(population["status"] == "PASS_CURRENT701_ORIGINAL_LIVE32" and same(population["cases"], 32) and
         same(population["native_children"], 32) and same(population["original_entry_exit"], 0) and
         population["Torch_executed"] is True and population["native_executed"] is True and
         population["all_inputs_unchanged"] is True and len(children) == 32, "complete original live32 outer report")
    need(same(population["original_report"], {k: original_file[k] for k in ("sha256", "bytes", "mode")}),
         "whole original32 inner report metadata")
    need(set(population["inputs"]) == set(population["input_checks_after_execution"]) and
         all(v is True for v in population["input_checks_after_execution"].values()), "complete original live32 input custody")
    for path, expected in population["inputs"].items():
        actual = inputs.read(path)[1]
        need(same(expected, {k: actual[k] for k in ("sha256", "bytes", "mode")}), "original live32 complete physical input reread")
    capture.check_actual(original, children)
    need(same(original["failed_cases"], 0), "original zero failures is an integer")
    counted = ("frames", "exact_binary32_words", "serialized_state_bytes", "absolute_version_comparisons", "gradient_presence_comparisons")
    need(all(integer(original[field], 1) for field in counted) and
         all(all(integer(row[field], 1 if field == "frames" else 0) for field in counted) for row in original["rows"]),
         "complete original numerical report counters retain strict integer types")
    root = canonical_path(installation["trace_directory"], directory=True)
    native = canonical_path(root / "native", directory=True)
    used, results = set(), []
    for index, (case, row, child) in enumerate(zip(spec["plan"], original["rows"], children)):
        need(integer(child["pid"], 1) and integer(child["frames_completed"], 1), "original captured pid/frame counts are integers")
        directory = safe_child(root, child["directory"])
        need(directory.parent == native and directory.name == "%02d-%s" % (index, case) and directory not in used,
             "original independent trajectory capture path")
        used.add(directory)
        saved_child, child_record = inputs.json(directory / "transport.json")
        need(same(saved_child, child), "all original native transport fields match final report")
        qhash, rhash, pairs, frame_dirs = hashlib.sha256(), hashlib.sha256(), [], set()
        for number, frame in enumerate(child["frames"]):
            frame_dir = safe_child(root, frame["directory"])
            need(frame_dir.parent == directory and frame_dir.name == "frame-%05d" % number and
                 same(frame["index"], number) and frame_dir not in frame_dirs, "complete original ordered frame population")
            frame_dirs.add(frame_dir)
            ledger, ledger_file = inputs.json(frame_dir / "transport.json")
            need(same(ledger, frame), "whole original per-frame transport fields")
            attempted, attempted_file = inputs.read(frame_dir / "attempted-request.bin")
            request, rq = inputs.read(frame_dir / "request.bin")
            response, rp = inputs.read(frame_dir / "response.bin")
            need(attempted == request and same(frame["request_bytes"], len(request)) and same(frame["response_bytes"], len(response)) and
                 frame["request_sha256"] == sha(request) and frame["response_sha256"] == sha(response), "full actual original attempted/write/read bytes")
            pair = parse_pair(request, response, expected_status=frame["expected_transport_status"], returned=frame["returned_records_override"])
            need(same(frame["command_count"], pair["command_count"]) and frame["error"] is None and
                 frame["original_assertions_passed"] is True and frame["early_stdout_EOF"] is False, "all original per-frame assertions completed")
            qhash.update(request)
            rhash.update(response)
            pairs.append(dict(**pair, files=dict(attempted=attempted_file, request=rq, response=rp, ledger=ledger_file)))
        need({p for p in directory.iterdir() if p.is_dir()} == frame_dirs, "no missing or additional actual original frame directory")
        need({p.name for p in directory.iterdir() if not p.is_dir()} == {"transport.json", "close-00.stdout", "close-00.stderr"},
             "no unlisted native close/retry transport files")
        need(qhash.hexdigest() == child["request_stream_sha256"] == row["request_stream_sha256"] and
             rhash.hexdigest() == child["response_stream_sha256"] == row["response_stream_sha256"], "complete original stream SHA joins")
        stdout, out_file = inputs.read(directory / "close-00.stdout")
        stderr, err_file = inputs.read(directory / "close-00.stderr")
        communication = child["communications"][0]
        need(stdout == stderr == b"" and communication["stdout_sha256"] == communication["stderr_sha256"] == sha(b""),
             "original complete empty stdout/stderr EOF tails")
        need(pairs[-1]["command_opcodes"] == [53] and pairs[-1]["response_status"] == 0,
             "original live32 terminal program before original normal close")
        results.append(dict(case=case, pid=child["pid"], files=dict(transport=child_record, stdout=out_file, stderr=err_file),
                            frames=pairs, request_stream_sha256=qhash.hexdigest(), response_stream_sha256=rhash.hexdigest()))
    need(set(native.iterdir()) == used, "bidirectional complete actual live32 native population")
    return results


def readback_population(capture_directory, original_report_path, population_report_path, bind=None):
    target = canonical_path(capture_directory, directory=True)
    need(not (target / "aborted.json").exists(), "an aborted observation cannot qualify")
    need({p.name for p in target.iterdir()} in (
         {"installation.json", "completion.json", "processes"},
         {"installation.json", "completion.json", "processes", "proof.json"}), "complete additional capture root population")
    inputs = Inputs(bind)
    installation, _ = inputs.json(target / "installation.json")
    completion, _ = inputs.json(target / "completion.json")
    kind = installation["kind"]
    need(installation["schema"] == completion["schema"] == SCHEMA and kind in ("current35", "live32"), "explicit original observation schema")
    spec = specification(kind, installation["sources"], bind)
    need(same(installation["plan"], spec["plan"]) and installation["caller_code_sha256"] == code_sha(expected_call_code(spec, kind)),
         "full fixed original source, overlay and constructor identity")
    need(same(installation["loaded_original_code"], expected_loaded_codes(spec, kind)), "entire captured code map independently regenerated")
    expected_sources = {p.name: whole(p)[1] for p in source_paths()}
    need(len(installation["source_files"]) == len(expected_sources) and
         {Path(p).name for p in installation["source_files"]} == set(expected_sources), "complete additional identity producer closure")
    for path, row in installation["source_files"].items():
        expected = expected_sources[Path(path).name]
        need(path == row["path"] and all(same(row[k], expected[k]) for k in ("bytes", "sha256")), "exact additional identity reader source bytes")
    for row in [installation["image"], *installation["source_files"].values(), *installation["sources"].values()]:
        need(same(inputs.read(row["path"])[1], row), "whole original producer/source/image record")
    need(installation["original_class_methods_replaced"] is False and installation["original_Popen_object_replaced"] is False and
         installation["only_definition_scope_subprocess_proxied"] is True and installation["identity_from_hardware_trace"] is False,
         "explicit additional capture scope")
    n = 35 if kind == "current35" else 32
    need(set(completion) == {"schema", "status", "actual_Popen_calls", "original_module_binding_restored",
         "all_original_loaded_code_before_after_equal", "loaded_original_code_after", "original_report", "population_report"},
         "complete additional finish fields")
    need(completion["status"] == "PASS_ORIGINAL_CLEANUP_AND_IDENTITIES_CAPTURED" and same(completion["actual_Popen_calls"], n) and
         completion["original_module_binding_restored"] is True and completion["all_original_loaded_code_before_after_equal"] is True and
         same(completion["loaded_original_code_after"], installation["loaded_original_code"]), "complete original cleanup/code population")
    original, original_file = inputs.json(original_report_path)
    population, population_file = inputs.json(population_report_path)
    need(completion["original_report"] == original_file["path"] and completion["population_report"] == population_file["path"],
         "actual original report paths")
    rows = (current_wires(spec, installation, original, population, original_file, inputs) if kind == "current35" else
            live_wires(spec, installation, original, population, original_file, inputs))
    roots = sorted((target / "processes").iterdir())
    need([p.name for p in roots] == ["%06d" % i for i in range(n)] and len(rows) == n, "all original launch attempts and cases")
    processes, expected, seen = [], [], set()
    for index, (directory, row) in enumerate(zip(roots, rows)):
        birth = read_birth(directory, installation, index, row["case"], inputs)
        identity = birth["identity"]
        key = (identity["pid"], identity["start_ticks"])
        need(key not in seen and (kind != "live32" or row["pid"] == identity["pid"]), "distinct actual births joined to original transports")
        seen.add(key)
        counts = dict(sorted(collections.Counter(f["request"]["body_sha256"] for f in row["frames"]).items()))
        item = dict(pid=identity["pid"], start_ticks=identity["start_ticks"], image_sha256=installation["image"]["sha256"],
                    exit_code=0, minimum_entry_calls=len(row["frames"]), wire_sha256_counts=counts)
        expected.append(item)
        processes.append(dict(**birth, actual_wire=row, expected_native_process=item))
    totals = collections.Counter()
    for row in expected:
        totals.update(row["wire_sha256_counts"])
    return dict(schema=SCHEMA, kind=kind, status="PASS_COMPLETE_INDEPENDENT_ORIGINAL_LEGACY_PROCESS_IDENTITIES",
                installation=installation, completion=completion, processes=processes, expected_native_processes=expected,
                complete_native_processes=n, complete_original_wire_occurrences=sum(r["minimum_entry_calls"] for r in expected),
                complete_wire_sha256_counts=dict(sorted(totals.items())), original_report=original_file, population_report=population_file,
                inputs=inputs.finish(), wire_multiplicity_preserved=True, request_and_response_bytes_complete=True,
                identity_from_original_live_Popen=True, identity_from_hardware_trace=False,
                original_numerical_and_owner_readers_still_required=True, numerical_or_owner_qualification_transferred=False,
                original35_qualified=False, full_pytorch_rewrite_complete=False)
