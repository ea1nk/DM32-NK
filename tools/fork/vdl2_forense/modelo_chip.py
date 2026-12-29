#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 EA1NK
"""VDL2 por discriminador FM, en simulacion y sin radio: un modelo del chip (filtro de FI, limitador-discriminador a
una tasa interna, recorte de desviacion duro o blando, el paso bajo de audio medido, 32 kHz) y, sobre su salida, dos
detectores: la integral del simbolo (lo que hace experimental/vdl2/vdl2_rx.h) y un Viterbi de plantillas de forma por
terna de pasos, con el sentido de cada media vuelta aprendido, entrenado con la propia simulacion (el mejor caso: el
modelo exacto y todo el entrenamiento que se quiera). Mide el error de simbolo por tipo de salto. La pregunta que
contesta: si la forma del pulso que deja un recorte distingue un salto de 180 grados de uno de 135, aunque su integral
no lo haga. Resultado (docs/vdl2-limites.md): no lo bastante.

  python3 tools/fork/vdl2_forense/modelo_chip.py [--clip-khz 7] [--if-khz 6] [--disc-rate 64000] [--snr 25]
                                                 [--train 60] [--test 20] [--nsym 400] [--soft]

Sin --clip-khz el modelo es lineal (los dos detectores aciertan). Usa bursts.py para el pulso de la norma.
"""
import argparse
import os
import sys

import numpy as np
from scipy import signal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bursts  # noqa: E402

SYM = 10500.0
FS32 = 32000.0
UNIT = bursts.UNIT          # cuentas por 45 grados por muestra de 32 kHz
SPS = 64 / 21               # muestras de 32 kHz por simbolo
STEP_HZ = SYM / 8           # 1 paso (45 grados) por simbolo = 1312.5 Hz


def steps_random(rng, n, p180=None):
    if p180 is None:
        return rng.integers(-3, 5, n)
    s = rng.integers(-3, 4, n)
    m = rng.random(n) < p180
    s[m] = 4
    return s


def chip(steps, rng, fs_hi, snr_db, if_khz, clip_khz, disc_rate, aud_khz, t0, soft=False):
    """Discriminador del chip a 32 kHz, en cuentas del decodificador, para la secuencia de pasos.
    fs_hi: tasa de simulacion; disc_rate: tasa interna del discriminador (wrap a +-disc_rate/2);
    clip_khz: recorte de desviacion (None = ninguno); aud_khz: paso bajo de audio (biquad, Q 0.6); t0: desfase (simb)"""
    n = len(steps)
    t = np.arange(0, n + 2, SYM / fs_hi) - 1.0 + t0
    z = bursts.envelope(steps, t)
    sig = np.mean(np.abs(z[np.abs(z) > 0.3]) ** 2)
    if snr_db is not None:
        n0 = sig / 10 ** (snr_db / 10) * (fs_hi / 25e3)   # SNR referida al canal de 25 kHz
        z = z + np.sqrt(n0 / 2) * (rng.standard_normal(len(z)) + 1j * rng.standard_normal(len(z)))
    if if_khz:
        b = signal.firwin(201, if_khz * 1e3, fs=fs_hi)
        z = np.convolve(z, b, 'same')
    # limitador-discriminador a la tasa interna
    dec = max(1, int(round(fs_hi / disc_rate)))
    zi = z[::dec]
    fr = fs_hi / dec            # la tasa interna real del modelo (fs_hi / entero)
    f = np.angle(zi[1:] * np.conj(zi[:-1])) * fr / (2 * np.pi)       # Hz, wrap en +-fr/2
    if clip_khz:
        C = clip_khz * 1e3
        f = C * np.tanh(f / C) if soft else np.clip(f, -C, C)
    # audio: paso bajo y remuestreo a 32 kHz
    if aud_khz:
        w = 2 * np.pi * aud_khz * 1e3 / fr; q = 0.6; al = np.sin(w) / (2 * q); c = np.cos(w)
        b = np.array([(1 - c) / 2, 1 - c, (1 - c) / 2]) / (1 + al); a = np.array([1, -2 * c / (1 + al), (1 - al) / (1 + al)])
        f = signal.filtfilt(b, a, f)   # fase cero: el receptor vuelve a sincronizar de todos modos
    m32 = int(len(f) * FS32 / fr)
    if abs(fr / FS32 - round(fr / FS32)) < 1e-9:
        f32 = signal.resample_poly(f, 1, int(round(fr / FS32)))
    else:
        f32 = np.interp(np.arange(m32) * fr / FS32, np.arange(len(f)), f)
    counts = UNIT * 8 * f32 / FS32          # cuentas por muestra de 32 kHz
    # instante (simbolos) del centro de la muestra k: la secuencia empieza en t=-1+t0
    tk = -1.0 + t0 + (np.arange(len(counts)) * (fr / FS32) + 0.5) / fr * SYM
    return counts, tk


