                    counts = qualify_numeric_predicates(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 485, "all fixed independent predicate comparisons are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete independent predicate frame and owner readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_NUMERIC_PREDICATES")
