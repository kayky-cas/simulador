# Simulacao de Rede de Filas em um E-commerce

**Trabalho de avaliacao de modelo simulado**

Integrantes: Nome dos integrantes do grupo

---

## Realidade Simulada

O sistema representa o fluxo de processamento de pedidos em um e-commerce.

Depois que um pedido chega ao sistema, ele pode passar por:

- validacao antifraude;
- separacao e embalagem no estoque;
- atendimento ao cliente em caso de divergencia;
- saida do sistema por conclusao, cancelamento ou resolucao.

O objetivo da simulacao e identificar gargalos, perdas por capacidade finita e impactos de uma melhoria operacional.

---

## Modelo Atual da Rede de Filas

```mermaid
flowchart LR
    EXT[Chegadas externas<br/>U(2,4) min] --> A[ANTIFRAUDE<br/>G/G/2/12<br/>Servico U(3,6)]
    A -- 65% --> S[SEPARACAO<br/>G/G/2/8<br/>Servico U(6,12)]
    A -- 15% --> C[ATENDIMENTO<br/>G/G/1/6<br/>Servico U(8,14)]
    A -- 20% --> OUT[Saida]
    S -- 70% --> OUT
    S -- 20% --> C
    S -- 10% --> A
    C -- 50% --> A
    C -- 30% --> S
    C -- 20% --> OUT
```

A rede possui retornos entre filas, portanto nao e um modelo em tandem simples.

---

## Parametros do Modelo Atual

Chegadas externas:

- primeira chegada no tempo `2,0` minutos;
- intervalo entre chegadas: `U(2,4)` minutos;
- entrada externa na fila `ANTIFRAUDE`.

| Fila | Kendall | Servidores | Capacidade | Atendimento |
|---|---:|---:|---:|---:|
| ANTIFRAUDE | G/G/2/12 | 2 | 12 | U(3,6) |
| SEPARACAO | G/G/2/8 | 2 | 8 | U(6,12) |
| ATENDIMENTO | G/G/1/6 | 1 | 6 | U(8,14) |

Simulacao:

- 100.000 numeros pseudoaleatorios;
- semente `8`;
- gerador congruente linear com `a = 24`, `c = 6`, `m = 2003`.

---

## Resultados do Modelo Atual

Tempo global simulado: `57132,7858` minutos.

Perdas totais na rede: `4541` pedidos.

| Fila | Entraram | Atendidos | Perdidos | N | X | U | W |
|---|---:|---:|---:|---:|---:|---:|---:|
| ANTIFRAUDE | 22807 | 22805 | 0 | 2,430959 | 0,399158 | 0,899292 | 6,090220 |
| SEPARACAO | 16446 | 12682 | 3757 | 6,860944 | 0,221974 | 0,999403 | 30,908756 |
| ATENDIMENTO | 5785 | 4997 | 784 | 3,697147 | 0,087463 | 0,962524 | 42,271020 |

Onde:

- `N`: populacao media;
- `X`: vazao;
- `U`: utilizacao;
- `W`: tempo medio de resposta.

---

## Probabilidades dos Estados: Modelo Atual

| Estado | ANTIFRAUDE | SEPARACAO | ATENDIMENTO |
|---:|---:|---:|---:|
| 0 | 0,002505 | 0,000288 | 0,037476 |
| 1 | 0,196405 | 0,000618 | 0,085734 |
| 2 | 0,391511 | 0,003304 | 0,123943 |
| 3 | 0,258806 | 0,008695 | 0,165961 |
| 4 | 0,102121 | 0,023330 | 0,207221 |
| 5 | 0,032336 | 0,064521 | 0,241232 |
| 6 | 0,010906 | 0,203193 | 0,138434 |
| 7 | 0,003939 | 0,375862 | - |
| 8 | 0,001303 | 0,320190 | - |
| 9 | 0,000164 | - | - |
| 10 | 0,000004 | - | - |

---

## Gargalos Identificados

`SEPARACAO` e o principal gargalo do modelo atual:

- utilizacao media de `0,999403`;
- probabilidade de estar cheia: `0,320190`;
- maior volume de perdas: `3757` pedidos;
- tempo medio de resposta: `30,91` minutos.

`ATENDIMENTO` tambem apresenta restricao relevante:

- apenas 1 servidor;
- utilizacao media de `0,962524`;
- `784` perdas;
- tempo medio de resposta: `42,27` minutos.

---

## Proposta de Melhoria

A proposta altera os parametros das filas mais criticas.

| Fila | Modelo atual | Modelo melhorado | Objetivo |
|---|---:|---:|---|
| SEPARACAO | 2 servidores, capacidade 8 | 3 servidores, capacidade 12 | Reduzir saturacao e perdas |
| ATENDIMENTO | 1 servidor, capacidade 6 | 2 servidores, capacidade 8 | Reduzir espera e perdas |
| ANTIFRAUDE | 2 servidores, capacidade 12 | Sem alteracao | Manter o ponto de entrada estavel |

As probabilidades de roteamento foram mantidas para comparar o efeito da melhoria de capacidade e servidores.

