# Energy ledger: c17

2 gates, 22 transmission gates, 4phase clocking, pMOS bulk tied to VDDB, 3 steady cycles per run.

## Whole circuit, per cycle

| ramp | dissipated in devices and bias resistors | from the power clocks | from the other sources | balance |
|---:|---:|---:|---:|---:|
| 1 ns | 5.704 fJ | 5.642 fJ | +0.045 fJ | +0.017 fJ |
| 3 ns | 2.038 fJ | 1.928 fJ | +0.079 fJ | +0.030 fJ |
| 10 ns | 0.776 fJ | 0.687 fJ | +0.066 fJ | +0.023 fJ |
| 30 ns | 0.706 fJ | 0.657 fJ | +0.043 fJ | +0.006 fJ |
| 100 ns | 1.631 fJ | 1.553 fJ | +0.095 fJ | -0.017 fJ |

Fitted to E(T) = A/T + B + P*T: A = 5.61 fJ ns, B = 0.085 fJ, P = 0.0148 fJ/ns.

## By logic level

| level | gates | E at 1 ns (fJ) | E at 3 ns (fJ) | E at 10 ns (fJ) | E at 30 ns (fJ) | E at 100 ns (fJ) | gates Eq. 3 fits |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 5.704 | 2.038 | 0.776 | 0.706 | 1.631 | 2 of 2 |


"Other sources" are the fixed input levels and the bulk supply. "Balance" is what is dissipated minus what all sources deliver, and should be near zero.

## By gate, most energy at the slowest ramp first

| gate | level | phase | TGs | E at 1 ns (fJ) | E at 3 ns (fJ) | E at 10 ns (fJ) | E at 30 ns (fJ) | E at 100 ns (fJ) | A (fJ ns) | B (fJ) | P (fJ/ns) | Eq. 3 fits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 22gat | 1 | 0 | 10 | 2.879 | 1.029 | 0.394 | 0.360 | 0.827 | 2.83 | 0.046 | 0.0075 | yes |
| 23gat | 1 | 0 | 12 | 2.824 | 1.009 | 0.381 | 0.346 | 0.804 | 2.78 | 0.040 | 0.0073 | yes |

E is what the gate's transmission gates and bias resistors dissipate per cycle. A gate whose B is a large share of its E at the slowest ramp is losing charge non-adiabatically: slowing the clock will not remove it. Where Eq. 3 does not fit (a negative term, or a residual over 5 percent of the mean), A, B and P are shown but do not mean what the equation says.
