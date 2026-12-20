# Energy ledger: chain

3 gates, 40 transmission gates, retractile clocking, pMOS bulk tied to VDDB, 3 steady cycles per run.

## Whole circuit, per cycle

| ramp | dissipated in devices and bias resistors | from the power clocks | from the other sources | balance |
|---:|---:|---:|---:|---:|
| 2 ns | 12.771 fJ | 12.645 fJ | +0.113 fJ | +0.013 fJ |
| 5 ns | 5.654 fJ | 5.482 fJ | +0.157 fJ | +0.015 fJ |
| 10 ns | 3.127 fJ | 2.945 fJ | +0.171 fJ | +0.011 fJ |
| 20 ns | 2.047 fJ | 1.886 fJ | +0.158 fJ | +0.004 fJ |
| 50 ns | 2.132 fJ | 1.996 fJ | +0.146 fJ | -0.010 fJ |

Fitted to E(T) = A/T + B + P*T: A = 24.59 fJ ns, B = 0.476 fJ, P = 0.0225 fJ/ns.

## By logic level

| level | gates | E at 2 ns (fJ) | E at 5 ns (fJ) | E at 10 ns (fJ) | E at 20 ns (fJ) | E at 50 ns (fJ) | gates Eq. 3 fits |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 11.398 | 5.076 | 2.818 | 1.836 | 1.868 | 2 of 2 |
| 2 | 1 | 1.373 | 0.578 | 0.309 | 0.212 | 0.264 | 1 of 1 |


"Other sources" are the fixed input levels and the bulk supply. "Balance" is what is dissipated minus what all sources deliver, and should be near zero.

## By gate, most energy at the slowest ramp first

| gate | level | phase | TGs | E at 2 ns (fJ) | E at 5 ns (fJ) | E at 10 ns (fJ) | E at 20 ns (fJ) | E at 50 ns (fJ) | A (fJ ns) | B (fJ) | P (fJ/ns) | Eq. 3 fits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| __t5 | 1 | 0 | 16 | 9.040 | 4.062 | 2.206 | 1.325 | 1.125 | 17.24 | 0.449 | 0.0059 | yes |
| __t6 | 1 | 0 | 16 | 2.358 | 1.014 | 0.612 | 0.510 | 0.743 | 4.61 | 0.029 | 0.0124 | yes |
| y | 2 | 1 | 8 | 1.373 | 0.578 | 0.309 | 0.212 | 0.264 | 2.74 | -0.002 | 0.0042 | yes |

E is what the gate's transmission gates and bias resistors dissipate per cycle. A gate whose B is a large share of its E at the slowest ramp is losing charge non-adiabatically: slowing the clock will not remove it. Where Eq. 3 does not fit (a negative term, or a residual over 5 percent of the mean), A, B and P are shown but do not mean what the equation says.
