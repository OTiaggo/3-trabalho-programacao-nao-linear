"""Gera o relatório PDF a partir das tabelas e gráficos verificados."""
import json
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

from rodar_experimentos import RAIZ


MARINHO = colors.HexColor('#173047')
VERDE = colors.HexColor('#00766b')
CINZA = colors.HexColor('#4a5b6a')
CLARO = colors.HexColor('#eaf2f4')
LARGURA = A4[0]-88


def fontes():
    pasta = Path(matplotlib.get_data_path())/'fonts'/'ttf'
    for nome in ('DejaVuSans', 'DejaVuSans-Bold', 'DejaVuSerif', 'DejaVuSansMono'):
        pdfmetrics.registerFont(TTFont(nome, str(pasta/f'{nome}.ttf')))
    pdfmetrics.registerFontFamily('DejaVuSans', normal='DejaVuSans', bold='DejaVuSans-Bold')


def estilo(nome, fonte='DejaVuSans', tamanho=9.3, entrelinha=14, cor=MARINHO, **arg):
    return ParagraphStyle(nome, fontName=fonte, fontSize=tamanho, leading=entrelinha,
                          textColor=cor, **arg)


def rodape(canvas, doc):
    w, h = A4
    canvas.setTitle('Terceiro Projeto Computacional — Métodos de otimização restrita')
    canvas.setAuthor('Tiago Oliveira Lima e Noberto Frota Oliveira Nogueira')
    canvas.setFillColor(VERDE)
    canvas.rect(44, h-43, 22, 2.2, fill=True, stroke=False)
    canvas.setFont('DejaVuSans-Bold', 8)
    canvas.setFillColor(MARINHO)
    canvas.drawString(74, h-44, 'UFC  /  PROGRAMAÇÃO NÃO LINEAR')
    canvas.setStrokeColor(CLARO)
    canvas.line(44, 47, w-44, 47)
    canvas.setFillColor(CINZA)
    canvas.setFont('DejaVuSans', 7.6)
    canvas.drawString(44, 31, 'TRABALHO 3  /  OTIMIZAÇÃO RESTRITA')
    canvas.drawRightString(w-44, 31, f'{doc.page:02d}')


def num(valor, casas=2):
    if valor == 0:
        return '0'
    return f'{valor:.{casas}g}'.replace('.', ',')


def ponto(valores):
    return '('+'; '.join(f'{v:.5f}'.replace('.', ',') for v in valores)+')'


ANALISE = {
    'TP3': ('Com x₁=x₂=t e x₃=3−2t, obtém-se t²+3(3−2t)². O mínimo é t=18/13, x₃=3/13 e f=27/13. '
            'A partida A é viável e os iterados se afastam do conjunto viável durante a penalização. O aumento de peso eleva a rigidez na direção normal.'),
    'TP14': ('A e B terminaram próximos de (1; 1), com a fronteira circular ativa e x₁≥0,2 com folga. '
             'B=(2,5; 2,5) tem r=10,5 apesar da descrição da p. 7. O SLSQP fez 17 avaliações em A e 34 em B. '
             'A função exclui os dois eixos.'),
    'TP9': ('Como x₂≥x₁² e x₁²+x₂²≤1, segue |x₁|≤√t, com t=(√5−1)/2. '
            'Em (√t; t), o termo quadrático do vale zera e (1−x₁)² atinge seu menor valor factível. '
            'As duas desigualdades ficam ativas e as partidas A/B chegam à mesma região.'),
    'TP16': ('As potências pares são convexas e as quatro formas lineares independentes tornam a soma estritamente convexa. '
             'O ponto de referência satisfaz a igualdade e deixa a desigualdade inativa. '
             'O SLSQP de A passa por uma tentativa muito inviável. As três penalidades terminam próximas do mesmo ponto que o SLSQP.')
}


