"""Per-invocation candidate admission for inherited numeric readers.

Every wrapped Inputs object delegates custody to the original implementation.
No old module, profile constant, source file, case, or expectation is mutated.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

PROVIDER_PATH = "tools/current_runtime/main3908_original35_qualification_v1/candidate.py"
PROVIDER = {"bytes":31535,"sha256":"bd4576bb6113a3a710cc5389e09f3c61fe49199b35f1ca365ab9847292a8dc34"}
CONTEXT_SCHEMA = "heptatorch.original35.candidate-context.v1"
CONTEXT_FIELDS = {"schema", "profile", "repository", "baseline", "upstream",
                  "build_root", "side", "python"}
FIXTURE_SOURCE = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
SOURCE = "b43c58aa8cda154755ad5843a3e66b0d113c68cb842ab9eff4ac794350910165"
IMAGE = "29e86f95955720263a44ddb444487bf2b62c7447282fd3e038afd5860ec8f166"
FUNCTIONS, UNITS = 3908, 64


def need(value, message):
    if not value:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def decode(raw):
    def pairs(rows):
        result = {}
        for key, value in rows:
            need(key not in result, "duplicate candidate JSON key: " + key)
            result[key] = value
        return result

    def constant(value):
        raise ValueError("non-finite candidate JSON value: " + value)
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant)


def context_value(path, bind):
    path = Path(path)
    need(path.is_absolute() and path.resolve(strict=True) == path
         and path.is_file() and not path.is_symlink(), "explicit physical candidate context")
    raw = bind(path)
    value = decode(raw)
    need(type(value) is dict and set(value) == CONTEXT_FIELDS
         and value["schema"] == CONTEXT_SCHEMA and value["profile"] == "main3908"
         and value["side"] in ("a", "b"), "exact original main3908 candidate context")
    need(Path(value["repository"]).is_absolute()
         and Path(value["repository"]).resolve(strict=True) == Path(value["repository"]),
         "canonical candidate repository")
    return path, value, raw


class ScopedInputs:
    """Keep original physical read/recheck methods and explicit invocation data."""
    def __init__(self, original, context):
        need(not isinstance(original, ScopedInputs), "one explicit input wrapper")
        need(callable(original.bind), "original input custody callable")
        self.original = original
        self.candidate_context, self._context, self._context_raw = context_value(context, original.bind)
        self._admissions = []
        self._fixture_lineage = []
        original.bind(Path(__file__).resolve())

    def __getattr__(self, name):
        return getattr(self.original, name)

    def accept_admission(self, proof):
        need(type(proof) is dict and proof["status"] == "PASS_CANDIDATE_BUILD_IDENTITY_ONLY"
             and proof["profile"] == "main3908"
             and proof["runtime_qualified"] is False,
             "complete build-only proof before original application qualification")
        self._admissions.append(decode(canonical(proof)))

    def fixture_lineage(self, suite, proof):
        need(type(suite) is str and suite and type(proof) is dict, "complete fixture lineage")
        self._fixture_lineage.append({
            "suite": suite,
            "scope": "Historical canonical800 fixture lineage; not current3908 body equivalence.",
            "current3908_body_equivalence_inferred": False,
            "original_proof": decode(canonical(proof)),
        })

    def scope(self):
        need(self.original.bind(self.candidate_context) == self._context_raw,
             "candidate context unchanged")
        return {
            "schema": "heptatorch.original35.explicit-candidate-input-scope.v1",
            "candidate_context": {
                "path": str(self.candidate_context), "bytes": len(self._context_raw),
                "sha256": hashlib.sha256(self._context_raw).hexdigest(),
                "complete_value": decode(self._context_raw),
            },
            "candidate_source_sha256": SOURCE,
            "candidate_native_sha256": IMAGE,
            "complete_build_admissions": decode(canonical(self._admissions)),
            "historical_fixture_lineage": decode(canonical(self._fixture_lineage)),
            "canonical800_files_modified": False,
            "old_profile_globals_monkeypatched": False,
            "numeric_or_resource_predicates_modified": False,
            "historical_runtime_qualification_transferred": False,
        }


def with_context(original, context):
    return ScopedInputs(original, context)


def admit_build(directory, bind, expected=None, *, context, proof_sink):
    """Return the real candidate build record, with a separately delivered proof."""
    need(callable(bind) and callable(proof_sink), "explicit custody and admission sink")
    _, value, _ = context_value(context, bind)
    repository = Path(value["repository"])
    path = repository / PROVIDER_PATH
    raw = bind(path, PROVIDER["sha256"])
    need(len(raw) == PROVIDER["bytes"]
         and hashlib.sha256(raw).hexdigest() == PROVIDER["sha256"],
         "complete fixed candidate provider source")
    name = "_original35_explicit_candidate_provider"
    need(name not in sys.modules, "independent candidate provider module name")
    spec = importlib.util.spec_from_file_location(name, path)
    need(spec is not None and spec.loader is not None, "candidate provider loader")
    module = importlib.util.module_from_spec(spec)
    # Execute the exact bytes already checked, without a second source read.
    sys.modules[name] = module
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
        admitted = module.from_context(Path(context), bind)
        built = admitted.admit_build(Path(directory), expected)
        need(built["source_sha256"] == SOURCE and built["native_sha256"] == IMAGE
             and admitted.proof["functions"] == FUNCTIONS and admitted.proof["units"] == UNITS,
             "same main3908 physical native image for every inherited case")
        proof_sink(admitted.proof)
        return built
    finally:
        need(sys.modules.get(name) is module, "candidate module registration unchanged")
        del sys.modules[name]


def add_context_argument(parser):
    parser.add_argument("--candidate-context", type=Path, required=True,
                        help="Exact same-workspace main3908 context; canonical800 is never selected.")


def report_scope(report, inputs):
    need(isinstance(inputs, ScopedInputs) and type(report) is dict, "explicit original report scope")
    scope = inputs.scope()
    key = "explicit_main3908_candidate_scope"
    need(key not in report or canonical(report[key]) == canonical(scope), "stable candidate report scope")
    report[key] = scope
    return scope
