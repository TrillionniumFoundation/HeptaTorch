                    source = fixtures.half47()
                    proof = qualify_half47(report, ROOT, build, build_sha, directory,
                        source["source"], source["root"], inputs, execution)
                    counts = save_physical_qualification(name, proof, build_sha, directory, inputs)