def phase_at(counts, tk, times):
    P = np.concatenate([[0.0], np.cumsum(counts)])
    tP = np.concatenate([[tk[0] - 0.5 / FS32 * SYM], tk + 0.5 / FS32 * SYM])
    return np.interp(times, tP, P)


def integral_steps(counts, tk, js):
    return (phase_at(counts, tk, js) - phase_at(counts, tk, js - 1)) / UNIT


def wrap(x):
    y = (x + 4) % 8 - 4
    return np.where(y <= -4 + 1e-9, y + 8, y)


def decide(est):
    d = np.round(wrap(est))
    return np.where(d == -4, 4, d)


GRID = np.linspace(-1.0, 1.0, 9)      # instantes (simbolos) alrededor de la transicion para la forma


def features(counts, tk, js):
    """Forma del discriminador alrededor de la transicion a cada simbolo j (centrada en j - 0.5)"""
    P = None
    out = np.empty((len(js), len(GRID)))
    for i, j in enumerate(js):
        out[i] = np.interp(j - 0.5 + GRID, tk, counts)
    return out / UNIT * SPS      # pasos por simbolo


VALS = np.array([-4, -3, -2, -1, 0, 1, 2, 3, 4])
NV = len(VALS)
IDX = {v: i for i, v in enumerate(VALS)}


def canon(s):
    s = np.asarray(s).copy()
    s[s == -4] = 4
    return s


def signed(steps, js, est):
    """Los pasos con el sentido real de cada media vuelta (el signo de su integral)"""
    s = np.asarray(steps).copy()
    s[s == -4] = 4
    for i, j in enumerate(js):
        if s[j] == 4 and est[i] < 0:
            s[j] = -4
    return s


def train_templates(feats, steps, js):
    """Plantilla media por (s[j-1], s[j], s[j+1]); steps ya con el sentido de las medias vueltas"""
    T = np.zeros((NV, NV, NV, len(GRID))); N = np.zeros((NV, NV, NV))
    s = np.asarray(steps)
    for i, j in enumerate(js):
        a, b, c = IDX[s[j - 1]], IDX[s[j]], IDX[s[j + 1]]
        T[a, b, c] += feats[i]; N[a, b, c] += 1
    # triples sin datos: media por (b) solo
    Tb = np.zeros((NV, len(GRID))); Nb = np.zeros(NV)
    for b in range(NV):
        Tb[b] = T[:, b, :].sum((0, 1)); Nb[b] = N[:, b, :].sum()
    for a in range(NV):
        for b in range(NV):
            for c in range(NV):
                if N[a, b, c] >= 3:
                    T[a, b, c] /= N[a, b, c]
                else:
                    T[a, b, c] = Tb[b] / max(Nb[b], 1)
    return T


def viterbi(feats, T):
    """Estados (s[j-1], s[j]); metrica de rama ||feat_j - T[s[j-1], s[j], s[j+1]]||^2"""
    n = len(feats)
    INF = 1e30
    cost = np.zeros((NV, NV))    # cualquier estado inicial
    back = np.zeros((n, NV, NV), int)
    for i in range(n):
        # transicion de (a,b) a (b,c) con observacion feat_i ~ T[a,b,c]
        d = ((T - feats[i]) ** 2).sum(-1)            # (a,b,c)
        tot = cost[:, :, None] + d                   # (a,b,c)
        best_a = tot.argmin(0)                       # (b,c)
        back[i] = best_a
        cost = tot.min(0)                            # nuevo coste de (b,c)
    b, c = np.unravel_index(cost.argmin(), cost.shape)
    seq = [c]
    for i in range(n - 1, -1, -1):
        a = back[i][b, c]
        seq.append(b)
        b, c = a, b
    seq = seq[::-1]            # s[0..n] : seq tiene n+1 (estado inicial (a,b) + c por paso)
    return VALS[np.array(seq[:-1])]  # s[j] para cada observacion j


