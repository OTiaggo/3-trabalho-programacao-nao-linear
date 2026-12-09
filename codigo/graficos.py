"""Gera os gráficos obrigatórios a partir das trajetórias registradas."""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

from problemas import PROBLEMAS

DIR = Path(__file__).resolve().parent.parent/'resultados'
CORES = {'P2': '#007c70', 'P10': '#3158aa', 'P50': '#ad5032'}
ROTULO = {'P2': 'γ = 2', 'P10': 'γ = 10', 'P50': 'γ = 50'}
CORTES = {'TP3': (3/13,), 'TP16': (.2, .4)}


def limites(valores):
    minimo, maximo = np.min(valores), np.max(valores)
    margem = max(.13*(maximo-minimo), .2)
    return minimo-margem, maximo+margem


def trajetorias(ax, p, series):
    pontos = {m: np.array([linha['x'][:2] for linha in traj]) for m, traj in series.items()}
    conjunto = np.vstack(list(pontos.values()))
    ux, uy = limites(conjunto[:, 0]), limites(conjunto[:, 1])
    if p.nome == 'TP14':
        ux = (min(ux[0], .09), ux[1])
    X, Y = np.meshgrid(np.linspace(*ux, 220), np.linspace(*uy, 220))
    x = np.vstack([X.ravel(), Y.ravel(),
                   *[np.full(X.size, v) for v in CORTES.get(p.nome, ())]])
    Z = p.f(x).reshape(X.shape)
    if p.nome == 'TP14':
        Z[(np.abs(X) < .02) | (np.abs(Y) < .02)] = np.nan
    finito = Z[np.isfinite(Z)]
    minimo = finito.min()
    faixa = np.percentile(finito, 75 if p.nome == 'TP14' else 90)-minimo
    ax.contour(X, Y, np.ma.masked_invalid(Z),
               levels=minimo+faixa*np.geomspace(.001, 1., 10),
               colors='#8695a0', alpha=.6, linewidths=.55)
    for grupo, cor, estilo in ((p.iguais, '#22394d', '-'), (p.desiguais, '#863268', '--')):
        for r in grupo:
            valores = r.valor(x).reshape(X.shape)
            if valores.min() < 0. < valores.max():
                ax.contour(X, Y, valores, levels=[0.], colors=[cor],
                           linestyles=estilo, linewidths=1.05)
    for metodo, pts in pontos.items():
        ax.plot(*pts.T, color=CORES[metodo], marker='.', ms=3, lw=1.05, alpha=.86)
        ax.plot(*pts[-1], marker='x', color=CORES[metodo], ms=6, ls='none')
        for i in range(1, len(pts)):
            delta = pts[i]-pts[i-1]
            if np.linalg.norm(delta/np.array([ux[1]-ux[0], uy[1]-uy[0]])) > .08:
                a, b = pts[i-1]+.52*delta, pts[i-1]+.68*delta
                ax.annotate('', xy=b, xytext=a,
                            arrowprops={'arrowstyle': '->', 'color': CORES[metodo], 'lw': .85})
    ax.plot(*conjunto[0], 'ko', ms=3.5)
    ax.set(xlabel='x₁', ylabel='x₂', xlim=ux, ylim=uy)


def violacoes(ax, series):
    for metodo, traj in series.items():
        k = [linha['k'] for linha in traj]
        valores = np.array([linha['violacao'] for linha in traj])
        ax.semilogy(k, np.where(valores > 0, valores, np.nan), color=CORES[metodo],
                    marker='.', ms=3.5, lw=1.15)
        zeros = valores == 0.
        ax.scatter(np.array(k)[zeros], np.full(zeros.sum(), 1e-16),
                   marker='v', s=22, color=CORES[metodo], zorder=4)
    ax.axhline(1e-5, color='#546573', lw=.8, ls='--')
    ax.set(xlabel='Iteração externa k', ylabel='Violação r(xₖ)')
    ax.grid(alpha=.2, which='major')


def condicionamento(ax, series):
    for metodo, traj in series.items():
        entradas = [(linha['k'], linha['hessiana']) for linha in traj if 'hessiana' in linha]
        k = [i for i, _ in entradas]
        kappa = [h.get('kappa', np.nan) for _, h in entradas]
        ax.semilogy(k, kappa, '.-', color=CORES[metodo], lw=1.1, ms=4)
        for i, h in entradas:
            if 'kappa_singular' in h:
                ax.semilogy(i, h['kappa_singular'], 'd', color=CORES[metodo], ms=3.7)
            if h['estado'] in ('numericamente_singular', 'transicao_sem_hessiana', 'hessiana_nao_finita'):
                marcador = {'numericamente_singular': 's', 'transicao_sem_hessiana': 'x',
                            'hessiana_nao_finita': '+'}[h['estado']]
                ax.plot(i, .055, color=CORES[metodo], marker=marcador, ms=4, ls='none',
                        transform=ax.get_xaxis_transform())
    ax.set(xlabel='Iteração de entrada k', ylabel='Condicionamento κ')
    ax.grid(alpha=.2, which='major')


def gerar(pasta=DIR):
    dados = json.loads((pasta/'trajetorias.json').read_text(encoding='utf-8'))
    mapa = {(e['problema'], e['partida'], e['metodo']): e['trajetoria'] for e in dados['execucoes']}
    destino = pasta/'graficos'
    destino.mkdir(exist_ok=True)
    plt.rcParams.update({'font.size': 10.5, 'axes.titlesize': 11.5, 'axes.labelsize': 10.5,
                         'xtick.labelsize': 9.5, 'ytick.labelsize': 9.5,
                         'axes.spines.top': False, 'axes.spines.right': False})
    for p in PROBLEMAS.values():
        fig, axs = plt.subplots(3, 2, figsize=(8.4, 8.05), layout='constrained')
        for col, ponto in enumerate(('A', 'B')):
            series = {m: mapa[p.nome, ponto, m] for m in CORES}
            trajetorias(axs[0, col], p, series)
            violacoes(axs[1, col], series)
            condicionamento(axs[2, col], series)
            for ax, titulo in zip(axs[:, col], ('G.1 Trajetórias', 'G.2 Viabilidade',
                                                'G.3 Condicionamento')):
                ax.set_title(f'{titulo} · partida {ponto}', loc='left', fontweight='bold')
        fig.legend(handles=[Line2D([], [], color=cor, label=ROTULO[m]) for m, cor in CORES.items()],
                   loc='outside lower center', ncols=3, frameon=False)
        fig.savefig(destino/f'{p.nome}.png', dpi=210)
        plt.close(fig)


if __name__ == '__main__':
    gerar()
