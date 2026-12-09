"""BFGS com a atualização do Trabalho 2 e a busca de Goldstein do Trabalho 1."""
import numpy as np

from busca_linear import goldstein


def atualizar_bfgs(H, s, y, limite):
    """BFGS para INVERSA da Hessiana; omite atualização sem curvatura segura."""
    sy = float(s@y)
    escala = float(np.linalg.norm(s)*np.linalg.norm(y))
    if not np.isfinite(sy) or sy <= limite*escala or sy <= 0:
        return H, 'bfgs_omitida_curvatura'
    rho = 1/sy
    V = np.eye(len(s))-rho*np.outer(s,y)
    nova = V@H@V.T+rho*np.outer(s,s)
    nova = (nova+nova.T)/2
    if not np.isfinite(nova).all():
        return H, 'bfgs_omitida_nao_finita'
    try:
        np.linalg.cholesky(nova)
    except np.linalg.LinAlgError:
        return H, 'bfgs_omitida_nao_positiva'
    return nova, 'bfgs_atualizada'


def minimizar(f, grad, x0, tolerancia, limite):
    """Resolve um subproblema, devolvendo o último ponto aceito e o motivo da parada."""
    x = x0.copy()
    identidade = np.eye(len(x))
    H = identidade.copy()
    nf = ng = nao_finitas = reinicios = atualizacoes_omitidas = 0

    def avaliar(z):
        nonlocal nf, nao_finitas
        nf += 1
        with np.errstate(divide='ignore', over='ignore', invalid='ignore'):
            valor = float(f(z))
        if not np.isfinite(valor):
            nao_finitas += 1
            return np.inf
        return valor

    def derivar(z):
        nonlocal ng
        ng += 1
        with np.errstate(divide='ignore', over='ignore', invalid='ignore'):
            return grad(z)

    valor = avaliar(x)
    g = derivar(x)
    status = 'limite_interno'
    passos = 0
    for k in range(limite+1):
        if not np.isfinite(valor) or not np.isfinite(g).all():
            status = 'valor_ou_gradiente_nao_finito'
            break
        if np.linalg.norm(g) <= tolerancia:
            status = 'gradiente_interno'
            break
        if k == limite:
            break
        d = -H @ g
        if not np.isfinite(d).all() or g @ d >= -1e-12*np.linalg.norm(g)*np.linalg.norm(d):
            reinicios += 1
            H = identidade.copy()
            d = -g

        def linha(alfa):
            return valor if alfa == 0 else avaliar(x+alfa*d)

        try:
            busca = goldstein(linha, float(g @ d), c=.1, alfa_inicial=1., max_iter=100)
        except (RuntimeError, ValueError):
            status = 'falha_goldstein'
            break
        novo_x = x+busca['alfa']*d
        if np.array_equal(novo_x, x):
            status = 'passo_sem_deslocamento'
            break
        novo_g = derivar(novo_x)
        if not np.isfinite(novo_g).all():
            status = 'gradiente_de_tentativa_nao_finito'
            break
        H, evento = atualizar_bfgs(H, novo_x-x, novo_g-g, 1e-10)
        atualizacoes_omitidas += evento != 'bfgs_atualizada'
        x, valor, g = novo_x, busca['valor'], novo_g
        passos += 1
    return x, {'status': status, 'iteracoes': passos, 'avaliacoes_f': nf,
               'avaliacoes_grad': ng, 'tentativas_nao_finitas': nao_finitas,
               'reinicios': reinicios, 'atualizacoes_omitidas': atualizacoes_omitidas,
               'norma_grad': float(np.linalg.norm(g))}
