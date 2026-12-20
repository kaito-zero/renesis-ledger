#!/usr/bin/env python3
"""Per-gate energy ledger for a RENESIS --spice-gen deck, measured in SPICE.

The paper's per-cycle model (Eq. 3) is

    E(T) = A / T  +  B  +  P * T

an adiabatic term that falls with the ramp time T, a flat non-adiabatic
residue B, and leakage. This tool measures all three for every gate of a
generated deck, on real devices, so the model can be checked gate by gate
rather than only in total.

How:

  1. The deck's stub models are replaced by sky130_fd_pr devices at the sizing
     the technology file was extracted at, c_out is put on every primary
     output rail as the model bills it, and the pMOS bulk is tied to VDDB
     (see "The bulk" below).
  2. Every transmission gate gets a zero-volt probe on each of its five
     terminals. The power into an instance is the sum of terminal voltage
     times terminal current; over whole cycles the energy it stores comes
     back, so the integral is what that instance dissipated. Summed over a
     gate's instances, plus the bias resistors on its rails, that is where the
     gate's heat is.
  3. The deck is run at several ramp times and E = A/T + B + P*T is fitted
     for each gate and for the whole circuit.
  4. The energy every other source delivers (the fixed input levels and the
     bulk supply) is measured too, so the report can show that what is
     dissipated equals what all sources deliver.

The bulk: in the generated deck the pMOS bulk is written as VDDB inside the
RNS_TG subcircuit, which is not a port, so ngspice makes it a separate
floating node in every instance. --float-bulk keeps it that way, to compare
with measurements taken on the deck as generated.

usage:
  ledger.py DECK.sp [--ramps 2,5,10,20,50] [--cycles 3] [--clock 4phase|retractile]
                    [--float-bulk] [--lib sky130.lib.spice] [--out DIR] [--jobs 2]

Writes DIR/ledger.csv (one row per gate) and DIR/ledger.md (a report), and
prints the report. Needs python3 with numpy, ngspice and the SKY130 models.
"""
import argparse, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

VDD = 1.8
# The output load the technology file bills (tgate_sky130.json).
C_OUT = 1.68        # fF, sky130_fd_sc_hd__dfxtp_1 D pin
BASE_RAMP = 10.0    # ns, the ramp the generated decks are written for

TG_PROBED = """.subckt RNS_TG a b t f
VPA a ai 0
VPB b bi 0
VPT t ti 0
VPF f fi 0
VPK VDDB ki 0
XMN ai ti bi 0 sky130_fd_pr__nfet_01v8 w=1.0 l=0.15
XMP ai fi bi ki sky130_fd_pr__pfet_01v8 w=2.0 l=0.15
.ends"""


def parse(deck):
    """Gates with their phase and instances, and the primary output rails."""
    gates, cur = [], None
    for line in deck.splitlines():
        m = re.match(r'^\* ---- node (\S+) \(phase (\d+)\)', line)
        if m:
            cur = {'name': m.group(1), 'phase': int(m.group(2)), 'inst': []}
            gates.append(cur)
            continue
        if cur is not None and line.startswith('X') and line.rstrip().endswith('RNS_TG'):
            cur['inst'].append(line.split())
    po = re.search(r'^\* primary outputs: (.*)$', deck, flags=re.M)
    outputs = {r for pair in po.group(1).split() for r in pair.split('/')} if po else set()
    # The generated deck ties some rails to ground through large resistors so
    # no node floats; they leak, and that leak is part of the P term.
    resistors = re.findall(r'^(R\S+) (\S+) 0 (\S+)$', deck, flags=re.M)
    for g in gates:
        g['nodes'] = sorted({n for inst in g['inst'] for n in inst[1:3] if not n.startswith('PHI')})
    # Logic level: 1 for a gate fed only by primary inputs, else one more than
    # the deepest gate that drives its controls.
    rail_of = {f'{g["name"]}_{side}': g for g in gates for side in 'TF'}
    def level(g, seen=()):
        if 'level' not in g:
            drivers = {id(rail_of[n]): rail_of[n] for inst in g['inst'] for n in inst[3:5] if n in rail_of}
            g['level'] = 1 + max((level(d) for d in drivers.values() if d is not g), default=0)
        return g['level']
    for g in gates:
        level(g)
    return gates, outputs, resistors


