#!/usr/bin/env python3
"""
The first file is the denominator of the ratio panel. Lepton observables are
added when every sample has exactly two charged leptons per event.
"""

import argparse
import itertools
from pathlib import Path

import awkward as ak
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pylhe

# name: (bins, low, high, x label, unit, log y)
OBSERVABLES = {
    "pt_top":      (50, 0, 500, r"$p_T(t)$", "GeV", True),
    "y_top":       (50, -3, 3, r"$y(t)$", "", False),
    "pt_antitop":  (50, 0, 500, r"$p_T(\bar t)$", "GeV", True),
    "m_ttbar":     (60, 300, 1500, r"$m(t\bar t)$", "GeV", True),
    "pt_ttbar":    (50, 0, 300, r"$p_T(t\bar t)$", "GeV", True),
    "y_ttbar":     (50, -3, 3, r"$y(t\bar t)$", "", False),
}
LEPTON_OBSERVABLES = {
    "pt_lep_lead":    (50, 0, 250, r"leading lepton $p_T$", "GeV", True),
    "pt_lep_sublead": (50, 0, 150, r"subleading lepton $p_T$", "GeV", True),
    "m_ll":           (50, 0, 400, r"$m(\ell\ell)$", "GeV", False),
    "dphi_ll":        (32, 0, np.pi, r"$|\Delta\phi(\ell\ell)|$", "rad", False),
    "angle_ll":       (32, 0, np.pi, r"opening angle $\ell\ell$ (lab)", "rad", False),
}


class Sample:
    """Observables and weights of one LHE file, normalised to a cross section in pb."""

    def __init__(self, path, label, max_events=None):
        self.label = label
        lhe = pylhe.LHEFile.fromfile(str(path))
        strategy = lhe.init.initInfo.weightingStrategy
        if abs(strategy) != 4:
            raise ValueError(f"{path}: weighting strategy {strategy} is not supported (need +-4)")
        events = pylhe.to_awkward(itertools.islice(lhe.events, max_events))
        self.nevents = len(events)

        # With strategy +-4 the mean event weight is the cross section.
        weights = ak.to_numpy(events.eventinfo.weight)
        self.weights = weights / self.nevents
        self.xsec = self.weights.sum()
        # integration result quoted in the <init> block
        process = lhe.init.procInfo[0]
        self.init_xsec, self.init_error = process.xSection, process.error
        self.neg_fraction = np.mean(weights < 0)

        self.values = self._top_observables(events.particles)
        self.values.update(self._lepton_observables(events.particles))

    @staticmethod
    def _top_observables(particles):
        top = particles[particles.id == 6].vector[:, 0]
        antitop = particles[particles.id == -6].vector[:, 0]
        ttbar = top + antitop
        values = {
            "pt_top": top.pt,
            "y_top": top.rapidity,
            "pt_antitop": antitop.pt,
            "m_ttbar": ttbar.mass,
            "pt_ttbar": ttbar.pt,
            "y_ttbar": ttbar.rapidity,
        }
        return {name: ak.to_numpy(v) for name, v in values.items()}

    @staticmethod
    def _lepton_observables(particles):
        is_lepton = (particles.status == 1) & (
            (abs(particles.id) == 11) | (abs(particles.id) == 13) | (abs(particles.id) == 15))
        leptons = particles[is_lepton]
        if not ak.all(ak.num(leptons) == 2):
            return {}
        order = ak.argsort(leptons.vector.pt, ascending=False)
        p4 = leptons.vector[order]
        lead, sublead = p4[:, 0], p4[:, 1]
        values = {
            "pt_lep_lead": lead.pt,
            "pt_lep_sublead": sublead.pt,
            "m_ll": (lead + sublead).mass,
            "dphi_ll": abs(lead.deltaphi(sublead)),
            "angle_ll": lead.deltaangle(sublead),
        }
        return {name: ak.to_numpy(v) for name, v in values.items()}

    def histogram(self, name, edges, normalise=False):
        """Differential cross section per bin and its statistical error."""
        values = self.values[name]
        content, _ = np.histogram(values, edges, weights=self.weights)
        sumw2, _ = np.histogram(values, edges, weights=self.weights**2)
        norm = np.diff(edges)
        if normalise:
            norm = norm * content.sum()
        return content / norm, np.sqrt(sumw2) / norm


