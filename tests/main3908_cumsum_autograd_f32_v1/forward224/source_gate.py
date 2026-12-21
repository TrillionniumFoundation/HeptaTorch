"""Bind the fresh full-population SOURCE result before any cumsum224 numerical phase."""
from pathlib import Path
import common as C
import population

STATUS="PASS_COMPLETE_CUMSUM224_CURRENT64_SOURCE_ONLY"

def recorded_inputs(env,rows):
    C.need(type(rows) is dict and rows,"complete source input custody")
    for path,wanted in rows.items():
        _,actual=env["G"].read(Path(path),wanted["identity"])
        C.need(C.canonical(actual)==C.canonical(wanted),"all original source identity and physical fields")
        env["inputs"].bind(Path(path),wanted["identity"])

def read(env,path):
    path=Path(path).absolute()
    C.need(path.resolve(strict=True)==path,"canonical complete fresh SOURCE report")
    raw=env["inputs"].bind(path);report=C.decode(raw)
    _,population_binding=population.read(env)
    expected=[dict(path=name,identity=pin) for name,pin in sorted(env["config"]["local_inputs"].items())
              if name.endswith(".py")]
    contract=C.identity(env["inputs"].bind(C.HERE/"contract.json"))
    C.need(report["schema"]=="heptatorch.main3908.public-cumsum224.complete-source-check.v1"
           and report["status"]==STATUS and report["producer"]==str(env["producer"])
           and report["contract"]==contract and report["compiled"]==expected
           and report["population"]==population_binding
           and report["original_engine"]==env["config"]["original_engine"]
           and report["original_wire"]==env["config"]["original_wire"]
           and report["original_observer"]==env["config"]["original_observer"]
           and report["comparison"]==env["config"]["comparison"]
           and report["native_executed"] is False and report["Torch_executed"] is False
           and report["forbidden_attempts"]==[]
           and report["historical_numerical_qualification_inherited"] is False,
           "exact fresh compile/case/predicate scope; old SOURCE and old reports cannot substitute")
    controls=report["controls"]
    C.need(type(controls) is list and [r["name"] for r in controls]==env["config"]["source_control_names"]
           and all(r["pass"] is True for r in controls),"all fixed actual CPython SOURCE controls")
    recorded_inputs(env,report["complete_inputs"])
    return dict(schema="heptatorch.main3908.public-cumsum224.fresh-source-binding.v1",
        status="PASS_COMPLETE_FRESH_CUMSUM224_SOURCE_BINDING_ONLY",
        complete_report=C.identity(raw),complete_population=population_binding,
        complete_compiled=expected,contract=contract,source=C.SOURCE,
        native_or_numeric_qualified=False,historical_reference_reused_as_current=False)
