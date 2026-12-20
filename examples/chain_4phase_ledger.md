# Energy ledger: chain

3 gates, 40 transmission gates, 4phase clocking, pMOS bulk tied to VDDB, 3 steady cycles per run.

## Whole circuit, per cycle

| ramp | dissipated in devices and bias resistors | from the power clocks | from the other sources | balance |
|---:|---:|---:|---:|---:|
| 2 ns | 23.139 fJ | 22.960 fJ | +0.163 fJ | +0.017 fJ |
| 5 ns | 14.792 fJ | 14.574 fJ | +0.200 fJ | +0.019 fJ |
| 10 ns | 11.669 fJ | 11.466 fJ | +0.187 fJ | +0.016 fJ |
| 20 ns | 10.203 fJ | 10.052 fJ | +0.152 fJ | -0.001 fJ |
| 50 ns | 10.043 fJ | 9.830 fJ | +0.213 fJ | -0.000 fJ |

Fitted to E(T) = A/T + B + P*T: A = 29.06 fJ ns, B = 8.657 fJ, P = 0.0148 fJ/ns.

## By logic level

| level | gates | E at 2 ns (fJ) | E at 5 ns (fJ) | E at 10 ns (fJ) | E at 20 ns (fJ) | E at 50 ns (fJ) | gates Eq. 3 fits |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 12.310 | 5.483 | 2.953 | 1.762 | 1.516 | 2 of 2 |
| 2 | 1 | 10.829 | 9.309 | 8.715 | 8.440 | 8.527 | 1 of 1 |


"Other sources" are the fixed input levels and the bulk supply. "Balance" is what is dissipated minus what all sources deliver, and should be near zero.

## By gate, most energy at the slowest ramp first

| gate | level | phase | TGs | E at 2 ns (fJ) | E at 5 ns (fJ) | E at 10 ns (fJ) | E at 20 ns (fJ) | E at 50 ns (fJ) | A (fJ ns) | B (fJ) | P (fJ/ns) | Eq. 3 fits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| y | 2 | 1 | 8 | 10.829 | 9.309 | 8.715 | 8.440 | 8.527 | 5.43 | 8.123 | 0.0055 | yes |
| __t5 | 1 | 0 | 16 | 9.660 | 4.318 | 2.297 | 1.294 | 0.927 | 18.47 | 0.468 | 0.0010 | yes |
| __t6 | 1 | 0 | 16 | 2.650 | 1.165 | 0.656 | 0.468 | 0.588 | 5.15 | 0.066 | 0.0083 | yes |

E is what the gate's transmission gates and bias resistors dissipate per cycle. A gate whose B is a large share of its E at the slowest ramp is losing charge non-adiabatically: slowing the clock will not remove it. Where Eq. 3 does not fit (a negative term, or a residual over 5 percent of the mean), A, B and P are shown but do not mean what the equation says.
