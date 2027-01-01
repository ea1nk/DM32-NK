#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026-2027 EA1NK
"""Figures of an MDC-1200 ID on a 12.5 kHz channel, from HackRF captures (8-bit I/Q, 2 MS/s, tuned 100 kHz low).

    mdc_fig.py plain.iq T ctcss.iq T OUTDIR      T: when the end ID's sync word starts in each capture, in seconds
"""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, SOFT, GRID, SURF, A, B = "#191919", "#666666", "#e4e4e4", "#ffffff", "#257de0", "#f47230"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": SOFT,
                     "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": GRID, "figure.facecolor": SURF,
                     "axes.facecolor": SURF, "axes.spines.top": False, "axes.spines.right": False})
TXT = {
    "en": dict(spec="Spectrum of the MDC-1200 ID, 12.5 kHz channel, CTCSS 88.5 Hz", f="Offset from the carrier (kHz)",
               p="dB below the total power (49 Hz bins)", id="During the ID", car="Carrier and CTCSS only, same transmission",
               adj="adjacent channel", dev="Deviation during the ID at PTT release, 12.5 kHz channel", d="kHz",
               t="ms from the sync word", plain="Without CTCSS", ct="With CTCSS 88.5 Hz", lim="±2.5 kHz, the channel's maximum"),
    "es": dict(spec="Espectro del ID MDC-1200, canal de 12,5 kHz, CTCSS 88,5 Hz", f="Desplazamiento desde la portadora (kHz)",
               p="dB bajo la potencia total (bins de 49 Hz)", id="Durante el ID", car="Solo portadora y CTCSS, misma transmisión",
               adj="canal adyacente", dev="Desviación durante el ID al soltar el PTT, canal de 12,5 kHz", d="kHz",
               t="ms desde la palabra de sincronía", plain="Sin CTCSS", ct="Con CTCSS 88,5 Hz", lim="±2,5 kHz, el máximo del canal")}


def load(path, t):
    """The capture around the end ID at 100 kS/s, its carrier at 0"""
    d = np.fromfile(path, np.int8).astype(np.float32)
    x = d[0::2] + 1j * d[1::2]
    a = max(0, int((t - 1.2) * 2e6))
    x = x[a:int((t + .3) * 2e6)] * np.exp(-2j * np.pi * .05 * np.arange(a, a + len(x[a:int((t + .3) * 2e6)])))
    k = np.sinc(2 * 40e3 / 2e6 * (np.arange(401) - 200)) * np.blackman(401)
    n = 1 << int(np.ceil(np.log2(len(x) + 401)))
    x = np.fft.ifft(np.fft.fft(x, n) * np.fft.fft(k / k.sum(), n))[200:200 + len(x):20]
    f0 = np.median(np.angle(x[1000:90000] * x[999:89999].conj())) * 1e5 / 2 / np.pi
    return x * np.exp(-2j * np.pi * f0 / 1e5 * np.arange(len(x))), t - a / 2e6


def psd(x, t0, t1, n=2048):
    s, w = x[int(t0 * 1e5):int(t1 * 1e5)], np.blackman(n)
    p = np.fft.fftshift(np.mean([np.abs(np.fft.fft(s[i:i + n] * w)) ** 2 for i in range(0, len(s) - n, n // 4)], 0))
    return 10 * np.log10(p / p.sum())


def deviation(x):
    f = np.angle(x[1:] * x[:-1].conj()) * 1e5 / 2 / np.pi / 1e3
    k = np.sinc(2 * 3500 / 1e5 * (np.arange(301) - 150)) * np.hamming(301)
    return np.convolve(f, k / k.sum(), "same")


def main():
    plain, t1, ctcss, t2, out = sys.argv[1], float(sys.argv[2]), sys.argv[3], float(sys.argv[4]), sys.argv[5]
    (xp, tp), (xc, tc) = load(plain, t1), load(ctcss, t2)
    f = np.fft.fftshift(np.fft.fftfreq(2048, 1e-5)) / 1e3
    burst, rest = psd(xc, tc + .005, tc + .12), psd(xc, tc - 1.0, tc - .15)
    for lang, s in TXT.items():
        fig, ax = plt.subplots(figsize=(8.4, 4.6), dpi=130)
        for c in (-12.5, 12.5):
            ax.axvspan(c - 4.375, c + 4.375, color=GRID, alpha=.55, lw=0)
            ax.text(c, -3, s["adj"], ha="center", va="top", color=SOFT, fontsize=9)
        ax.plot(f, rest, color=B, lw=1.2, label=s["car"])
        ax.plot(f, burst, color=A, lw=1.6, label=s["id"])
        ax.set(xlim=(-25, 25), ylim=(-100, 0), xlabel=s["f"], ylabel=s["p"])
        ax.grid(color=GRID, lw=.6)
        ax.set_axisbelow(True)
        ax.set_title(s["spec"], loc="left", fontsize=11, pad=28)
        h, n = ax.get_legend_handles_labels()
        ax.legend(h[::-1], n[::-1], loc="lower left", bbox_to_anchor=(0, 1), ncol=2, frameon=False, fontsize=9, borderaxespad=.2)
        fig.tight_layout()
        fig.savefig(f"{out}/{'spectrum' if lang == 'en' else 'espectro'}.png")
        plt.close(fig)
        fig, axs = plt.subplots(2, 1, figsize=(8.4, 4.8), dpi=130, sharex=True, sharey=True)
        for ax, x, t, name in ((axs[0], xp, tp, s["plain"]), (axs[1], xc, tc, s["ct"])):
            y = deviation(x)
            i = np.arange(int((t - .03) * 1e5), int((t + .126) * 1e5))
            ax.plot((i / 1e5 - t) * 1e3, y[i], color=A, lw=.9)
            for v in (-2.5, 2.5):
                ax.axhline(v, color=SOFT, lw=1, ls=(0, (4, 3)))
            ax.grid(color=GRID, lw=.6)
            ax.set_axisbelow(True)
            ax.set(ylim=(-3.4, 3.4), ylabel=s["d"])
            ax.set_title(name, loc="left", fontsize=9.5, color=INK)
        axs[0].text(126, 2.6, s["lim"], ha="right", va="bottom", color=SOFT, fontsize=8.5)
        axs[1].set(xlabel=s["t"], xlim=(-30, 126))
        fig.suptitle(s["dev"], x=.012, ha="left", fontsize=11)
        fig.tight_layout()
        fig.savefig(f"{out}/{'deviation' if lang == 'en' else 'desviacion'}.png")
        plt.close(fig)


if __name__ == "__main__":
    main()
