#!/usr/bin/env python3
"""Bind the new image through its complete cold/source reader inside the frozen mixed88 gate."""
import hashlib
import importlib.util
import json
from pathlib import Path
import support

HERE = Path(__file__).resolve().parent
_CONTEXT_BYTES = (HERE / "nested-context.json").read_bytes()
CONTEXT = json.loads(_CONTEXT_BYTES)
SOURCE_SHA = CONTEXT["source_sha256"]
NATIVE_SHA = CONTEXT["native_sha256"]
BINDING_SHA = "cf64ba2d08f7854bbfd43f69e5e171e5348e1fae62e3ccd9dc6b5105aa8e864b"


def bind_current(report_path, binary):
    repository = Path(CONTEXT["repository"]).resolve(strict=True)
    application = Path(CONTEXT["application"]).resolve(strict=True)
    path = repository / "tests/nested_options_int32_unary_v1/binding.py"
    raw = path.read_bytes()
    support.need(hashlib.sha256(raw).hexdigest() == BINDING_SHA, "whole fixed nested dual cold/source reader")
    support.need(Path(report_path).resolve(strict=True) == application / "native/build.json"
                 and Path(binary).resolve(strict=True) == application / "native/heptatorch",
                 "one explicitly selected complete new image")
    spec = importlib.util.spec_from_file_location("nested2371_complete_build_authority", path)
    binding = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(binding)
    inputs = binding.Inputs()
    first, inverse, admitted_binary, cold = binding.admit_application(application, inputs)
    support.need(admitted_binary == Path(binary).resolve(strict=True)
                 and first["source_sha256"] == SOURCE_SHA and first["native_sha256"] == NATIVE_SHA
                 and first["functions"] == 2371 and first["units"] == CONTEXT["units"],
                 "whole exact current source/native/ABI identity")
    complete = inputs.recheck()
    support.need(path.read_bytes() == raw and (HERE / "nested-context.json").read_bytes() == _CONTEXT_BYTES,
                 "unchanged full reader and explicit context")
    support.need(inverse["complete_two_cold_builds_compared"]
                 and inverse["complete_external_build_inputs_rechecked"]
                 and inverse["complete_corrected_source_inverses_reexecuted"],
                 "complete actual cold artifacts, external tools and original source inverses")
    return dict(schema="heptatorch.nested-dual-options.mixed-gate-build-binding.v1",
        source_sha256=SOURCE_SHA, native_sha256=NATIVE_SHA,
        functions=first["functions"], units=first["units"],
        complete_current_build=first, source_and_reader_inverse=inverse, cold_pair=cold,
        complete_inputs=complete, reader_sha256=BINDING_SHA,
        explicit_context_sha256=hashlib.sha256(_CONTEXT_BYTES).hexdigest(),
        complete_build_custody_rechecked=inverse["complete_two_cold_builds_compared"],
        all_external_build_inputs_rechecked=inverse["complete_external_build_inputs_rechecked"],
        complete_parent_and_original_source_inverses_rechecked=inverse["complete_corrected_source_inverses_reexecuted"],
        original2230_native_identity_transferred=False, native_executed=False,
        full_pytorch_rewrite_complete=False)
