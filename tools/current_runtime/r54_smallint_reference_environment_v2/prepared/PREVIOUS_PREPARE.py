"""Derive an exact independent reference-environment controller; no remote work."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def record(raw):
    return dict(pin(raw), whole_utf8=raw.decode("utf-8"))

def write(name, raw):
    path = ROOT / name
    path.write_bytes(raw)
    assert path.read_bytes() == raw
    return dict(name=name, **pin(raw))

original = (ROOT / "ORIGINAL_PREFIX_CONTROLLER.py").read_bytes()
assert pin(original) == dict(bytes=15238, sha256="409e456a120e13223a6f04e704ff4e8de27a810a0d77e5623fa8f869cfaa2a65")
fixed_raw = (ROOT / "FIXED.json").read_bytes()
fixed = json.loads(fixed_raw)
assert enc(fixed) == fixed_raw
body = (ROOT / "ENVIRONMENT_BODY.py").read_bytes()
before = original.decode()
current = before
steps = []

def replace_once(old, new, purpose):
    global current
    assert current.count(old) == 1
    offset = current.index(old)
    old_whole = current.encode()
    after = current[:offset] + new + current[offset + len(old):]
    assert after[:offset] + old + after[offset + len(new):] == current
    steps.append(dict(purpose=purpose, offset=offset, old=old, new=new,
                      before=pin(old_whole), after=pin(after.encode())))
    current = after

first_line = before.splitlines(keepends=True)[0]
replace_once(first_line, first_line + "import base64,csv,email.parser,io,re,resource,signal,ssl,time,urllib.request,zlib\n",
             "Add only standard-library support for fixed HTTPS downloads, bounded execution, complete RECORD verification and lossless evidence compression.")
tail = before[before.index("raw=sys.stdin.buffer.read();"):]
replace_once(tail, "FIXED=json.loads(" + repr(fixed_raw.decode()) + ")\n" + tail,
             "Bind every new input, exact original wheel, destination and declared preparation resource to the complete immutable data object.")
replace_once(tail, body.decode(),
             "Replace the unavailable historical-prefix restoration phase with a create-only full copy of the actual fixed uv prefix, real exact-URL pip installation and complete pre/post verification.")
controller = current.encode()
ast.parse(controller)
compile(controller, "FRESH_REFERENCE_ENVIRONMENT.py", "exec")

reverse = current
for step in reversed(steps):
    assert pin(reverse.encode()) == step["after"]
    p = step["offset"]
    assert reverse[p:p + len(step["new"])] == step["new"]
    reverse = reverse[:p] + step["old"] + reverse[p + len(step["new"]):]
    assert pin(reverse.encode()) == step["before"]
assert reverse.encode() == original
names = ("enc", "pin", "physical", "fp", "read", "rel", "put")
def functions(raw):
    value = raw.decode()
    return {n.name: ast.get_source_segment(value, n).encode() for n in ast.parse(value).body if isinstance(n, ast.FunctionDef)}
old_fn, new_fn = functions(original), functions(controller)
preserved = []
for name in names:
    assert old_fn[name] == new_fn[name]
    preserved.append(dict(name=name, **record(old_fn[name])))
smoke = (ROOT / "STDLIB_ONLY_SMOKE.py").read_bytes()
assert pin(smoke) == {k: fixed["stdlib_smoke"][k] for k in ("bytes", "sha256")}
ast.parse(smoke)
assert (ROOT / "ACTUAL_COMPARISON_INSTALLATION.json").read_bytes() == enc(json.loads((ROOT / "ACTUAL_COMPARISON_INSTALLATION.json").read_bytes()))
assert pin((ROOT / "ACTUAL_COMPARISON_INSTALLATION.json").read_bytes()) == {k: fixed["comparison_installation"][k] for k in ("bytes", "sha256")}

request = dict(schema="r54.smallint-classify.fresh-reference-environment.request.v1", fixed=fixed,
               controller=pin(controller), program=controller.decode())
request_raw = enc(request)
assert len(request_raw) <= 262144
assert len(controller) < 131072
launch = dict(host="ai395", executable=fixed["source_python"]["path"],
              args=["-I", "-S", "-B", "-c", controller.decode()],
              cwd=str(Path(fixed["output"]).parent), env={}, stdin=request_raw.decode(),
              idempotency_key="r54-smallint-classify-fresh-reference-environment-v1",
              timeout_seconds=fixed["limits"]["outer_seconds"], memory_max_bytes=fixed["limits"]["memory_bytes"], nice=19)
assert "cpu_quota_percent" not in launch
inverse = dict(schema="r54.smallint-classify.fresh-reference-environment.whole-inverse.v1",
               original=record(original), after=record(controller), steps=steps,
               preserved_original_helpers=preserved, unchanged_original_stdlib_smoke=record(smoke),
               original_restoration_is_not_claimed_as_new_installation=True,
               new_independent_preparation_limits=fixed["limits"],
               original_pip_timeout_seconds=180, original_stdlib_smoke_timeout_seconds=120,
               actual_reference_population_unchanged=True, whole_forward_reverse_verified=True)
rows = [write("FRESH_REFERENCE_ENVIRONMENT.py", controller), write("REQUEST.json", request_raw),
        write("LAUNCH.json", enc(launch)), write("COMPLETE_CONTROLLER_INVERSE.json", enc(inverse))]
report = dict(status="PASS_LOCAL_COMPLETE_SOURCE_DERIVATION_AND_AST_ONLY", original=pin(original),
              controller=pin(controller), exact_source_edits=len(steps),
              preserved_helpers=preserved, stdlib_smoke=pin(smoke), fixed_inputs=fixed,
              request=pin(request_raw), launch=pin(enc(launch)),
              whole_forward_reverse_verified=True, outputs=rows,
              H_executed=False, network_executed=False, Torch_imported=False,
              reference_qualification=None, native_qualification=None)
write("PREPARED_REPORT.json", enc(report))
print(json.dumps(dict(status=report["status"], controller=report["controller"], request=report["request"],
                     launch=report["launch"], source_edits=len(steps), preserved_helpers=len(preserved)), sort_keys=True))
