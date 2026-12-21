    def _load(self, build, dtype_runtime, repository):
        raw, fact = _read(_HERE / "profiles/module-state-source-spec.json", _SPEC)
        self._observed.append(fact)
        spec = _decode(raw)
        _need(spec["schema"] == "heptatorch.public.module-state.source-spec.v1"
              and spec["profile"] == "main3908-module-state-v1"
              and spec["native_variant"] == "main3908-exp-state60200-localforwarders"
              and spec["source"] == {"bytes":12856311,"sha256":"e65d494e1adb2afb8fc9fe8e7a65eee98efa098572a296dfe96763510d4b1818"}
              and spec["native_image"] is None and spec["old_image_qualification_transferred"] is False,
              "the exact composed3919 source profile; no inherited native image")
        active_raw, active_fact = _read(_HERE / "profiles/module-state-runtime.json")
        self._observed.append(active_fact)
        active = _decode(active_raw)
        _need(set(active) == {"schema", "profile", "spec", "activation", "native"}
              and active["schema"] == "heptatorch.public.module-state.runtime-profile.v1"
              and active["profile"] == spec["profile"] and active["spec"] == _SPEC
              and isinstance(active["activation"], dict) and isinstance(active["native"], dict),
              "install this image's complete qualified low-level gate before Runtime construction")
        activation = active["activation"]
        _need(set(activation) == {"schema", "status", "source", "native_contract",
                  "complete_gate_report", "complete_admission", "old_image_qualification_transferred",
                  "Module_application_qualified"}
              and activation["schema"] == "heptatorch.public.module-state.activation.v1"
              and activation["status"] == "ADMITTED_NEW_LOWLEVEL_IMAGE_MODULE_UNEXECUTED"
              and activation["source"] == spec["source"]
              and activation["old_image_qualification_transferred"] is False
              and activation["Module_application_qualified"] is False,
              "the source-owned installer admits only this new image's actual saved gate")
        modules = {}
        for name, item in spec["helper_sources"].items():
            path = _HERE / item["path"]
            source, current = _read(path, item["identity"])
            self._observed.append(current)
            modules[name] = (path, source)
        for name, pin in (("values.py", spec["dtype_values"]), ("nn.py", spec["module_source"])):
            unused, current = _read(_HERE / name, pin)
            self._observed.append(current)
        template = spec["native_contract_template"]
        template_raw, template_fact = _read(_HERE / template["path"], template["identity"])
        self._observed.append(template_fact)
        admit_path, admit_raw = modules["admit"]
        admitter = _module(admit_path, admit_raw, "heptatorch_module_state_complete_admitter")
        build = Path(build).resolve(strict=True)
        repository = Path(repository).resolve(strict=True)
        _need(build.is_dir() and repository.is_dir(), "complete new gate and exact source repository")
        self._proof = admitter.admit(build, repository, activation["native_contract"],
                                     spec["source"], template_contract=template_raw)
        _need(self._proof["status"] == "PASS_COMPLETE_NEW_LOWLEVEL_IMAGE_ONLY"
              and self._proof["source"] == spec["source"]
              and self._proof["native"] == active["native"]
              and self._proof["complete_gate_report"] == activation["complete_gate_report"]
              and self._proof["Module_application_qualified"] is False
              and self._proof["actual_ELF_relocation_rows_per_cold"] == 32540
              and self._proof["original_strict_global_relocation_limit"] == 32768
              and self._proof["all_source_call_sites"] == 43627,
              "all saved new-image source/object/ELF/stack/Owner/reference predicates reapplied")
        canonical_proof = (json.dumps(self._proof, sort_keys=True, indent=2,
                                     allow_nan=False) + "\n").encode("utf-8")
        _need(_identity(canonical_proof) == activation["complete_admission"],
              "the entire independently reapplied admission matches the installer")
        custody_names = dict(device="st_dev", inode="st_ino", mode="st_mode",
                             size="st_size", mtime_ns="st_mtime_ns",
                             ctime_ns="st_ctime_ns", links="st_nlink")
        for path, original in self._proof["complete_inputs_after"].items():
            unused, current = _read(path, original["identity"])
            _need({name: current["physical"][key] for name, key in custody_names.items()}
                  == original["physical"], "both complete custody field conventions agree exactly")
            self._observed.append(current)
        self._spec = dict(spec, native=active["native"])
        self._build, self._repository = build, repository
        self._executable = build / "build" / "cold" / self._side / "heptatorch"
        unused, executable = _read(self._executable, active["native"])
        self._observed.append(executable)
        _need(os.access(self._executable, os.X_OK), "admitted composed image is executable")
        wire_path, wire_raw = modules["protocol"]
        self._wire = _module(wire_path, wire_raw, "heptatorch_original_module_state_wire")
        _need(self._wire.MIB == 1 << 20
              and self._wire.transport.REQUEST_MAGIC == b"HTOWNR01"
              and self._wire.transport.RESPONSE_MAGIC == b"HTOWNS01",
              "unchanged persistent original Owner transport")
        journal_path, journal_raw = modules["journal"]
        journal_module = _module(journal_path, journal_raw, "heptatorch_module_state_request_journal")
        self._eventlog_reader = journal_module.read_event_log
        self._eventlog = journal_module.EventJournal(self._journal / "request-events.jsonl")
        self._dtypes = _values.load_dtype(dtype_runtime, receipts=self._journal / "dtype")
        _need(self._dtypes._heptatorch_profile_token is _values._TOKEN
              and not self._dtypes._native._closed, "the original live qualified native dtype namespace")
        self._session = self._wire.Session(self._executable, directory=self._journal / "session")
        self._recheck()

