                    counts = qualify_bf16_copy(report, ROOT, build, build_sha, directory, inputs)
                    require(counts["cases"] == 280 and counts["physical_replay"] is True,
                            "all independent BF16 conversion comparisons and physical replay are mandatory")
                    physical = inputs.bind(directory / "physical-qualification.json")
                    require(json.loads(physical) == counts, "complete BF16 byte and ownership readback agrees")
                    counts["physical_qualification"] = dict(path=name + "/physical-qualification.json",
                        bytes=len(physical), sha256=sha(physical), status="PASS_PHYSICAL_BF16_COPY")