def waveform(clock, i, n, ramp, ncyc):
    """PWL for phase i, the period, and the time phase i starts rising in the
    last cycle."""
    pts = ['0n 0']
    if clock == 'retractile':
        R, period = ramp, (2 * n + 1) * ramp
        for c in range(ncyc + 2):
            b = c * period
            pts += [f'{b + i * R:.5g}n 0', f'{b + (i + 1) * R:.5g}n {VDD}',
                    f'{b + (2 * n - 1 - i) * R:.5g}n {VDD}', f'{b + (2 * n - i) * R:.5g}n 0']
        rise = (ncyc + 1) * period + i * R
        # the top level rises and falls back to back: drop repeated times
        keep, last = [], None
        for p in pts:
            t = p.split()[0]
            if t != last:
                keep.append(p)
            last = t
        pts = keep
    else:
        k = ramp / BASE_RAMP
        period = 40 * k
        for c in range(ncyc + 2):
            t0 = (c * 40 + i * 10) * k
            pts += ([] if t0 == 0 else [f'{t0:.5g}n 0']) + [
                f'{t0 + 10 * k:.5g}n {VDD}', f'{t0 + 20 * k:.5g}n {VDD}', f'{t0 + 30 * k:.5g}n 0']
        rise = (ncyc + 1) * period + i * 10 * k
    return 'PWL(' + ' '.join(pts) + ')', period, rise


def build(deck, gates, outputs, resistors, ramp, ncyc, clock, lib, float_bulk):
    n = 4 if clock == '4phase' else max(g['phase'] for g in gates) + 1
    waves = [waveform(clock, i, n, ramp, ncyc) for i in range(n)]
    period = waves[0][1]
    ta, tb = 2 * period, (ncyc + 2) * period

    s = re.sub(r'\.model [NP]STUB.*\n', '', deck)
    s = re.sub(r'^\.subckt RNS_TG a b t f\n.*?^\.ends\n', TG_PROBED + '\n', s, flags=re.M | re.S)
    head = f'.lib {lib} tt\n' + ('' if float_bulk else '.global VDDB\n')
    s = s.replace('* transmission gate', head + '* transmission gate', 1)
    for i in range(4):
        new = f'VPHI{i} PHI{i} 0 {waves[i][0]}' if i < n else f'VPHI{i} PHI{i} 0 0'
        s = re.sub(rf'^VPHI{i} PHI{i} 0 .*$', new, s, flags=re.M)
    s = re.sub(r'^\.tran .*$', '', s, flags=re.M)
    s = re.sub(r'^\.control.*?^\.end\s*$', '', s, flags=re.M | re.S)

    meas = ['let pc = ' + ' + '.join(f'v(PHI{i})*i(VPHI{i})' for i in range(n)),
            f'meas tran eclk integ pc from={ta:.5g}n to={tb:.5g}n',
            'echo CLOCKS $&eclk']
    for j, g in enumerate(gates):
        for inst in g['inst']:
            x = inst[0].lower()
            terms = ' + '.join(f'v({x}.{t}i)*i(v.{x}.vp{t})' for t in 'abtfk')
            meas += [f'let p_{x} = {terms}',
                     f'meas tran e_{x} integ p_{x} from={ta:.5g}n to={tb:.5g}n',
                     f'echo DEV {j} $&e_{x}']
    others = [m for m in re.findall(r'^(V\S+) (\S+) 0 ', s, flags=re.M) if not m[0].startswith('VPHI')]
    if others:
        meas += ['let po = ' + ' + '.join(f'v("{n}")*i({v})' for v, n in others),
                 f'meas tran eoth integ po from={ta:.5g}n to={tb:.5g}n', 'echo OTHERS $&eoth']
    owner = {node: j for j, g in enumerate(gates) for node in g['nodes']}
    for name, node, val in resistors:
        r = float(re.sub(r'[Gg]$', 'e9', re.sub(r'[Mm]eg$', 'e6', val)))
        meas += [f'let pr_{name} = v("{node}")*v("{node}")/{r:g}',
                 f'meas tran er_{name} integ pr_{name} from={ta:.5g}n to={tb:.5g}n',
                 f'echo RES {owner.get(node, -1)} $&er_{name}']
    loads = '\n'.join(f'CL_{r} {r} 0 {C_OUT}f' for r in sorted(outputs))
    return (s.rstrip() + '\n' + loads + f"""
.option rshunt=1e12 method=gear reltol=0.003
.tran {ramp / 100:.4g}n {tb:.5g}n
.control
run
""" + '\n'.join(meas) + '\nquit\n.endc\n.end\n')


