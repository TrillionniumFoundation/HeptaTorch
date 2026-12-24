                    counts = qualify_wide_neg(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 405 and counts["physical_replay"] is True,
                            "all independent I64/F64 negation comparisons and physical replay are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete I64/F64 negation byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_WIDE_NEG")
