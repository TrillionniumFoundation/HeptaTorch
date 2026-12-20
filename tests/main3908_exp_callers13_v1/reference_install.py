"""Explicit private reference preparation, using the unchanged official wheel checks."""
from pathlib import Path
import platform
import sys


def install(C, repository, output, spec, inputs, invoke, environment):
    C.enabled(spec)
    C.need(not output.exists(), "fresh private reference environment")
    output.mkdir(parents=True)
    requirements = repository / "compatibility/pytorch-reference-requirements.txt"
    lock_path = repository / "compatibility/pytorch-oracle-lock.json"
    lock = C.decode(inputs.bind(lock_path, spec["fixed_original_reference_inputs"][lock_path.relative_to(repository).as_posix()]))
    expected = lock["oracle"]
    C.need(sys.implementation.name == expected["python"]["implementation"]
           and list(sys.version_info[:2]) == expected["python"]["version"]
           and sys.platform == expected["platform"]["sys_platform"]
           and platform.machine() == expected["platform"]["machine"],
           "original CPython3.12 Linux x86_64 pinned reference platform")
    assets = C.decode(inputs.bind(repository / C.NS / "runtime-inputs.json",
                                 spec["runtime_inputs"]))
    for path in ("compatibility/pytorch-reference-requirements.txt",
                 "compatibility/pytorch-official-wheel-members.json",
                 "tests/prepare_independent_reference_wheel.py"):
        inputs.bind(repository / path, assets["assets"][path])
    venv = Path(environment)
    C.need(venv.is_absolute() and venv.resolve() == venv and not venv.exists()
           and all(not venv.is_relative_to(path) and not path.is_relative_to(venv)
                   for path in (repository, output)),
           "explicit fresh private environment separate from source and complete result archive")
    invoke("private-venv", [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
                           "-m", "venv", "--copies", str(venv)], repository, output, None)
    python = venv / "bin/python"
    C.need(python.resolve(strict=True) == python and python.is_file() and not python.is_symlink(),
           "actual independently copied private interpreter")
    inputs.bind(python)
    install_report = repository / expected["install_report"]
    C.need(not install_report.exists(), "fresh original pip installation report")
    install_report.parent.mkdir(parents=True, exist_ok=True)
    wheel = expected["wheel"]["url"] + "#sha256=" + expected["wheel"]["sha256"]
    invoke("fixed-Torch-wheel", [str(python), "-m", "pip", "install",
           "--disable-pip-version-check", "--force-reinstall",
           "--index-url", "https://download.pytorch.org/whl/cpu",
           "--report", str(install_report), "-r", str(requirements), wheel],
           repository, output, None)
    observed = invoke("original-import-preflight",
           [str(python), "-B", "-W", "error", "-c", "import numpy; import torch"],
           repository, output, 60)
    C.need(observed["exit_code"] == 0 and observed["stdout"]["bytes"] == 0
           and observed["stderr"]["bytes"] == 0, "original strict clean reference import")
    support_report = repository / "build/pytorch-reference-support-install.json"
    C.need(not support_report.exists(), "fresh original support installation report")
    invoke("fixed-reference-support", [str(python), "-m", "pip", "install",
           "--disable-pip-version-check", "--force-reinstall",
           "--report", str(support_report), "-r", str(requirements)], repository, output, None)
    invoke("independent-original-wheel", [str(python), "-B",
           str(repository / "tests/prepare_independent_reference_wheel.py"),
           "--repository", str(repository)], repository, output, None)
    invoke("complete-private-installed-custody", [str(python), "-B",
           str(repository / "tests/pinned_reference_custody.py"),
           "--prepare-installed", "--repository", str(repository)], repository, output, None)
    reports = {name:C.identity(inputs.bind(path)) for name,path in
               (("pip-install", install_report), ("numpy-pip-install", support_report))}
    for name,path in (("pip-install", install_report), ("numpy-pip-install", support_report)):
        C.write(output / "complete-original-installation-reports" / (name + ".json"), inputs.bind(path))
    wheel_path = repository / "build/pytorch-reference-wheel.whl"
    wheel_raw = inputs.bind(wheel_path, expected["wheel"]["sha256"])
    C.need(len(wheel_raw) == 209530490, "complete independent official wheel archive")
    return {"schema":"heptatorch.main3908.remaining13.private-reference-preparation.v1",
            "status":"PASS_ORIGINAL_REFERENCE_ENVIRONMENT_PREPARATION_ONLY",
            "python":str(python), "physical_python":inputs.rows[str(python)],
            "private_environment":str(venv), "private_environment_in_application_archive":False,
            "complete_installation_reports_copied_without_relabeling_physical_identity":True,
            "complete_installation_reports":reports, "official_wheel":C.identity(wheel_raw),
            "original_clean_import_limit_seconds":60,
            "same_original_requirement_bytes":True,
            "private_run_flags":["-B"], "source_and_preparation_flags":["-I","-S","-B"],
            "original_eleven_provenance_checks_still_required_by_every_original_oracle":True,
            "original_numerical_oracles_not_executed_here":True,
            "reference_values_computed_here":False,
            "native_or_numeric_qualified":False}