---

## Modelo Melhorado da Rede de Filas

```mermaid
flowchart LR
    EXT[Chegadas externas<br/>U(2,4) min] --> A[ANTIFRAUDE<br/>G/G/2/12<br/>Servico U(3,6)]
    A -- 65% --> S[SEPARACAO<br/>G/G/3/12<br/>Servico U(6,12)]
    A -- 15% --> C[ATENDIMENTO<br/>G/G/2/8<br/>Servico U(8,14)]
    A -- 20% --> OUT[Saida]
    S -- 70% --> OUT
    S -- 20% --> C
    S -- 10% --> A
    C -- 50% --> A
    C -- 30% --> S
    C -- 20% --> OUT
```

Mudancas no desenho:

- `SEPARACAO`: `G/G/2/8` passa para `G/G/3/12`;
- `ATENDIMENTO`: `G/G/1/6` passa para `G/G/2/8`.

---

## Resultados do Modelo Melhorado

Tempo global simulado: `48762,9186` minutos.

Perdas totais na rede: `126` pedidos.

| Fila | Entraram | Atendidos | Perdidos | N | X | U | W |
|---|---:|---:|---:|---:|---:|---:|---:|
| ANTIFRAUDE | 20702 | 20658 | 38 | 4,054182 | 0,423642 | 0,951734 | 9,569839 |
| SEPARACAO | 15190 | 15099 | 82 | 4,920780 | 0,309641 | 0,927849 | 15,891885 |
| ATENDIMENTO | 6139 | 6132 | 6 | 1,949284 | 0,125751 | 0,690395 | 15,501109 |

---

## Probabilidades dos Estados: Modelo Melhorado

| Estado | ANTIFRAUDE | SEPARACAO | ATENDIMENTO |
|---:|---:|---:|---:|
| 0 | 0,001297 | 0,005909 | 0,166278 |
| 1 | 0,093938 | 0,042648 | 0,286653 |
| 2 | 0,214204 | 0,113431 | 0,245332 |
| 3 | 0,197417 | 0,170810 | 0,147563 |
| 4 | 0,142674 | 0,175720 | 0,082875 |
| 5 | 0,105241 | 0,142310 | 0,042685 |
| 6 | 0,081278 | 0,106687 | 0,018168 |
| 7 | 0,063889 | 0,074646 | 0,008219 |
| 8 | 0,043033 | 0,056159 | 0,002226 |
| 9 | 0,025097 | 0,044420 | - |
| 10 | 0,017358 | 0,036149 | - |
| 11 | 0,010809 | 0,022099 | - |
| 12 | 0,003766 | 0,009010 | - |

---

## Comparacao dos Resultados

| Indicador | Modelo atual | Modelo melhorado | Variacao |
|---|---:|---:|---:|
| Perdas totais | 4541 | 126 | -97,23% |
| Perdas em SEPARACAO | 3757 | 82 | -97,82% |
| Perdas em ATENDIMENTO | 784 | 6 | -99,23% |
| W em SEPARACAO | 30,908756 | 15,891885 | -48,59% |
| W em ATENDIMENTO | 42,271020 | 15,501109 | -63,33% |
| U em SEPARACAO | 0,999403 | 0,927849 | -7,16% |
| U em ATENDIMENTO | 0,962524 | 0,690395 | -28,27% |

---

## Interpretacao da Comparacao

A melhoria reduziu fortemente as perdas e os tempos de resposta nas filas criticas.

Principais efeitos:

- perdas totais cairam de `4541` para `126`;
- `SEPARACAO` deixou de operar praticamente saturada;
- `ATENDIMENTO` passou a ter utilizacao mais controlada;
- o tempo medio de resposta em `ATENDIMENTO` caiu de `42,27` para `15,50` minutos.

O aumento de servidores e capacidade foi suficiente para reduzir o impacto dos retornos internos da rede.

---

## Conclusoes Finais

O modelo inicial mostrou que a fila `SEPARACAO` era o principal gargalo do sistema, seguida por `ATENDIMENTO`.

A proposta de melhoria atacou diretamente esses pontos, aumentando servidores e capacidade nas filas mais pressionadas.

Com a simulacao do modelo melhorado, observou-se:

- reducao de `97,23%` nas perdas totais;
- melhora significativa no tempo de resposta das filas criticas;
- reducao da saturacao do atendimento;
- manutencao da mesma logica de roteamento, permitindo comparacao direta entre os cenarios.

Assim, a melhoria proposta apresenta ganho operacional claro para o processamento de pedidos do e-commerce.

---

## Arquivos Utilizados

| Arquivo | Descricao |
|---|---|
| `ecommerce-atual.yml` | Modelo inicial da rede de filas |
| `ecommerce-melhorado.yml` | Modelo com parametros de melhoria |
| `resultado_ecommerce_atual.txt` | Resultado bruto da simulacao inicial |
| `resultado_ecommerce_melhorado.txt` | Resultado bruto da simulacao melhorada |
| `relatorio_ecommerce.md` | Relatorio textual completo |
