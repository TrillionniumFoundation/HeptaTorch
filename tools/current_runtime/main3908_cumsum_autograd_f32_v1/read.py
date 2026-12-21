"""Pure complete readback of the independently compiled cumsum F32 AD image pair."""
import hashlib
from pathlib import Path
import types

HERE = Path(__file__).resolve().parent
_raw = (HERE / "common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != "54f3849ccdd8899cc50a1c168f9e6a45c3819dfa94d135cf751e3ab075022445":
    raise ValueError("complete independent candidate common")
C = types.ModuleType("cumsum_ad_readback_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)
C.need((HERE / "common.py").read_bytes() == _raw, "whole import stability")


def verify_completed(repository, build, contract_identity):
    repository, build = Path(repository).absolute(), Path(build).absolute()
    C.need(repository.resolve(strict=True) == repository and build.resolve(strict=True) == build
           and HERE == repository / "tools/current_runtime/main3908_cumsum_autograd_f32_v1",
           "exact separate source-owned candidate repository and complete build directory")
    config_raw, _ = C.read(HERE / "contract.json", contract_identity)
    contract = C.decode(config_raw)
    C.need(contract["candidate"] == C.SOURCE and contract["AD_domain"] ==
           dict(dtype_code=0, ranks=[0, 1, 2, 3, 4], first_order_only=True),
           "explicit first-order F32 candidate contract")
    raw, before = C.read(build / "result.json")
    report = C.decode(raw)
    paths = report["paths"]
    C.need(paths["repository"] == str(repository) and paths["output"] == str(build),
           "actual build and exact immutable source repository provenance")
    base, upstream, parent_gate = (Path(paths[key]).absolute() for key in ("base", "upstream", "parent_gate"))
    C.need(all(path.resolve(strict=True) == path for path in (base, upstream, parent_gate)),
           "complete canonical parent build and fixed tool workspaces")
    inputs = C.bind_inputs(base, contract)
    cold = inputs.module(HERE / "cold.py", "cumsum_ad_pure_complete_cold_reader",
                         contract["local_inputs"]["cold.py"])
    result = cold.readback(base, upstream, parent_gate, build, report["context"], contract)
    C.need(C.read(build / "result.json") == (raw, before)
           and result["source"] == C.SOURCE and result["numeric_qualified"] is False
           and result["native_executed_here"] is False and result["Torch_executed_here"] is False,
           "full unchanged actual candidate report; no application execution or numerical qualification")
    result["complete_reader_inputs"] = inputs.finish()
    return result
