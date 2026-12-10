#pragma once
// Description of a FourVector. 
// Author: Carlos Vico

#include <cmath>
#include <cstdio>

// Consider the FourVector ordering from Powheg: Energy, momentum
template <typename Real> struct FourVector { Real E, px, py, pz; };

// Declare functions defined for FourVectors: sum, dot product, invariant mass, and boost operations

template <typename Real>
FourVector<Real> sum(const FourVector<Real>& FV1, const FourVector<Real>& FV2) {
    return {FV1.E + FV2.E, FV1.px + FV2.px, FV1.py + FV2.py, FV1.pz + FV2.pz};
}
