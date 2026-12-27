"""Time-domain check of the LM5122 boost design (peak current mode, forced PWM).

Models inductor current, output capacitor bank (polymer + ceramic), slope
compensation, type-2 error amplifier and cycle-by-cycle current limit.
Ideal switches with a lumped series resistance; EMI, dead time and thermal
behaviour are not modelled.
"""
import math
from concurrent.futures import ProcessPoolExecutor

import numpy as np

L, FSW = 6.8e-6, 9e9 / 45.3e3
RS, R_SERIES = 2e-3, 2.64e-3 + 2e-3 + 1.8e-3 + 2.0e-3  # DCR + Rs + RDS(on) hot + fuse and copper
C_POLY, ESR = 4 * 120e-6, 18e-3 / 4
C_CER = 2 * 2.5e-6                       # 2 x 4.7 uF, derated for 24 V bias (assumption)
RFB_T, RFB_B, VREF = 191e3, 10e3, 1.2
VCS_TH = 75e-3

def run(vin, i0, i1, rcomp=68.1e3, ccomp=22e-9, chf=100e-12, rslope=147e3, l=L, fsw=FSW,
        t_step=4e-3, t_end=9e-3, n=250):
    ts = 1 / fsw; dt = ts / n
    vo = VREF * (1 + RFB_T / RFB_B)
    slope = 6e9 / rslope                 # V/s at the PWM comparator
    d = 1 - vin / vo
    il = i0 * vo / vin; vc = vo; vcer = vo
    # start close to the steady state
    icmd = il + vin * d * ts / (2 * l)
    vcomp = 10 * RS * icmd + slope * d * ts
    v1 = vcomp                            # voltage on CCOMP
    out = []
    N = int(t_end / ts)
    for k in range(N):
        on = True; hi = -1e9; lo = 1e9; acc = 0.0; tdu = 1.0
        for j in range(n):
            t = (k * n + j) * dt
            io = i1 if t >= t_step else i0
            ramp = slope * j * dt
            if on and j * dt > 150e-9 and (10 * RS * il + ramp >= vcomp or il * RS >= VCS_TH):
                on = False; tdu = j / n
            if on and j > 0.95 * n: on = False; tdu = j / n
            vout = (vc / ESR + vcer / 1e-3 + (0 if on else il) - io) / (1 / ESR + 1 / 1e-3)
            il += dt * (vin - R_SERIES * il - (0 if on else vout)) / l
            vc += dt * (vout - vc) / ESR / C_POLY
            vcer += dt * (vout - vcer) / 1e-3 / C_CER
            # inverting error amplifier, summing node at VREF
            ifb = (VREF - vout) / RFB_T + VREF / RFB_B
            ir = (vcomp - v1) / rcomp
            vcomp += dt * (ifb - ir) / chf
            vcomp = min(max(vcomp, 0.0), 2.9 - 1.1)
            v1 += dt * ir / ccomp
            hi = max(hi, il); lo = min(lo, il); acc += vout
        out.append(((k + 1) * ts, acc / n, hi, lo, tdu))
    return np.array(out)

def loop(vin, io, rcomp=68.1e3, ccomp=22e-9, chf=100e-12, rslope=147e3, l=L, fsw=FSW):
    """Small-signal loop gain (Ridley sampled-data current loop)."""
    vo = VREF * (1 + RFB_T / RFB_B); dp = vin / vo; d = 1 - dp; r = vo / io; ts = 1 / fsw
    ri = 10 * RS; sn = vin / l * ri; se = 6e9 / rslope; mc = 1 + se / sn
    f = np.logspace(1, math.log10(fsw / 2), 40000); s = 2j * np.pi * f
    zc = (ESR + 1 / (s * C_POLY)); zc = 1 / (1 / zc + s * C_CER)
    zo = 1 / (1 / zc + 1 / r)
    q = 1 / (math.pi * (mc * dp - 0.5)); wn = math.pi * fsw
    fh = 1 / (1 + s / (wn * q) + (s / wn) ** 2)
    # vo/vc: controlled current D'*il, minus RHP zero term, constant-resistance load
    gdc = dp / ri
    k = 1 + zo / r
    g = gdc * (1 - s * l / (dp ** 2 * r)) * zo / k * fh
    zf = (rcomp + 1 / (s * ccomp)); zf = 1 / (1 / zf + s * chf)
    t = g * zf / RFB_T
    m = np.abs(t); ph = np.unwrap(np.angle(t))
    i = np.where(m < 1)[0][0]
    pm = 180 + math.degrees(ph[i])
    j = np.where(ph < -math.pi)[0]
    gm = -20 * math.log10(m[j[0]]) if len(j) else float('inf')
    return f[i], pm, gm, q

def step(case):
    """Load step: returns voltage before, largest deviation, time to 1 %, peak inductor current, final voltage."""
    o = run(*case); t = o[:, 0]
    before = o[(t > 3e-3) & (t < 4e-3)][:, 1].mean()
    post = o[t >= 4e-3]; dv = post[:, 1] - before
    late = [x for x, v in zip(post[:, 0], post[:, 1]) if abs(post[-1, 1] - v) > 0.24]
    settle = (late[-1] - 4e-3) * 1e3 if late else 0.0
    return case, before, dv[np.abs(dv).argmax()], settle, post[:, 2].max(), post[-1, 1]


if __name__ == '__main__':
    print('Small-signal loop')
    for v in (10, 12, 14):
        for io in (2, 10, 15):
            fc, pm, gm, q = loop(v, io)
            print(f'  Vin={v} V, Io={io:2d} A: fc={fc:5.0f} Hz, PM={pm:4.1f} deg, GM={gm:4.1f} dB')
    print('Load steps')
    cases = [(12, 1, 10), (12, 5, 10), (12, 10, 5), (12, 10, 15), (10, 5, 10), (10, 10, 15)]
    with ProcessPoolExecutor(3) as pool:
        for (v, a, b), v0, dv, ts, ipk, vend in pool.map(step, cases):
            print(f'  Vin={v} V, {a:2d} -> {b:2d} A: dV={dv:+.2f} V, settles in {ts:.1f} ms, peak IL={ipk:.1f} A, final {vend:.2f} V')
