# Energy ledger: chain

3 gates, 40 transmission gates, 4phase clocking, pMOS bulk floating, as generated, 3 steady cycles per run.

## Whole circuit, per cycle

| ramp | dissipated in devices and bias resistors | from the power clocks | from the other sources | balance |
|---:|---:|---:|---:|---:|
| 2 ns | 15.102 fJ | 15.650 fJ | -0.564 fJ | +0.017 fJ |
| 5 ns | 9.410 fJ | 9.986 fJ | -0.594 fJ | +0.018 fJ |
| 10 ns | 7.543 fJ | 8.186 fJ | -0.650 fJ | +0.007 fJ |
| 20 ns | 6.930 fJ | 7.657 fJ | -0.722 fJ | -0.006 fJ |
| 50 ns | 7.542 fJ | 8.377 fJ | -0.802 fJ | -0.033 fJ |

Fitted to E(T) = A/T + B + P*T: A = 19.65 fJ ns, B = 5.220 fJ, P = 0.0383 fJ/ns.

## By logic level

| level | gates | E at 2 ns (fJ) | E at 5 ns (fJ) | E at 10 ns (fJ) | E at 20 ns (fJ) | E at 50 ns (fJ) | gates Eq. 3 fits |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 7.669 | 3.373 | 2.061 | 1.676 | 2.116 | 2 of 2 |
| 2 | 1 | 7.433 | 6.036 | 5.482 | 5.254 | 5.427 | 1 of 1 |


"Other sources" are the fixed input levels and the bulk supply. "Balance" is what is dissipated minus what all sources deliver, and should be near zero.

## By gate, most energy at the slowest ramp first

| gate | level | phase | TGs | E at 2 ns (fJ) | E at 5 ns (fJ) | E at 10 ns (fJ) | E at 20 ns (fJ) | E at 50 ns (fJ) | A (fJ ns) | B (fJ) | P (fJ/ns) | Eq. 3 fits |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| y | 2 | 1 | 8 | 7.433 | 6.036 | 5.482 | 5.254 | 5.427 | 5.07 | 4.906 | 0.0080 | yes |
| __t5 | 1 | 0 | 16 | 6.090 | 2.629 | 1.505 | 1.091 | 1.221 | 11.76 | 0.182 | 0.0160 | yes |
| __t6 | 1 | 0 | 16 | 1.579 | 0.744 | 0.556 | 0.585 | 0.895 | 2.82 | 0.132 | 0.0143 | yes |

E is what the gate's transmission gates and bias resistors dissipate per cycle. A gate whose B is a large share of its E at the slowest ramp is losing charge non-adiabatically: slowing the clock will not remove it. Where Eq. 3 does not fit (a negative term, or a residual over 5 percent of the mean), A, B and P are shown but do not mean what the equation says.