def ser(true, est, mask=None):
    t = canon(true); e = canon(est)
    err = t != e
    if mask is not None:
        err = err[mask]
    return 100 * err.mean() if len(err) else float('nan')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--snr', type=float, default=25)
    ap.add_argument('--if-khz', type=float, default=10)
    ap.add_argument('--clip-khz', type=float, default=None)
    ap.add_argument('--disc-rate', type=float, default=320000)
    ap.add_argument('--aud-khz', type=float, default=9.5)
    ap.add_argument('--fs-hi', type=float, default=320000)
    ap.add_argument('--soft', action='store_true', help='recorte blando (tanh) en vez de duro')
    ap.add_argument('--train', type=int, default=60, help='rafagas de entrenamiento')
    ap.add_argument('--test', type=int, default=20)
    ap.add_argument('--nsym', type=int, default=400)
    ap.add_argument('--seed', type=int, default=1)
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    kw = dict(fs_hi=a.fs_hi, snr_db=a.snr, if_khz=a.if_khz, clip_khz=a.clip_khz, disc_rate=a.disc_rate, aud_khz=a.aud_khz, soft=a.soft)

    def burst():
        steps = np.concatenate([[0, 0, 0], steps_random(rng, a.nsym), [0, 0, 0]])
        t0 = rng.uniform(0, 1)
        counts, tk = chip(steps, rng, t0=t0, **kw)
        js = np.arange(3, 3 + a.nsym)
        return steps, counts, tk, js

    # --- entrenamiento de plantillas y calibracion de ganancia
    F, S, J = [], [], []
    gains = []
    for _ in range(a.train):
        steps, counts, tk, js = burst()
        est = integral_steps(counts, tk, js)
        t = steps[js]; m = np.abs(t) <= 2
        gains.append(np.dot(t[m], est[m]) / np.dot(t[m], t[m]))
        F.append(features(counts, tk, js)); S.append(signed(steps, js, est)); J.append(js)
    g = float(np.median(gains))
    # plantillas: concatenar con indices correctos
    feats_all = np.concatenate(F)
    steps_all = []; js_all = []; off = 0
    for s, j in zip(S, J):
        steps_all.append(s); js_all.append(j + off); off += len(s)
    T = train_templates(feats_all, np.concatenate(steps_all), np.concatenate(js_all))
    T /= g  # misma escala que la integral calibrada
    # --- test
    res = {'integral': [], 'viterbi': []}
    tru = []
    int180 = []; int135 = []; pk180 = []; pk135 = []
    for _ in range(a.test):
        steps, counts, tk, js = burst()
        est = integral_steps(counts, tk, js) / g
        t = steps[js]
        int180 += list(np.abs(est[np.abs(t) == 4])); int135 += list(np.abs(est[np.abs(t) == 3]))
        fe = features(counts, tk, js) / g
        pk180.append(np.abs(fe[np.abs(t) == 4]).max(1)); pk135.append(np.abs(fe[np.abs(t) == 3]).max(1))
        res['integral'].append(decide(est))
        res['viterbi'].append(viterbi(features(counts, tk, js) / g, T))
        tru.append(t)
    tru = np.concatenate(tru)
    print(f'modelo: IF {a.if_khz} kHz, disc {a.disc_rate/1e3:.0f} kHz, clip {a.clip_khz} kHz, audio {a.aud_khz} kHz, SNR {a.snr} dB; ganancia {g:.3f}')
    print(f'pico |f| cerca de la transicion (pasos/simbolo): 180 mediana {np.median(np.concatenate(pk180)):.2f}, 135 mediana {np.median(np.concatenate(pk135)):.2f}')
    print(f'integral |180|: mediana {np.median(int180):.2f} p10 {np.percentile(int180,10):.2f} p90 {np.percentile(int180,90):.2f} | '
          f'|135|: mediana {np.median(int135):.2f} p10 {np.percentile(int135,10):.2f} p90 {np.percentile(int135,90):.2f}')
    m180 = np.abs(tru) == 4; m3 = np.abs(tru) == 3; msh = np.abs(tru) <= 2
    # umbral: el mejor corte entre |135| y |180| sobre la integral
    best = None
    for th in np.arange(2.5, 4.5, 0.02):
        e = np.mean(np.array(int135) >= th) * len(int135) + np.mean(np.array(int180) < th) * len(int180)
        if best is None or e < best[0]:
            best = (e, th)
    print(f'mejor umbral |integral| 135/180: {best[1]:.2f} -> {100*best[0]/(len(int135)+len(int180)):.1f} % mal entre los dos tipos')
    print(f'{"detector":10s} {"total":>7s} {"180":>7s} {"135":>7s} {"<=90":>7s}   (error de simbolo %)')
    for k, v in res.items():
        e = np.concatenate(v)
        print(f'{k:10s} {ser(tru, e):7.2f} {ser(tru, e, m180):7.2f} {ser(tru, e, m3):7.2f} {ser(tru, e, msh):7.2f}')


if __name__ == '__main__':
    main()
