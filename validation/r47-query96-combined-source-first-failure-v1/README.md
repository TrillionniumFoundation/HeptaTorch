# Combined query SOURCE preparation and first actual failure

The create-only control preparation completed in 5.126445441 seconds with exit 0 under its original 180-second / 2-GiB POSIX budget. All 166 controls, 110 parent files, original105/128 controller inverses and AST checks passed. This preparation did not run SOURCE models, compiler or native code.

The single subsequent SOURCE execution failed after 4.176818847 seconds with exit 1 under the original observed 180-second / 2-GiB systemd limits. Complete stdout is 637 bytes and stderr is empty. It stopped at the explicit owner identity assertion in QUERY96_COMBINED_INTEGRATION.py: the frozen directory specification uses the exact unit name scan3920v1_27, while the controller expected the full source member path. No new source index, cold build or native qualification was produced. The failed controller and specification remain in the separate immutable 183-file control package.

All source and process JSON files here are the original UTF-8 bytes. The command/dispatch/PTY files are exact retained orchestration records. A later correction must preserve this failure, explicitly map the one fixed unit name to its complete owner path and use new output and execution identities. Full physical composition preparation is required before the next complete SOURCE execution.
