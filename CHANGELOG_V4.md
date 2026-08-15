# Publication-ready v4.1 changelog

## Latest editorial revision

1. Retitled the paper **Maximal-Rank Squeezing from Rank-One Quenches: An Exact Spectral-Reachability Theorem for Gaussian Bosonic Systems**.
2. Removed the abstract-like opening paragraph from the Introduction. The Introduction now begins with the Gaussian-bosonic and Bloch--Messiah background, explains why localized controls are low rank in the Hamiltonian, places the result in the matrix-square-root and Bogoliubov literature, and only then states the exact finite-coupling support question and theorem.
3. Simplified the setup sentence to: the stiffness update $UU^T$ has rank $d:=\dim\ran U\le r$.

## Framing and scope retained from v4

4. The abstract states the main rank-one/full-rank finding and its exact assumptions directly.
5. The main theorem, rank-one consequence, degeneracy rule, cavity placement law, and conclusion consistently distinguish microscopic perturbation rank from squeezing-response rank.
6. The novelty claim remains qualified and limited to the exact finite-coupling kernel, range, and rank law and its stated consequences. The underlying Hamiltonian, Bogoliubov formalism, matrix-square-root derivative, Gramian, Cauchy kernel, and low-rank approximation literature are not claimed as new.
7. The paper explicitly separates exact algebraic support from channel strength, loss tolerance, experimental resolvability, and independent tunability.

## Validation and release support

8. The theorem, assumptions, proof, corollaries, cavity formula, numerical inputs, and machine-readable results are unchanged by the v4.1 editorial revision.
9. The deterministic examples and the 250-trial positive/negative stable-quench suite pass with zero rank or stability failures.
10. The manuscript reports a platform-robust residual bound of $2\times10^{-14}$; exact environment-specific values remain in `results/verification_results.json`.
11. The public repository is linked in the Data and Code Availability statement.
12. Automated checks cover source assembly, the complete manuscript audit, numerical-record consistency, local website assets, checksums, citation metadata, and accidental credential strings.
