# Step 0: Reference run and setup

**Goal:** a reproducible Fortran reference and an empty C++ project with one passing test.

## Reference
Commands and numbers are in [reference/README.md](../../reference/README.md).

- [x] Installer for the pinned sources: `reference/install_hvq.sh`.
- [x] Environment: `setup.sh` (LCG_110).
- [x] Build `pwhg_main`.
- [x] Reference runs: LO stable, NLO stable, NLO dileptonic.
- [x] Reference histograms from the LHE files, with `utils/lhe_reader.py`
      (commands in `reference/README.md`).
- [ ] Skim a `run.log` and match its stages to the call flow in the ROADMAP.

Notes:
- `bornonly 1` gives the LO cross section but events still get a POWHEG emission.
  `LOevents 1` gives pure Born events.
- LHE files are not committed; regenerate them with `run.sh`.

## C++ skeleton
- [ ] CMake project: one library, one app, one test.
- [ ] Choose a test framework.
- [x] `.gitignore` for build directories and the reference trees (versions are recorded
      in `reference/README.md`).
- [ ] Four-vector type: dot product, invariant mass, boosts, rotations.
- [ ] RNG wrapper.