def gerar():
    fontes()
    pasta = RAIZ/'resultados'
    resumo = json.loads((pasta/'resumo.json').read_text(encoding='utf-8'))
    dados = json.loads((pasta/'trajetorias.json').read_text(encoding='utf-8'))
    mapa = {(r['problema'], r['partida'], r['metodo']): r for r in resumo}
    execucoes = {(r['problema'], r['partida'], r['metodo']): r for r in dados['execucoes']}
    paginas = []
    p = estilo('corpo', spaceAfter=7)
    pequeno = estilo('pequeno', tamanho=7.8, entrelinha=10.7, cor=CINZA, spaceAfter=6)
    titulo = estilo('titulo', 'DejaVuSerif', 26, 30, spaceAfter=12)
    subtitulo = estilo('secao', 'DejaVuSans-Bold', 11, 14, VERDE, spaceBefore=5, spaceAfter=5)
    etiqueta = estilo('etiqueta', 'DejaVuSans-Bold', 8, 10, VERDE, spaceAfter=6)
    celula = estilo('celula', tamanho=8, entrelinha=10.4)
    cab = estilo('cab', 'DejaVuSans-Bold', 7.8, 10.4, colors.white)
    numero = estilo('numero', tamanho=7.4, entrelinha=9.2, alignment=TA_RIGHT)
    mono = estilo('terminal', 'DejaVuSansMono', 8.1, 12, spaceAfter=7,
                  backColor=CLARO, borderPadding=7)

    def par(txt, fmt=p):
        paginas.append(Paragraph(txt, fmt))

    def sec(txt):
        par(txt, subtitulo)

    def abrir(rotulo, txt):
        if paginas:
            paginas.append(PageBreak())
        par(rotulo, etiqueta)
        par(txt, titulo)

    def tabela(linhas, larguras, compacto=False):
        corpo = [[Paragraph(escape(str(v)), cab if i == 0 else numero if compacto else celula)
                  for v in linha] for i, linha in enumerate(linhas)]
        t = Table(corpo, colWidths=larguras, hAlign='LEFT', repeatRows=1)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), MARINHO),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, CLARO]),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 2 if compacto else 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2 if compacto else 5),
        ]))
        paginas.extend([t, Spacer(1, 8)])

    principais = [r for r in resumo if r['tipo'] == 'principal']
    n_ok = sum(r['tolerancias'] for r in principais)
    extras = len(resumo)-len(principais)
    abrir('TERCEIRO PROJETO COMPUTACIONAL', 'Métodos de<br/>otimização restrita')
    par('<b>Tiago Oliveira Lima</b> (564988) e <b>Noberto Frota Oliveira Nogueira</b> (568044)<br/>'
        'Bacharelado em Ciência de Dados · Professor Ricardo Coelho<br/>Dezembro de 2026')
    sec('Objetivo e desenho experimental')
    par(f'Comparação da penalidade quadrática exterior (γ=2, 10 e 50), do Lagrangeano aumentado (LA) '
        f'e do solver profissional SLSQP em quatro problemas. A matriz tem {len(principais)} ensaios '
        f'principais e {extras} adicionais. Os {n_ok} ensaios principais atingiram os dois limiares comuns '
        'do enunciado. A complementaridade foi medida separadamente.')
    sec('Problemas selecionados')
    tabela([
        ('Problema', 'Grupo e dimensão', 'A', 'B'),
        ('TP 3', 'G1 · 3 variáveis', '(1; 1; 1)', '(−1; −1; −1)'),
        ('TP 14', 'G2 · 2 variáveis', '(0,5; 0,5)', '(2,5; 2,5)'),
        ('TP 9', 'G2 · 2 variáveis', '(−1,2; 1)', '(1,2; −1)'),
        ('TP 16', 'G3 · 4 variáveis', '(3; −1; 0; 1)', '(−3; 1; 0; −1)'),
    ], [105, 132, 129, LARGURA-366])
    par('<b>TP 3.</b> f=x₁²+2x₂²+3x₃²−2x₁x₂. Igualdades x₁+x₂+x₃−3=0 e x₁−x₂=0.')
    par('<b>TP 14.</b> f=0,1[12+x₁²+(1+x₂²)/(2x₁)+(x₁²x₂²+100)/(x₁⁴x₂⁴)]. '
        'Desigualdades x₁²+x₂²−2≤0 e 0,2−x₁≤0. Domínio x₁x₂≠0.')
    par('<b>TP 9.</b> f=1000(x₂−x₁²)²+(1−x₁)². Desigualdades x₁²+x₂²−1≤0 e x₁²−x₂≤0.')
    par('<b>TP 16.</b> f=(x₁+10x₂)²+5(x₃−x₄)²+(x₂−2x₃)⁴+10(x₁−x₄)⁴. '
        'Igualdade x₁+2x₂+3x₃+4x₄−2=0 e desigualdade x₁²+x₂²−1≤0.')
    sec('Fontes')
    par('Coelho, R. <i>Terceiro Projeto Computacional: Métodos de otimização restrita</i>. UFC, 2026, '
        'pp. 2–8. A lista das matrículas e dos problemas está em fontes/atribuicoes/atribuicoes.txt.', pequeno)

    abrir('METODOLOGIA', 'Laços externos e validação')
    sec('Penalidade quadrática exterior')
    par('P(x; μ) = f(x) + μ[Σhⱼ(x)² + Σmax(0, gᵢ(x))²]/2. A cada subproblema, inicia-se '
        'no último ponto aceito do próprio ensaio. O primeiro peso é μ₀=1 e μ é multiplicado por γ. '
        'No ponto x obtido com o peso μ, os multiplicadores estimados são λⱼ=μhⱼ(x) e ηᵢ=μmax(0,gᵢ(x)).')
    sec('Lagrangeano aumentado')
    par('L<sub>A</sub>(x; λ,η,ρ) = f + λᵀh + ρ‖h‖₂²/2 + [‖max(0,η+ρg)‖₂²−‖η‖₂²]/(2ρ), '
        'com máximo componente a componente. Inicialização λ=0, η=0 e ρ=1. Após minimizar em x, '
        'atualizam-se λ ← λ+ρh(x) e η ← max(0,η+ρg(x)). Multiplica-se ρ por 10 quando '
        'r(x<sub>k+1</sub>) &gt; 0,25 r(x<sub>k</sub>). A fórmula da p. 3 equivale a exigir uma redução de 75%, '
        'embora o texto mencione 25%. Usou-se a desigualdade impressa.')
    sec('Subproblemas e referência profissional')
    par('Nos dois laços externos, o BFGS usa a atualização da inversa da Hessiana do Trabalho 2, '
        'com início na identidade a cada subproblema e teste de curvatura. A busca de Goldstein do '
        'Trabalho 1 usa c=0,1, passo inicial 1 e até 100 tentativas. O limite interno é 500 passos '
        'e a tolerância do gradiente é 5×10⁻⁵. O SLSQP do SciPy usa ftol=10⁻¹², limite de '
        '1.000 iterações e Jacobianas analíticas. Sua convenção requer fornecer −g≥0.')
    par('Para diagnosticar a trajetória SLSQP, ajustam-se os multiplicadores por mínimos quadrados '
        'com λ livre e η≥0 nas desigualdades com g≥−10⁻⁵. As demais recebem η=0. Esse ajuste '
        'é feito sobre os pontos do callback e sobre o resultado devolvido pelo solver.')
    sec('Parada e validação')
    par('Com L=f+λᵀh+ηᵀg, a parada própria exige r=max(0, max|h|, max g)≤10⁻⁵ '
        'e ‖∇ₓL‖₂≤10⁻⁴, com limite externo de 35 iterações. A complementaridade é '
        'max|ηᵢgᵢ|. O código confere derivadas analíticas por diferenças centrais, os pesos '
        'e os multiplicadores gravados e a referência analítica dos TPs 3 e 9.')
    sec('Leitura da matriz prescrita')
    par('As cinco configurações da metodologia, aplicadas aos dois pontos de cada problema, reproduzem '
        'o total de 40 da p. 2. O BFGS com Goldstein é o resolvedor interno comum, conforme '
        'a permissão da p. 2. Para o TP 14, a matriz usa B específico da p. 7. A reflexão '
        'literal −A é avaliada como partida adicional D.')

    for nome in ('TP3', 'TP14', 'TP9', 'TP16'):
        abrir('RESULTADOS A/B', nome.replace('TP', 'TP '))
        par(ANALISE[nome])
        figura = pasta/'graficos'/f'{nome}.png'
        paginas.append(Image(str(figura), width=423, height=423*8.05/8.4))
        if nome == 'TP3':
            par('G.1 usa o corte x₃=3/13. Os pontos são projeções das trajetórias completas.', pequeno)
        elif nome == 'TP16':
            par('G.1 usa x₃=0,2 e x₄=0,4. A posição projetada relativa às curvas pode '
                'diferir da viabilidade em quatro dimensões.', pequeno)
        linhas = [('Partida', 'Método', 'k / nit', 'Nf', 'f', 'r', '‖∇ₓL‖₂')]
        for partida in ('A', 'B'):
            for metodo in ('P2', 'P10', 'P50', 'LA', 'SLSQP'):
                r = mapa[nome, partida, metodo]
                linhas.append((partida, metodo, r['iteracoes'], r['avaliacoes_f'], num(r['f'], 8),
                               num(r['violacao']), num(r['estacionariedade'])))
        tabela(linhas, [51, 60, 48, 48, 102, 94, LARGURA-403], compacto=True)
        par('k / nit é a contagem externa dos métodos próprios ou a contagem do SLSQP. '
            'Nf conta chamadas ao valor do subproblema ou ao objetivo do SLSQP.', pequeno)

    abrir('COMPARAÇÃO E ROBUSTEZ', 'Custos, condicionamento e partidas extras')
    sec('Taxas de penalidade')
    par('Nas oito combinações problema–partida, γ=50 precisou de menos laços externos e menos '
        'avaliações de subproblema do que γ=2. O custo de cada subproblema e o crescimento de κ '
        'dependeram do problema. As faixas esperadas na p. 4 são compatíveis com os quatro casos, '
        'mas o maior κ observado ficou abaixo de 10⁸.')
    linhas = [('Problema', 'k (γ=2 / 10 / 50)', 'κ máx. (γ=2 / 10 / 50)', 'x final do SLSQP em A')]
    for nome in ('TP3', 'TP14', 'TP9', 'TP16'):
        ks = [mapa[nome, 'A', m]['iteracoes'] for m in ('P2', 'P10', 'P50')]
        ks_max = [max((v.get('hessiana', {}).get('kappa', 0.)
                       for v in execucoes[nome, 'A', m]['trajetoria']))
                  for m in ('P2', 'P10', 'P50')]
        linhas.append((nome, ' / '.join(map(str, ks)), ' / '.join(map(num, ks_max)),
                       ponto(mapa[nome, 'A', 'SLSQP']['x_final'])))
    tabela(linhas, [60, 95, 153, LARGURA-308])
    par('A corrida mais agressiva aumentou o pico de κ em TP 3 e TP 16. Em TP 9 e TP 14, '
        'o pico de γ=50 ficou abaixo do de γ=2. Os regimes visitam pontos distintos e '
        'terminam com pesos distintos. Em TP 9, a curvatura do vale e o estado das '
        'desigualdades influenciam κ junto com o peso.')
    par('O LA levou de 6 a 10 laços na matriz principal e consumiu menos avaliações de '
        'subproblema que γ=2 em todas as partidas. O SLSQP retornou sucesso nativo nos '
        'oito casos, com 2 a 37 iterações e 3 a 50 avaliações do objetivo. Na penalidade, '
        'o custo de uma iteração externa inclui a minimização interna.')
    sec('Como ler as figuras')
    par('G.1 usa curvas de nível em cinza, igualdades em azul-escuro e fronteiras de '
        'desigualdade tracejadas em roxo. A origem de cada trajetória tem ponto preto '
        'e a chegada tem cruz colorida. G.2 exibe zeros como triângulos em 10⁻¹⁶. '
        'Em G.3, κ é avaliado no ponto de entrada xₖ com o peso μₖ associado ao próximo '
        'subproblema. Diamantes indicam razão entre valores singulares em Hessianas sem '
        'definição positiva. Quadrados indicam singularidade numérica e cruzes, transição '
        'sem Hessiana clássica.')
    sec('Partidas adicionais')
    par('Foram testados C=(0;0;0) no TP 3, C=(0,5;−0,5) no TP 14, C=(0;0) no TP 9, '
        'C=(0;0;0;0,5) no TP 16 e D=(−0,5;−0,5) no TP 14. Todos os regimes e o SLSQP '
        'atingiram os limiares comuns nos cinco casos. TP 3, TP 9 e TP 16 chegaram à mesma '
        'região encontrada em A/B. No TP 14, as partidas C e D chegaram à região refletida '
        'em x₂. O objetivo e as restrições são invariantes à troca de sinal de x₂.')
    r = mapa['TP14', 'D', 'LA']
    par(f'No TP 14 D, o LA parou com r={num(r["violacao"])} e ‖∇ₓL‖₂={num(r["estacionariedade"])}, '
        f'com f={num(r["f"], 8)} e complementaridade {num(r["complementaridade"])}. '
        'A condição de parada explica o encerramento antes de a solução se aproximar '
        'tanto da fronteira quanto nas três penalidades e no SLSQP.')

    abrir('REPRODUÇÃO', 'Manual de Uso')
    par(f'Ambiente verificado: Python {dados["python"]}, NumPy {dados["numpy"]} e SciPy {dados["scipy"]}. '
        'Use a raiz do repositório como diretório de trabalho.')
    comandos = ('python -m venv .venv',
                '.venv/Scripts/python -m pip install -r requirements.txt',
                '.venv/Scripts/python -X utf8 codigo/rodar_experimentos.py',
                '.venv/Scripts/python -X utf8 codigo/verificar_entrega.py',
                '.venv/Scripts/python -X utf8 codigo/graficos.py',
                '.venv/Scripts/python -X utf8 codigo/preparar_entrega.py')
    par('<br/>'.join(map(escape, comandos)), mono)
    par('Em Linux ou macOS, use .venv/bin/python no lugar de .venv/Scripts/python. '
        'As dependências fixadas estão em requirements.txt.')
    sec('Entrada de dados')
    par('Altere objetivos, restrições e pontos em codigo/problemas.py. A classe Parametros '
        'em codigo/otimizacao.py centraliza as tolerâncias e limites. Para executar uma '
        'combinação específica, aplique os filtros ao primeiro script.')
    par('.venv/Scripts/python codigo/rodar_experimentos.py --problema TP14 --partida B --metodo LA', mono)
    par('Métodos disponíveis: P2, P10, P50, LA e SLSQP. As partidas são A, B, C e, apenas '
        'para o TP 14, D. Com filtros, as saídas vão por padrão para resultados/consulta/. '
        'O argumento --saida permite gravar em outro diretório.')
    sec('Leitura das saídas')
    tabela([
        ('Arquivo em resultados/', 'Uso'),
        ('resumo.csv e resumo.json', 'Ponto final, f, resíduos, iterações, custo e status por ensaio.'),
        ('trajetorias.json', 'Sequências completas com x, valores de h e g, multiplicadores, peso e métricas.'),
        ('graficos/TP*.png', 'Painéis G.1–G.3 do relatório, separados por problema.'),
        ('verificacao.json e auditoria/E001.json', 'Validação das derivadas, dos resultados e da correção auditada.'),
    ], [215, LARGURA-215])
    par('O status tolerancias indica satisfação conjunta dos dois limiares próprios. '
        'limite_externo indica que o teto de 35 foi alcançado. O retorno nativo do SLSQP '
        'aparece no JSON e o campo tolerancias do resumo indica comparabilidade com os limiares. '
        'O JSON também registra a complementaridade e eventuais falhas internas.')

    abrir('RESPONSABILIDADES E AUDITORIA', 'Contribuições e revisão da IA')
    sec('Matriz CReDiT da dupla')
    tabela([
        ('Integrante', 'Liderança na formulação e nos testes', 'Contribuições CReDiT'),
        ('Tiago Oliveira Lima (564988)', 'A declarar pela dupla', 'A declarar pela dupla'),
        ('Noberto Frota Oliveira Nogueira (568044)', 'A declarar pela dupla', 'A declarar pela dupla'),
    ], [166, 180, LARGURA-346])
    par('A dupla informou que declarará as responsabilidades no encerramento. Para cumprir o '
        'enunciado, cada integrante precisa registrar pelo menos um TP sob sua liderança '
        'na formulação e nos testes. Registrem também os papéis efetivamente exercidos, '
        'como metodologia, software, validação, investigação e redação.')
    sec('Principais solicitações à IA')
    par('P001: ler o enunciado e a atribuição e redigir as instruções do repositório. '
        'P002: seguir a estrutura do Trabalho 2. P003: implementar, executar, verificar e redigir '
        'a entrega. P004: deixar a declaração de contribuições para a dupla no encerramento.')
    sec('E001 · Ajuste de multiplicadores no benchmark')
    par('A implementação inicial da IA usou TRF padrão para ajustar λ livre e η≥0. '
        'No primeiro callback do SLSQP para TP 16 A, em uma tentativa muito inviável, '
        'o diagnóstico gerou um aviso de valor inválido. O ajuste devolveu η≈3×10⁻¹⁵ '
        'e uma medida de otimalidade interna de 0,0104.')
    par('O ajuste é min ½‖aλ+bη−c‖², onde a e b são os gradientes das restrições e c=−∇f. '
        'Na fronteira η=0, a solução em λ é aᵀc/(aᵀa). Nesse ponto o teste analítico deu '
        'bᵀ(aλ−c)≈3,4731×10¹² &gt; 0. Logo, aumentar η a partir de zero aumenta o objetivo '
        'localmente, e a convexidade certifica o ótimo do ajuste no limite.')
    par('A correção usa BVLS para o sistema denso pequeno e verifica o retorno do ajuste. '
        'A repetição reproduziu λ≈−4,58338×10⁸ e η=0 sem aviso. Os 65 ensaios foram '
        'reexecutados com o diagnóstico corrigido. A evidência está em '
        'resultados/auditoria/E001.json e em verificar_e001, no script de verificação.')
    sec('Apoio efetivo')
    par('A IA apoiou a transcrição das equações, a implementação, a execução, os gráficos, '
        'o relatório, a revisão das derivadas e a correção do incidente E001. Os três '
        'registros completos estão em documentacao/auditoria/.')

    destino = RAIZ/'output'/'pdf'/'relatorio_trabalho3.pdf'
    destino.parent.mkdir(parents=True, exist_ok=True)
    pdf = SimpleDocTemplate(str(destino), pagesize=A4, leftMargin=44, rightMargin=44,
                            topMargin=65, bottomMargin=58)
    pdf.build(paginas, onFirstPage=rodape, onLaterPages=rodape)
    print(destino.relative_to(RAIZ))


if __name__ == '__main__':
    gerar()
