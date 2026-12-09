"""Objetivos e restrições das páginas 6–8 do enunciado."""
from dataclasses import dataclass
from typing import Callable

import numpy as np


@dataclass(frozen=True)
class Restricao:
    """Polinômio 1/2 xᵀQx + aᵀx + b, com Q simétrica."""

    hess: np.ndarray
    linear: np.ndarray
    constante: float

    def valor(self, x):
        return ((self.hess @ x) * x).sum(axis=0) / 2 + self.linear @ x + self.constante

    def grad(self, x):
        return self.hess @ x + self.linear


def restricao(linear, constante, diagonal=None):
    q = np.zeros((len(linear), len(linear))) if diagonal is None else np.diag(diagonal)
    return Restricao(q, np.array(linear, dtype=float), constante)


@dataclass(frozen=True)
class Problema:
    nome: str
    grupo: str
    f: Callable
    grad: Callable
    hess: Callable
    iguais: tuple[Restricao, ...]
    desiguais: tuple[Restricao, ...]
    pontos: dict
    referencia: tuple | None

    def avaliar_restricoes(self, x):
        return tuple(np.array([r.valor(x) for r in grupo], dtype=float)
                     for grupo in (self.iguais, self.desiguais))

    def jacobianas(self, x):
        return tuple(np.array([r.grad(x) for r in grupo]).reshape(-1, len(x))
                     for grupo in (self.iguais, self.desiguais))


def tp3(x):
    u, v, w = x
    return u*u + 2*v*v + 3*w*w - 2*u*v


def grad3(x):
    u, v, w = x
    return np.array([2*u-2*v, 4*v-2*u, 6*w])


def hess3(x):
    return np.array([[2., -2., 0.], [-2., 4., 0.], [0., 0., 6.]])


def tp9(x):
    u, v = x
    return 1000*(v-u*u)**2 + (1-u)**2


def grad9(x):
    u, v = x
    r = v-u*u
    return np.array([-4000*u*r+2*(u-1), 2000*r])


def hess9(x):
    u, v = x
    return np.array([[12000*u*u-4000*v+2, -4000*u], [-4000*u, 2000.]])


def tp14(x):
    u, v = x
    if np.ndim(x) == 1 and (u == 0 or v == 0):
        return np.inf
    with np.errstate(divide='ignore', invalid='ignore'):
        return .1*(12+u*u+(1+v*v)/(2*u)+1/(u*u*v*v)+100/(u**4*v**4))


def grad14(x):
    u, v = x
    return .1*np.array([
        2*u-(1+v*v)/(2*u**2)-2/(u**3*v*v)-400/(u**5*v**4),
        v/u-2/(u*u*v**3)-400/(u**4*v**5)])


def hess14(x):
    u, v = x
    mista = -v/u**2+4/(u**3*v**3)+1600/(u**5*v**5)
    return .1*np.array([
        [2+(1+v*v)/u**3+6/(u**4*v*v)+2000/(u**6*v**4), mista],
        [mista, 1/u+6/(u*u*v**4)+2000/(u**4*v**6)]])


def tp16(x):
    u, v, w, z = x
    return (u+10*v)**2+5*(w-z)**2+(v-2*w)**4+10*(u-z)**4


def grad16(x):
    u, v, w, z = x
    a, b, c, d = u+10*v, w-z, v-2*w, u-z
    return np.array([2*a+40*d**3, 20*a+4*c**3,
                     10*b-8*c**3, -10*b-40*d**3])


def hess16(x):
    u, v, w, z = x
    a = np.array([1., 10., 0., 0.])
    b = np.array([0., 0., 1., -1.])
    c = np.array([0., 1., -2., 0.])
    d = np.array([1., 0., 0., -1.])
    return (2*np.outer(a, a)+10*np.outer(b, b)
            +12*(v-2*w)**2*np.outer(c, c)+120*(u-z)**2*np.outer(d, d))


t = (np.sqrt(5.)-1)/2
PROBLEMAS = {
    'TP3': Problema('TP3', 'G1', tp3, grad3, hess3,
                    (restricao([1, 1, 1], -3), restricao([1, -1, 0], 0)),
                    (), {'A': (1, 1, 1), 'B': (-1, -1, -1), 'C': (0, 0, 0)},
                    (18/13, 18/13, 3/13)),
    'TP14': Problema('TP14', 'G2', tp14, grad14, hess14, (),
                     (restricao([0, 0], -2, [2, 2]), restricao([-1, 0], .2)),
                     {'A': (.5, .5), 'B': (2.5, 2.5), 'C': (.5, -.5), 'D': (-.5, -.5)}, None),
    'TP9': Problema('TP9', 'G2', tp9, grad9, hess9, (),
                    (restricao([0, 0], -1, [2, 2]), restricao([0, -1], 0, [2, 0])),
                    {'A': (-1.2, 1), 'B': (1.2, -1), 'C': (0, 0)},
                    (np.sqrt(t), t)),
    'TP16': Problema('TP16', 'G3', tp16, grad16, hess16,
                     (restricao([1, 2, 3, 4], -2),),
                     (restricao([0, 0, 0, 0], -1, [2, 2, 0, 0]),),
                     {'A': (3, -1, 0, 1), 'B': (-3, 1, 0, -1), 'C': (0, 0, 0, .5)},
                     None),
}
