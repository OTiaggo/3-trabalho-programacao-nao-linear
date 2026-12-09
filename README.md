# Trabalho 3 de Programação Não Linear

Universidade Federal do Ceará · Bacharelado em Ciência de Dados

Tiago Oliveira Lima (564988) e Noberto Frota Oliveira Nogueira (568044)

O projeto compara penalidade quadrática exterior (γ = 2, 10 e 50), Lagrangeano aumentado e SLSQP nos problemas TP 3, TP 14, TP 9 e TP 16. A matriz inclui 40 ensaios principais (partidas A e B) e 25 ensaios adicionais.

## Reproduzir

Na raiz do repositório, com Python 3.14 no Windows:

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -X utf8 codigo/rodar_experimentos.py
.venv/Scripts/python -X utf8 codigo/verificar_entrega.py
.venv/Scripts/python -X utf8 codigo/graficos.py
.venv/Scripts/python -X utf8 codigo/preparar_entrega.py
```

No Linux ou macOS, use `.venv/bin/python`. Os scripts de geração usam as saídas da execução completa. Para rodar apenas uma combinação, use filtros como `--problema TP14 --partida B --metodo LA`. A saída filtrada vai para `resultados/consulta/` por padrão. Use `--saida` para escolher outro destino. As funções, restrições e pontos ficam em `codigo/problemas.py`. Os parâmetros ficam em `Parametros`, em `codigo/otimizacao.py`.

## Saídas

| Arquivo | Conteúdo |
|---|---|
| [Relatório e manual](output/pdf/relatorio_trabalho3.pdf) | Modelagem, gráficos, comparação, Manual de Uso, matriz CReDiT e auditoria. |
| [Resumo CSV](resultados/resumo.csv) | Uma linha por execução, com ponto final, resíduos, iterações, custo e status. |
| [Trajetórias](resultados/trajetorias.json) | Pontos externos, valores das restrições, multiplicadores, métricas e estado do resolvedor interno. Inclui parâmetros e versões. |
| [Gráficos](resultados/graficos/) | Painéis G.1 a G.3 para as partidas A e B dos quatro problemas. |
| [Verificação](resultados/verificacao.json) | Conferência de derivadas, matriz de execuções e identidade da busca reutilizada. |
| [Auditoria](documentacao/auditoria/) | Resumo de prompts, contribuições da IA e descrição da correção E001. |

`tolerancias` indica que r ≤ 10⁻⁵ e a norma euclidiana do gradiente do Lagrangeano ≤ 10⁻⁴. A complementaridade tem coluna própria. A linha de SLSQP preserva o status nativo, e `tolerancias` no CSV informa se o resultado também atende aos dois limiares comuns. Na matriz CReDiT do PDF, a divisão de responsabilidades aguarda declaração da dupla.
