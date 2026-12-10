# Fortran reference runs

## Reproduce

    reference/install_hvq.sh        # clone the pinned sources and build
    reference/run.sh lo-stable      # or nlo-stable, nlo-dilepton

## Results (13 TeV, mt = 172.5 GeV, PDF 325300, seed 352345, 100k events)

| Case | Cross section [pb] | Notes |
|---|---|---|
| lo-stable | 438.72 +- 0.35 | `LOevents 1` |
| nlo-stable | 686.53 +- 0.62 | negative weight fraction 0.13% |
| nlo-dilepton | 72.069 +- 0.065 | event weights; includes BR = (3 x 0.108)^2 |

## Plots

    source setup.sh
    python3 utils/lhe_reader.py reference/nlo-stable/pwgevents.lhe \
        reference/lo-stable/pwgevents.lhe --labels NLO LO -o plots/nlo_vs_lo
    python3 utils/lhe_reader.py reference/nlo-dilepton/pwgevents.lhe -o plots/dilepton
