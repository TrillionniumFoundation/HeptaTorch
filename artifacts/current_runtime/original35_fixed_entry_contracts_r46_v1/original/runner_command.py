def runner_command(name, build, build_sha, output, fixtures, inputs, torch_python):
    common = ["--build-directory", str(build), "--expected-build-sha256", build_sha]
    python = sys.executable
    flags = ["-I", "-S", "-B"]
    if name in ("bool27", "integral24"):
        script = ROOT / "tests/current_runtime_historical/run.py"
        for path in sorted(script.parent.glob("*.py")):
            inputs.bind(path)
        args = common + ["--suite", name, "--repository", str(ROOT),
            "--bool-reference", str(fixtures.bool27()),
            "--references-directory", str(fixtures.shared()),
            "--owner-directory", str(fixtures.f32_reader())]
    elif name == "original76":
        fixtures.legacy()
        script = ROOT / "tests/current_runtime_legacy/run.py"
        args = common + ["--references", str(fixtures.reference76())]
    elif name == "sum32":
        fixtures.legacy()
        script = ROOT / "tests/current_runtime_legacy/sum32.py"
        source = fixtures.shared()
        args = common + ["--original-source", str(source / "original32-source"),
            "--parent-source", str(source / "parent-native32-source"),
            "--reference-source", str(source / "reference32-source"),
            "--reference", str(source / "reference32/actual.json")]
    elif name == "sum_f32_17":
        script = ROOT / "tests/sum_f32_review/fusion.py"
        reader = fixtures.f32_reader()
        for path in sorted(script.parent.glob("*.py")):
            inputs.bind(path)
        flags = ["-E", "-S", "-B"]
        args = ["--repository", str(ROOT), "--binary", str(build / "heptatorch"),
            "--source", str(build / "runtime.hepta"), "--build-report", str(build / "build.json"),
            "--reference", str(fixtures.f32_reference()), "--expected-source-sha256", SOURCE,
            "--expected-native-sha256", IMAGE, "--expected-build-sha256", build_sha,
            "--expected-reference-sha256", "c86b0a9384c788eaf7765480b022416075a0e3aa38455f48dcbd7f40476cecb0",
            "--reader-directory", str(reader)]
    elif name == "current35":
        script = ROOT / "tests/current_runtime35.py"
        args = common + ["--torch-python", str(torch_python)]
    elif name == "base270":
        script = ROOT / "tests/current_runtime270.py"
        inputs.bind(torch_python.resolve())
        python, flags = str(torch_python), ["-B"]
        args = common
    elif name == "live32":
        script = ROOT / "tests/current_runtime_live32.py"
        args = common + ["--torch-python", str(torch_python)]
    elif name == "logical147":
        script = ROOT / "tests/logical_reductions/qualify.py"
        for path in sorted(script.parent.glob("*.py")):
            inputs.bind(path)
        args = ["--build-directory", str(build)]
    elif name == "resource7":
        script = ROOT / "tests/current_runtime_resources/qualify.py"
        for path in sorted(script.parent.iterdir()):
            if path.is_file():
                inputs.bind(path)
        args = common + ["--repository", str(ROOT)]
    elif name == "asstrided16":
        script = ROOT / "tests/current_runtime_asstrided/qualify.py"
        for path in sorted(script.parent.iterdir()):
            if path.is_file():
                inputs.bind(path)
        args = common + ["--repository", str(ROOT)]
    elif name == "cat4":
        script = ROOT / "tests/current_runtime_cat4/run.py"
        for path in sorted(script.parent.iterdir()):
            if path.is_file():
                inputs.bind(path)
        args = common + ["--repository", str(ROOT)]
    elif name == "metadata10":
        script = ROOT / "tests/current_runtime_metadata10/worker.py"
        for path in sorted(script.parent.rglob("*")):
            if path.is_file():
                inputs.bind(path)
        args = common + ["--repository", str(ROOT)]
    elif name == "generator131":
        sources = fixtures.generator()
        script = sources["package"] / "run.py"
        tool_build, stack_build = fixtures.cache["generator_tool_paths"]
        inputs.bind(torch_python.resolve())
        python, flags = str(torch_python), ["-B"]
        tool_sha = sha(inputs.bind(tool_build / "build.json"))
        args = common + ["--repository", str(ROOT), "--candidate", str(sources["candidate"]),
            "--original-package-root", str(sources["original26"]),
            "--tool-build", str(tool_build), "--stack-build", str(stack_build),
            "--expected-native-sha256", IMAGE, "--expected-tool-build-sha256", tool_sha,
            "--group", "all"]
    elif name == "public_f64_logical192":
        source = fixtures.public_f64_logical192()
        script = ROOT / "tests/public_f64_logical/qualify736.py"
        for filename, expected in {**public_f64_logical192.READER_FILES, **public_f64_logical192.WRAPPER_FILES}.items():
            current_admission.historical_bind(inputs.bind)(script.parent / filename, expected)
        args = public_f64_logical192.reader_cli(ROOT, build, build_sha, source, fixtures.public_f64_view())
    elif name == "f64_48":
        source = fixtures.f64_48()
        script = ROOT / "tests/current_runtime_f64_fixtures.py"
        args = f64_fixtures.reader_cli(ROOT, build, build_sha, source, fixtures.wide_neg(),
                                       fixtures.public_f64_arithmetic(), fixtures.public_f64_view())
    elif name == "half47":
        source = fixtures.half47()
        script = ROOT / "tests/current_runtime_half_fixtures.py"
        args = half_fixtures.reader_cli(ROOT, build, build_sha, source, fixtures.half_mul(),
                                       fixtures.half_neg(), fixtures.half_addsub(), fixtures.half_div())
    elif name in ("half_logical264", "half_transactions12"):
        script = ROOT / "tests/half_logical/run.py"
        for path in sorted(script.parent.glob("*.py")):
            inputs.bind(path)
        source = fixtures.half_logical()
        args = common + ["--group", name, "--reference-directory", str(source["root"])]
    elif name in ("numeric_predicates", "bf16_copy", "half_mul", "half_neg", "half_addsub", "wide_neg", "half_div", "public_f64_arithmetic", "same_f64_arithmetic", "typed_relu", "signbit", "typed_index_select", "indexed_f32", "forward_nograd", "join_forward", "spatial_forward"):
        script = ROOT / "tests" / name / "run.py"
        for path in sorted(script.parent.glob("*.py")):
            inputs.bind(path)
        inputs.bind(torch_python.resolve())
        args = common + ["--torch-python", str(torch_python.absolute())]
        if name in ("half_mul", "half_neg", "half_addsub", "wide_neg", "half_div", "public_f64_arithmetic", "same_f64_arithmetic", "typed_relu"):
            reference = getattr(fixtures, name)()
            args += ["--reference-directory", str(reference["root"]),
                     "--reference-execution", str(reference["execution"])]
        if name == "half_mul":
            addition = fixtures.half_addsub()
            args += ["--addsub-reference-directory", str(addition["root"]),
                     "--addsub-reference-execution", str(addition["execution"])]
        if name in ("half_mul", "half_addsub"):
            division = fixtures.half_div()
            args += ["--half-div-reference-directory", str(division["root"]),
                     "--half-div-reference-execution", str(division["execution"]) ]
        if name in ("half_neg", "wide_neg"):
            rectification = fixtures.typed_relu()
            args += ["--typed-relu-reference-directory", str(rectification["root"]),
                     "--typed-relu-reference-execution", str(rectification["execution"])]
    else:
        raise ValueError("unknown mandatory suite")
    inputs.bind(script)
    # Bind the selected entity before execution while retaining argv[0],
    # including the original Torch virtual-environment invocation path.
    inputs.bind(Path(python).resolve(strict=True))
    return [python, *flags, str(script), *args, "--output", str(output)]
