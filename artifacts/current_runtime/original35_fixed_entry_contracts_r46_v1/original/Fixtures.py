class Fixtures:
    def __init__(self, output, inputs, torch_python):
        self.output, self.inputs = output, inputs
        self.torch_python = Path(torch_python).absolute()
        self.cache = {}

    def bool27(self):
        if "bool27" in self.cache:
            return self.cache["bool27"]
        original = ROOT / "validation/sum-bool27-reference"
        archive = self.inputs.bind(original / "report.json.xz", BOOL_ARCHIVE)
        raw = lzma.decompress(archive)
        require(len(archive) == 16332 and len(raw) == 3549617 and sha(raw) == BOOL_REFERENCE,
                "original Bool reference bytes changed")
        metadata = {}
        for name, pin in (
            ("manifest.json", "243b78143a0e008355ee3e31c77ac3713765e0b51af6463cef665c5b79ba90ba"),
            ("execution.json", "40ec5a8f5762e7aa5d2164e5eba5c41d09f6197e55fecceead78e20476ee36df"),
        ):
            metadata[name] = self.inputs.bind(original / name, pin)
        manifest = json.loads(metadata["manifest.json"])
        require(manifest["status"] == "OBSERVED" and manifest["original_torch_cases"] == 27
                and manifest["native_qualification"] is False, "Bool reference must remain an observation")
        require(manifest["source_report"]["sha256"] == BOOL_REFERENCE
                and manifest["source_report"]["bytes"] == len(raw)
                and manifest["source_report"]["mode"] == 0o600, "Bool source report identity changed")
        require(manifest["producer"]["exit_code"] == 0
                and manifest["producer"]["complete_stdout_and_stderr_EOF"] is True,
                "Bool reference execution was incomplete")
        output = self.output / "references/bool27"
        output.mkdir(parents=True, exist_ok=False)
        report = output / "report.json"
        report.write_bytes(raw); report.chmod(0o600)
        (output / "report.json.xz").write_bytes(archive)
        for name, payload in metadata.items():
            (output / name).write_bytes(payload)
        self.inputs.bind(report, BOOL_REFERENCE)
        self.cache["bool27"] = report
        return report

    def shared(self):
        if "shared" in self.cache:
            return self.cache["shared"]
        archive = ROOT / SHARED_ARCHIVE
        raw = self.inputs.bind(archive, SHARED_ARCHIVE_SHA)
        manifest_raw = self.inputs.bind(archive.with_name("manifest.json"), SHARED_MANIFEST_SHA)
        manifest = json.loads(manifest_raw)
        require(manifest["schema"] == "heptatorch.current-runtime.fixed-references.v1"
                and manifest["archive"] == {"path": archive.name, "bytes": len(raw), "sha256": sha(raw)}
                and len(raw) == 536900, "fixed reference archive identity changed")
        require(manifest["file_count"] == len(manifest["files"]) == 113
                and manifest["payload_bytes"] == 47548385, "fixed reference archive denominator changed")
        output = self.output / "references/original-sum-inputs"
        output.mkdir(parents=True, exist_ok=False)
        seen, rows, directories = set(), [], []
        with tarfile.open(fileobj=io.BytesIO(raw), mode="r:xz") as packet:
            for member in packet:
                name = PurePosixPath(member.name)
                require(not name.is_absolute() and ".." not in name.parts and "\\" not in member.name
                        and str(name) == member.name and name.parts, "unsafe fixture archive path")
                require(member.name not in seen, "duplicate fixture archive member")
                require(member.isdir() or member.isfile(), "fixture archive contains a link or special file")
                seen.add(member.name)
                path = output.joinpath(*name.parts)
                if member.isdir():
                    path.mkdir(parents=True, exist_ok=True)
                    directories.append((path, member.mode))
                    continue
                payload = packet.extractfile(member).read()
                require(len(payload) == member.size, "incomplete fixture archive member")
                require(member.name in manifest["files"], "unexpected fixture archive member")
                pin = manifest["files"][member.name]
                require(len(payload) == pin["bytes"] and sha(payload) == pin["sha256"]
                        and member.mode == pin["mode"], "original fixture bytes or mode changed")
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as stream:
                    stream.write(payload)
                path.chmod(member.mode)
                self.inputs.bind(path, sha(payload))
                rows.append({"path": member.name, "bytes": len(payload), "mode": member.mode,
                             "sha256": sha(payload)})
        for path, mode in reversed(directories):
            path.chmod(mode)
        require({row["path"] for row in rows} == set(manifest["files"])
                and sum(row["bytes"] for row in rows) == manifest["payload_bytes"],
                "not every original fixture member was restored")
        dump(self.output / "references/original-sum-inputs.json",
             {"archive": SHARED_ARCHIVE, "sha256": SHARED_ARCHIVE_SHA,
              "manifest_sha256": SHARED_MANIFEST_SHA, "files": rows})
        self.cache["shared"] = output
        return output


    def baseline(self):
        if "baseline" not in self.cache:
            self.cache["baseline"] = fixed_fixtures.restore_baseline(
                ROOT, self.output / "references/frozen700", self.inputs)
        return self.cache["baseline"]

    def legacy(self):
        if "legacy_proof" not in self.cache:
            self.cache["legacy_proof"] = fixed_fixtures.verify_legacy_sources(ROOT, self.baseline(), self.inputs)
        return self.cache["legacy_proof"]

    def reference76(self):
        if "reference76" not in self.cache:
            self.cache["reference76"] = fixed_fixtures.restore_original76(
                ROOT, self.output / "references/original76", self.inputs)
        return self.cache["reference76"]

    def f32_reference(self):
        if "f32_reference" not in self.cache:
            root = fixed_fixtures.restore_f32_reference(ROOT, self.output / "references/f32_17", self.inputs)
            self.cache["f32_reference"] = root / "actual/report.json"
        return self.cache["f32_reference"]

    def f32_reader(self):
        if "f32_reader" not in self.cache:
            self.cache["f32_reader"] = fixed_fixtures.prepare_f32_reader(
                ROOT, self.output / "f32-reader", self.baseline(), self.inputs)
        return self.cache["f32_reader"]


    def generator(self):
        if "generator" not in self.cache:
            self.cache["generator"] = {
                "original26": generator_fixtures.restore_original26(
                    ROOT, self.output / "references/generator-original26", self.inputs),
                "candidate": generator_fixtures.restore_candidate(
                    ROOT, self.output / "references/generator-candidate", self.inputs),
                "package": generator_fixtures.restore_qualifier(
                    ROOT, self.output / "generator131-source", self.inputs),
            }
        return self.cache["generator"]


    def public_f64_view(self):
        require('public_f64_view' in self.cache,'same-run public view gate must be fully read before use')
        return self.cache['public_f64_view']

    def public_f64_logical192(self):
        if "public_f64_logical192" not in self.cache:
            self.cache["public_f64_logical192"] = public_f64_logical192.restore_reference(
                ROOT, self.output / "references/public-f64-logical192", self.inputs)
        return self.cache["public_f64_logical192"]


    def half_source(self):
        if "half_source" not in self.cache:
            self.cache["half_source"] = half_fixtures.restore_source(
                ROOT, self.output / "half47-source", self.inputs)
        return self.cache["half_source"]

    def half47(self):
        if "half47" not in self.cache:
            self.cache["half47"] = half_fixtures.restore_reference(
                ROOT, self.output / "references/half47", self.half_source(), self.inputs)
        return self.cache["half47"]

    def f64_48(self):
        if "f64_48" not in self.cache:
            source = f64_fixtures.restore_source(ROOT, self.output / "f64-48-source", self.inputs)
            self.cache["f64_48"] = f64_fixtures.restore_reference(
                ROOT, self.output / "references/f64-48", source, self.inputs)
        return self.cache["f64_48"]

    def half_logical(self):
        if "half_logical" not in self.cache:
            self.cache["half_logical"] = half_logical_reference.restore(
                ROOT, self.output / "references/half-logical264", self.inputs.bind)
        return self.cache["half_logical"]

    def half_mul(self):
        """Produce one fresh Torch observation shared by the exact22 transition and312 suite."""
        if "half_mul" not in self.cache:
            reference = self.output / "references/half-mul312"
            execution = self.output / "references/half-mul312-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/half_mul/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 300, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_half_mul_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "the shared multiplication reference used the selected physical Torch interpreter")
            self.cache["half_mul"] = {"root": reference, "execution": execution}
        return self.cache["half_mul"]

    def half_neg(self):
        """Produce one fresh Torch observation shared by the exact2 transition and371 suite."""
        if "half_neg" not in self.cache:
            reference = self.output / "references/half-neg371"
            execution = self.output / "references/half-neg371-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/half_neg/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 300, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_half_neg_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "the shared negation reference used the selected physical Torch interpreter")
            self.cache["half_neg"] = {"root": reference, "execution": execution}
        return self.cache["half_neg"]

    def wide_neg(self):
        """Produce one fresh Torch observation shared by the exact F64 transition and405 suite."""
        if "wide_neg" not in self.cache:
            reference = self.output / "references/wide-neg405"
            execution = self.output / "references/wide-neg405-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/wide_neg/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 300, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_wide_neg_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "the shared I64/F64 negation reference used the selected physical Torch interpreter")
            self.cache["wide_neg"] = {"root": reference, "execution": execution}
        return self.cache["wide_neg"]

    def half_addsub(self):
        """Share one real1006-case Torch process across the original42, old312 and new1006 gates."""
        if "half_addsub" not in self.cache:
            reference = self.output / "references/half-addsub1006"
            execution = self.output / "references/half-addsub1006-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/half_addsub/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 300, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_half_addsub_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "the shared addition/subtraction reference used the selected physical Torch interpreter")
            self.cache["half_addsub"] = {"root": reference, "execution": execution}
        return self.cache["half_addsub"]

    def half_div(self):
        """Share one actual1196-case Torch reference across original22, old312/1006 and new1196 gates."""
        if "half_div" not in self.cache:
            reference = self.output / "references/half-div1196"
            execution = self.output / "references/half-div1196-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/half_div/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 300, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_half_div_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "the shared true-division reference used the selected physical Torch interpreter")
            self.cache["half_div"] = {"root": reference, "execution": execution}
        return self.cache["half_div"]


    def public_f64_arithmetic(self):
        """Share one actual2541-case Torch reference across original23 successors and the new gate."""
        if "public_f64_arithmetic" not in self.cache:
            reference = self.output / "references/public-f64-arithmetic2541"
            execution = self.output / "references/public-f64-arithmetic2541-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/public_f64_arithmetic/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 600, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_public_f64_arithmetic_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "the shared mixed public F64 reference used the selected physical Torch interpreter")
            self.cache["public_f64_arithmetic"] = {"root": reference, "execution": execution}
        return self.cache["public_f64_arithmetic"]


    def same_f64_arithmetic(self):
        """Observe every original3288 and appended1800 case with the fixed live Torch wheel."""
        if "same_f64_arithmetic" not in self.cache:
            reference = self.output / "references/same-f64-arithmetic5088"
            execution = self.output / "references/same-f64-arithmetic5088-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/same_f64_arithmetic/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 600, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_same_f64_arithmetic_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "same public F64 reference used the selected physical Torch interpreter")
            self.cache["same_f64_arithmetic"] = {"root": reference, "execution": execution}
        return self.cache["same_f64_arithmetic"]


    def typed_relu(self):
        """Share one actual776 reference across four old requests and the new group."""
        if "typed_relu" not in self.cache:
            reference = self.output / "references/typed-relu776"
            execution = self.output / "references/typed-relu776-execution"
            execution.mkdir(parents=True, exist_ok=False)
            self.inputs.bind(self.torch_python.resolve(strict=True))
            script = ROOT / "tests/typed_relu/reference.py"
            self.inputs.bind(script)
            process = execute_process([str(self.torch_python), "-B", str(script),
                "--output", str(reference)], execution, 300, cwd=ROOT)
            dump(execution / "process.json", process)
            observed = read_typed_relu_reference(reference, execution, self.inputs)
            require(Path(observed["report"]["actual_process"]["python"]["path"])
                    == self.torch_python.resolve(strict=True),
                    "shared ReLU reference used the selected physical Torch interpreter")
            self.cache["typed_relu"] = {"root": reference, "execution": execution}
        return self.cache["typed_relu"]
