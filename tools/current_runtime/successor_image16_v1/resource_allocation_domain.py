"""Admit the actual F32 allocation wrapper without changing the R3 budget.

The six original arguments and complete original return identity are preserved.
Only the original preserve-capacity OOM recipe calls this domain proof. The
remaining resource recipes and their numeric/Owner assertions still execute.
"""
import hashlib
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
PARTITION_SHA = "d0ae20c11f2e3971c8bb02878b6926337b9d452eed28b0764858c80fdf02f54b"
GUARD_SHA = "573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6"
TYPED_SHA = "1fe646c294a60fc6f38fe5b9ccb494daec75363f228fd5fff1f0dcddaef57d83"
ORIGINAL_TYPED_SHA = "eed87bc2f1ff9db405584a249d0548a47703d73a8df4df3f0a6c3cb386925ff2"
CANONICAL_WRAPPER_SHA = "04cfe7f40cf76c7370c5cbab816341b354bf955195affcd56bbebd517c1a25c5"
SCALAR_ALIAS_SHA = "41358513e833d2299683cdfe003221a15671f3562c65989a88059f74151710e8"


def need(value, message):
    if not value:
        raise ValueError("actual original R3 allocation domain: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def rename(body, before, after):
    prefix = ("fn " + before + "(").encode()
    need(body.startswith(prefix) and body.count(prefix) == 1, "one complete original function header")
    return ("fn " + after + "(").encode() + body[len(prefix):]


def source_paths():
    return [Path(__file__).resolve(), HERE / "fe_partition.py", HERE / "bounded_guard.py"]


def partition_reader():
    path = HERE / "fe_partition.py"
    raw = path.read_bytes()
    need(sha(raw) == PARTITION_SHA and sha((HERE / "bounded_guard.py").read_bytes()) == GUARD_SHA,
         "whole frozen conservative partition and fail-closed guard")
    module = types.ModuleType("actual_R3_original_F32_allocation_partition")
    module.__file__ = str(path)
    sys.modules[module.__name__] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "the complete partition implementation remains unchanged")
    return module


def complete_typed_paths(actual, partition):
    """No body-pin short circuit: every actual guard path is interpreted."""
    guard = partition.load_guard(HERE / "bounded_guard.py")
    arguments = tuple(guard.Symbol(name) for name in
                      ("original_state", "original_rank", "original_shape",
                       "original_requires", "original_ownership")) + (0,)
    returned = guard.Symbol("entire_original_allocation_return")

    def make_vm():
        delegated = []

        def original(args):
            need(args == arguments, "all six actual original F32 allocation arguments retain order")
            delegated.append(dict(function="scalar_previous_typed_descriptor",
                                  arguments=partition.serial(args, guard)))
            return returned

        vm = guard.GuardVM(actual, inline={"typed_descriptor", "f64ad_previous_typed_descriptor"},
            delegates={"scalar_previous_typed_descriptor": original}, max_steps=128)
        vm.original_allocation_delegations = delegated
        return vm

    def check(value, vm):
        need(value == returned and len(vm.original_allocation_delegations) == 1,
             "exactly one original allocation with its unchanged full unsigned return")
        need([row["function"] for row in vm.calls] ==
             ["f64ad_previous_typed_descriptor", "scalar_previous_typed_descriptor"],
             "no added read/write/allocation/error call in the actual F32 wrappers")
        return dict(original_delegations=vm.original_allocation_delegations,
                    original_arguments_and_return_identity_preserved=True,
                    wrapper_writes=False, wrapper_allocations=False,
                    wrapper_error_calls=False)

    result = partition.complete(guard, make_vm, "typed_descriptor", arguments, check,
                                maximum_leaves=16, maximum_attempts=31)
    need(result["unfinished_branches"] == result["discarded_branches"] == 0,
         "every original unsigned guard partition completes")
    result.update(argument_domain=dict(dtype=0, state="opaque", rank=[0, guard.U64_MAX],
        shape=[0, guard.U64_MAX], requires=[0, guard.U64_MAX], ownership=[0, guard.U64_MAX]),
        original_allocation_return_domain=[0, guard.U64_MAX],
        inferred_original_tensor_values=False, native_or_Torch_executed=False)
    return result


def typed_descriptor(actual, canonical, original_pin):
    need(__debug__ and not sys.flags.optimize, "all original source assertions enabled")
    before = {str(p): p.read_bytes() for p in source_paths()}
    need(original_pin == ORIGINAL_TYPED_SHA and sha(actual["typed_descriptor"]) == TYPED_SHA,
         "the complete actual wrapper and original R3 allocation body subjects")
    need(sha(canonical["typed_descriptor"]) == CANONICAL_WRAPPER_SHA
         and rename(actual["f64ad_previous_typed_descriptor"], "f64ad_previous_typed_descriptor",
                    "typed_descriptor") == canonical["typed_descriptor"],
         "the entire previous F32 allocation guard is retained with only its function name changed")
    alias = actual["scalar_previous_typed_descriptor"]
    original = rename(alias, "scalar_previous_typed_descriptor", "typed_descriptor")
    need(sha(alias) == SCALAR_ALIAS_SHA and sha(original) == original_pin,
         "every byte of the original budget allocator is preserved")
    paths = complete_typed_paths(actual, partition_reader())
    need(all(p.read_bytes() == before[str(p)] for p in source_paths()),
         "all complete producer bytes unchanged during the source proof")
    return dict(schema="heptatorch.actual2831.original-R3-F32-allocation-source-domain.v1",
        status="PASS_COMPLETE_ORIGINAL_F32_ALLOCATION_WRAPPER_DOMAIN_ONLY",
        actual_function="typed_descriptor", actual_body_sha256=TYPED_SHA,
        historical800_wrapper_sha256=CANONICAL_WRAPPER_SHA,
        exact_historical800_wrapper_inverse=True,
        original_budget_function_sha256=original_pin,
        actual_original_alias_sha256=SCALAR_ALIAS_SHA,
        whole_original_allocator_inverse=True, complete_actual_paths=paths,
        complete_sources={path:dict(bytes=len(raw), sha256=sha(raw)) for path,raw in before.items()},
        original_R3_budget_thresholds_modified=False,
        actual_original_OOM_case_still_required=True, all_three_resource_recipes_still_required=True,
        actual_F32_graph_domain_must_be_observed=True, native_executed=False,
        numerical_qualification_transferred=False)
