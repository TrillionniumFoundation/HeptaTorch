                    counts = qualify_same_f64_arithmetic(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 5088 and counts["physical_replay"] is True
                            and counts["original_case_count"] == 3288 and counts["appended_cases"] == 1800
                            and counts["original_case_prefix_unchanged"] is True,
                            "all5088 independent same-F64 comparisons and complete physical replay are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete same public F64 byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_SAME_F64_ARITHMETIC")
