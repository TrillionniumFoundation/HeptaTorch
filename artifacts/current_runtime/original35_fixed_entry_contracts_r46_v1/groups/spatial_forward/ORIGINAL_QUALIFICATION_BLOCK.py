                    reader = {"forward_nograd": qualify_forward_nograd, "join_forward": qualify_join_forward, "spatial_forward": qualify_spatial_forward}[name]
                    counts = reader(report, ROOT, build, build_sha, directory, inputs)
                    reference_raw = inputs.bind(directory / "reference/report.json")
                    expected = dict(FORWARD_PROOFS[name], reference_sha256=sha(reference_raw))
                    if name == "spatial_forward":
                        import types as _spatial_types
                        census_path = ROOT / "tools/current_runtime/successor_admission/spatial_census.py"
                        census_raw = inputs.bind(census_path, "3e44d3119ceb49ffa6447cd34264849ae7ed7e6007f633aff46afa93cf53c3f4")
                        census = _spatial_types.ModuleType("actual_spatial_complete_protocol_census")
                        census.__file__ = str(census_path)
                        exec(compile(census_raw, str(census_path), "exec", dont_inherit=True, optimize=0), census.__dict__)
                        exact_counters, row["spatial_protocol_census"] = census.admit(
                            report, json.loads(reference_raw), counts, ROOT, directory, inputs.bind)
                        expected.update(exact_counters)
                    if name == "forward_nograd":
                        import types as _forward_types
                        census_path = ROOT / "tools/current_runtime/successor_admission/forward_census.py"
                        census_raw = inputs.bind(census_path, "2b8c4c82ecafa52f7b0d8d8f03abb40bbdaff233cf9509dfb20d463a0167cb87")
                        census = _forward_types.ModuleType("actual_forward462_complete_protocol_census")
                        census.__file__ = str(census_path)
                        exec(compile(census_raw, str(census_path), "exec", dont_inherit=True, optimize=0), census.__dict__)
                        exact_counters, row["forward_protocol_census"] = census.admit(
                            report, json.loads(reference_raw), counts, ROOT, directory, inputs.bind)
                        expected.update(exact_counters)
                    require(set(counts) == set(expected) and all(
                                type(counts[key]) is type(value) and counts[key] == value
                                for key, value in expected.items()),
                            "every fixed forward comparison, original backward, strict reference and physical control is mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete original forward frame and owner readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_" + name.upper())