def step_with_errors(ax, edges, content, error, **kwargs):
    line = ax.stairs(content, edges, **kwargs)
    centres = 0.5 * (edges[1:] + edges[:-1])
    ax.errorbar(centres, content, error, fmt="none", color=line.get_edgecolor(), linewidth=1)


def plot(samples, name, spec, outdir, normalise, formats):
    nbins, low, high, xlabel, unit, logy = spec
    edges = np.linspace(low, high, nbins + 1)
    histograms = [s.histogram(name, edges, normalise) for s in samples]

    ratio = len(samples) > 1
    fig, axes = plt.subplots(
        2 if ratio else 1, 1, sharex=True, squeeze=False, figsize=(6.4, 6 if ratio else 4.8),
        gridspec_kw={"height_ratios": [3, 1]} if ratio else None)
    main = axes[0, 0]

    for i, (sample, (content, error)) in enumerate(zip(samples, histograms)):
        step_with_errors(main, edges, content, error, label=sample.label, color=f"C{i}")
    if logy:
        main.set_yscale("log")
    per_unit = f" / {unit}" if unit else ""
    if normalise:
        main.set_ylabel(f"normalised{per_unit}")
    else:
        main.set_ylabel(f"d$\\sigma$ [pb{per_unit}]")
    main.legend(frameon=False)

    if ratio:
        lower = axes[1, 0]
        reference, reference_error = histograms[0]
        for i, (content, error) in enumerate(histograms[1:], start=1):
            with np.errstate(divide="ignore", invalid="ignore"):
                r = content / reference
                # samples treated as independent
                r_error = np.abs(r) * np.hypot(error / content, reference_error / reference)
            step_with_errors(lower, edges, r, r_error, color=f"C{i}")
        lower.axhline(1, color="grey", linewidth=0.8, linestyle="--")
        lower.set_ylabel(f"/ {samples[0].label}")

    axes[-1, 0].set_xlabel(f"{xlabel} [{unit}]" if unit else xlabel)
    axes[-1, 0].set_xlim(low, high)
    fig.tight_layout()
    for fmt in formats:
        fig.savefig(outdir / f"{name}.{fmt}", dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("files", nargs="+", type=Path, help="LHE files; the first is the reference")
    parser.add_argument("--labels", nargs="+", help="legend labels, one per file")
    parser.add_argument("-o", "--outdir", type=Path, default=Path("plots"))
    parser.add_argument("-n", "--max-events", type=int, help="read only the first N events")
    parser.add_argument("--normalise", action="store_true", help="compare shapes (unit area)")
    parser.add_argument("--formats", nargs="+", default=["png"], help="e.g. png pdf")
    args = parser.parse_args()

    labels = args.labels or [f.parent.name or f.stem for f in args.files]
    if len(labels) != len(args.files):
        parser.error("--labels needs one entry per file")

    samples = []
    for path, label in zip(args.files, labels):
        sample = Sample(path, label, args.max_events)
        print(f"{label}: {sample.nevents} events, sigma(events) = {sample.xsec:.5g} pb, "
              f"sigma(init) = {sample.init_xsec:.5g} +- {sample.init_error:.2g} pb, "
              f"negative weights {sample.neg_fraction:.2%}")
        samples.append(sample)

    observables = dict(OBSERVABLES)
    if all(name in s.values for s in samples for name in LEPTON_OBSERVABLES):
        observables.update(LEPTON_OBSERVABLES)

    args.outdir.mkdir(parents=True, exist_ok=True)
    for name, spec in observables.items():
        plot(samples, name, spec, args.outdir, args.normalise, args.formats)
    print(f"{len(observables)} plots written to {args.outdir}")


if __name__ == "__main__":
    main()