def run(path, reuse=False):
    log = path[:-3] + '.log'
    if reuse and os.path.exists(log) and open(log).read().count('CLOCKS '):
        out = open(log).read()
    else:
        out = subprocess.run(['ngspice', '-b', path], capture_output=True, text=True).stdout
        open(log, 'w').write(out)
    m = re.search(r'^CLOCKS (\S+)$', out, flags=re.M)
    if not m:
        sys.exit(f'ngspice produced no results for {path}; see {path[:-3]}.log')
    dev, res, node = {}, {}, {}
    for j, e in re.findall(r'^DEV (\d+) (\S+)$', out, flags=re.M):
        dev[int(j)] = dev.get(int(j), 0.0) + float(e)
    for j, e in re.findall(r'^RES (-?\d+) (\S+)$', out, flags=re.M):
        res[int(j)] = res.get(int(j), 0.0) + float(e)
    o = re.search(r'^OTHERS (\S+)$', out, flags=re.M)
    return -float(m.group(1)), dev, res, node, -float(o.group(1)) if o else 0.0


def fit(T, E):
    """Least squares for E = A/T + B + P*T: A in fJ ns, B in fJ, P in fJ/ns,
    and whether Eq. 3 describes the data: all three terms non-negative and the
    residual under 5 percent of the mean."""
    M = np.column_stack([1 / T, np.ones_like(T), T])
    (a, b, p), *_ = np.linalg.lstsq(M, E, rcond=None)
    resid = np.sqrt(np.mean((M @ np.array([a, b, p]) - E) ** 2))
    tol = 0.01 * np.max(np.abs(E))
    ok = a > -tol * T.min() and b > -tol and p > -tol / T.max() and resid < 0.05 * np.mean(np.abs(E))
    return a, b, p, bool(ok)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('deck')
    ap.add_argument('--ramps', default='2,5,10,20,50')
    ap.add_argument('--cycles', type=int, default=3)
    ap.add_argument('--clock', choices=['4phase', 'retractile'], default='4phase')
    ap.add_argument('--float-bulk', action='store_true')
    ap.add_argument('--lib', default=os.environ.get(
        'SKY130_LIB', os.path.expanduser('~/.ciel/sky130A/libs.tech/ngspice/sky130.lib.spice')))
    ap.add_argument('--out', default='ledger-out')
    ap.add_argument('--jobs', type=int, default=2)
    ap.add_argument('--reuse', action='store_true', help='read existing ngspice logs instead of rerunning')
    args = ap.parse_args()

    deck = open(args.deck).read()
    gates, outputs, resistors = parse(deck)
    if not gates:
        sys.exit('no "* ---- node" blocks found: is this a --spice-gen deck?')
    ramps = sorted(float(r) for r in args.ramps.split(','))
    os.makedirs(args.out, exist_ok=True)
    name = os.path.splitext(os.path.basename(args.deck))[0]
    tag = args.clock + ('_floatbulk' if args.float_bulk else '')

    paths = []
    for r in ramps:
        p = os.path.join(args.out, f'{name}_{tag}_{r:g}ns.sp')
        open(p, 'w').write(build(deck, gates, outputs, resistors, r, args.cycles, args.clock, args.lib, args.float_bulk))
        paths.append(p)
    with ThreadPoolExecutor(args.jobs) as pool:
        results = list(pool.map(lambda p: run(p, args.reuse), paths))

    T = np.array(ramps)
    clocks = np.array([res[0] / args.cycles * 1e15 for res in results])
    others = np.array([res[4] / args.cycles * 1e15 for res in results])
    orphan = np.array([res[2].get(-1, 0.0) / args.cycles * 1e15 for res in results])
    rows = []
    for j, g in enumerate(gates):
        E = np.array([(r[1][j] + r[2].get(j, 0.0)) / args.cycles * 1e15 for r in results])
        a, b, p, ok = fit(T, E)
        rows.append(dict(gate=g['name'], phase=g['phase'], level=g['level'], devices=len(g['inst']),
                         E=E, A=a, B=b, P=p, ok=ok))
    total = sum(r['E'] for r in rows) + orphan
    tA, tB, tP, tok = fit(T, total)

    with open(os.path.join(args.out, f'{name}_{tag}_ledger.csv'), 'w') as f:
        f.write('gate,level,phase,devices,' + ','.join(f'E_{r:g}ns_fJ' for r in ramps)
                + ',A_fJns,B_fJ,P_fJ_per_ns,fits_eq3\n')
        for r in rows:
            f.write(f'{r["gate"]},{r["level"]},{r["phase"]},{r["devices"]},' + ','.join(f'{x:.4f}' for x in r['E'])
                    + f',{r["A"]:.4f},{r["B"]:.4f},{r["P"]:.5f},{"yes" if r["ok"] else "no"}\n')

    bulk = 'floating, as generated' if args.float_bulk else 'tied to VDDB'
    L = [f'# Energy ledger: {name}', '',
         f'{len(gates)} gates, {sum(r["devices"] for r in rows)} transmission gates, {args.clock} clocking, '
         f'pMOS bulk {bulk}, {args.cycles} steady cycles per run.', '',
         '## Whole circuit, per cycle', '',
         '| ramp | dissipated in devices and bias resistors | from the power clocks | from the other sources | balance |',
         '|---:|---:|---:|---:|---:|']
    for i, r in enumerate(ramps):
        bal = total[i] - clocks[i] - others[i]
        L.append(f'| {r:g} ns | {total[i]:.3f} fJ | {clocks[i]:.3f} fJ | {others[i]:+.3f} fJ | {bal:+.3f} fJ |')
    if tok:
        L += ['', f'Fitted to E(T) = A/T + B + P*T: A = {tA:.2f} fJ ns, B = {tB:.3f} fJ, P = {tP:.4f} fJ/ns.', '']
    else:
        L += ['', 'E(T) = A/T + B + P*T does not describe the whole circuit: the least-squares fit gives '
              f'A = {tA:.1f} fJ ns, B = {tB:.1f} fJ, P = {tP:.3f} fJ/ns, with a term negative or a residual over '
              '5 percent. The loss is not adiabatic plus a constant.', '']
    nofit = [r for r in rows if not r['ok']]
    L += ['## By logic level', '',
          '| level | gates | ' + ' | '.join(f'E at {r:g} ns (fJ)' for r in ramps) + ' | gates Eq. 3 fits |',
          '|---:|---:|' + '---:|' * len(ramps) + '---:|']
    for lv in sorted({r['level'] for r in rows}):
        grp = [r for r in rows if r['level'] == lv]
        L.append(f'| {lv} | {len(grp)} | ' + ' | '.join(f'{x:.3f}' for x in sum(r['E'] for r in grp))
                 + f' | {sum(r["ok"] for r in grp)} of {len(grp)} |')
    L += ['',
          '', '"Other sources" are the fixed input levels and the bulk supply. "Balance" is what is dissipated '
          'minus what all sources deliver, and should be near zero.', '',
          '## By gate, most energy at the slowest ramp first', '',
          '| gate | level | phase | TGs | ' + ' | '.join(f'E at {r:g} ns (fJ)' for r in ramps)
          + ' | A (fJ ns) | B (fJ) | P (fJ/ns) | Eq. 3 fits |',
          '|---|---:|---:|---:|' + '---:|' * len(ramps) + '---:|---:|---:|---|']
    for r in sorted(rows, key=lambda r: -r['E'][-1]):
        L.append(f'| {r["gate"]} | {r["level"]} | {r["phase"]} | {r["devices"]} | '
                 + ' | '.join(f'{x:.3f}' for x in r['E'])
                 + f' | {r["A"]:.2f} | {r["B"]:.3f} | {r["P"]:.4f} | {"yes" if r["ok"] else "no"} |')
    L += ['', 'E is what the gate\'s transmission gates and bias resistors dissipate per cycle. A gate whose B '
          'is a large share of its E at the slowest ramp is losing charge non-adiabatically: slowing the '
          'clock will not remove it. Where Eq. 3 does not fit (a negative term, or a residual over 5 percent '
          'of the mean), A, B and P are shown but do not mean what the equation says.']
    if nofit:
        L += ['', f'Eq. 3 does not fit {len(nofit)} of {len(rows)} gates.']
    report = '\n'.join(L) + '\n'
    open(os.path.join(args.out, f'{name}_{tag}_ledger.md'), 'w').write(report)
    print(report)


if __name__ == '__main__':
    main()
