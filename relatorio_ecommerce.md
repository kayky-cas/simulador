# Avaliacao de Modelo Simulado: Fluxo de Pedidos em E-commerce

## 1. Problematica

O sistema modelado representa o processamento de pedidos de um e-commerce. Apos a chegada de um pedido, ele passa por validacao antifraude, pode seguir para separacao em estoque, pode exigir atendimento ao cliente em caso de divergencia, ou pode sair do sistema quando o processamento termina ou o pedido e cancelado.

O objetivo da simulacao e identificar gargalos, perdas de clientes/pedidos por capacidade finita e impactos de uma proposta de melhoria operacional.

## 2. Rede de Filas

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

O modelo nao e uma rede em tandem simples, pois existem retornos de `SEPARACAO` para `ANTIFRAUDE` e de `ATENDIMENTO` para `ANTIFRAUDE` e `SEPARACAO`.

## 3. Parametros da Simulacao

Foram utilizados 100.000 numeros pseudoaleatorios, semente 8, primeiro pedido chegando no tempo 2,0 minutos e gerador congruente linear com `a = 24`, `c = 6` e `m = 2003`.

| Fila | Funcao no sistema | Kendall atual | Atendimento | Capacidade | Servidores |
|---|---|---:|---:|---:|---:|
| ANTIFRAUDE | Validacao de pagamento e risco | G/G/2/12 | U(3,6) | 12 | 2 |
| SEPARACAO | Separacao e embalagem | G/G/2/8 | U(6,12) | 8 | 2 |
| ATENDIMENTO | Resolucao de divergencias | G/G/1/6 | U(8,14) | 6 | 1 |

## 4. Resultado da Situacao Atual

Tempo global simulado: 57132,7858 minutos. Total de perdas na rede: 4541 pedidos.

| Fila | Entraram | Atendidos | Perdidos | Populacao N | Vazao X | Utilizacao U | Tempo resposta W |
|---|---:|---:|---:|---:|---:|---:|---:|
| ANTIFRAUDE | 22807 | 22805 | 0 | 2,430959 | 0,399158 | 0,899292 | 6,090220 |
| SEPARACAO | 16446 | 12682 | 3757 | 6,860944 | 0,221974 | 0,999403 | 30,908756 |
| ATENDIMENTO | 5785 | 4997 | 784 | 3,697147 | 0,087463 | 0,962524 | 42,271020 |

Distribuicoes de probabilidade por estado:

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

A fila `SEPARACAO` e o gargalo principal: fica praticamente sempre com todos os servidores ocupados, tem probabilidade de 0,320190 de estar cheia e concentra 3757 perdas. A fila `ATENDIMENTO` tambem e critica, com utilizacao de 0,962524, tempo medio de resposta de 42,271020 minutos e 784 perdas.

## 5. Modelo com Melhorias

Foram propostas duas alteracoes:

| Fila | Antes | Depois | Justificativa |
|---|---:|---:|---|
| SEPARACAO | 2 servidores, capacidade 8 | 3 servidores, capacidade 12 | Reduzir saturacao e perdas no principal gargalo |
| ATENDIMENTO | 1 servidor, capacidade 6 | 2 servidores, capacidade 8 | Reduzir tempo de resposta e retornos represados |

O antifraude foi mantido sem alteracao para isolar o efeito das melhorias nas filas mais criticas.

## 6. Resultado da Situacao Melhorada

Tempo global simulado: 48762,9186 minutos. Total de perdas na rede: 126 pedidos.

| Fila | Entraram | Atendidos | Perdidos | Populacao N | Vazao X | Utilizacao U | Tempo resposta W |
|---|---:|---:|---:|---:|---:|---:|---:|
| ANTIFRAUDE | 20702 | 20658 | 38 | 4,054182 | 0,423642 | 0,951734 | 9,569839 |
| SEPARACAO | 15190 | 15099 | 82 | 4,920780 | 0,309641 | 0,927849 | 15,891885 |
| ATENDIMENTO | 6139 | 6132 | 6 | 1,949284 | 0,125751 | 0,690395 | 15,501109 |

Distribuicoes de probabilidade por estado:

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

## 7. Comparacao e Conclusao

| Indicador | Atual | Melhorado | Variacao |
|---|---:|---:|---:|
| Perdas totais | 4541 | 126 | -97,23% |
| Perdas em SEPARACAO | 3757 | 82 | -97,82% |
| Perdas em ATENDIMENTO | 784 | 6 | -99,23% |
| W em SEPARACAO | 30,908756 | 15,891885 | -48,59% |
| W em ATENDIMENTO | 42,271020 | 15,501109 | -63,33% |
| U em SEPARACAO | 0,999403 | 0,927849 | -7,16% |
| U em ATENDIMENTO | 0,962524 | 0,690395 | -28,27% |

A situacao atual apresenta saturacao em `SEPARACAO`, que opera com utilizacao media praticamente igual a 100% e alta probabilidade de lotacao. O `ATENDIMENTO` tambem compromete o sistema, pois possui apenas um servidor, alto tempo de resposta e perdas relevantes.

Com a melhoria, a perda total cai de 4541 para 126 pedidos. O maior ganho aparece nas filas que receberam reforco: `SEPARACAO` reduz seu tempo medio de resposta de 30,91 para 15,89 minutos e `ATENDIMENTO` reduz de 42,27 para 15,50 minutos. Portanto, o modelo melhorado apresenta desempenho superior e elimina a maior parte das perdas sem alterar a logica de roteamento do sistema.

Arquivos de apoio:

| Arquivo | Descricao |
|---|---|
| `ecommerce-atual.yml` | Modelo da situacao atual |
| `ecommerce-melhorado.yml` | Modelo com melhorias |
| `resultado_ecommerce_atual.txt` | Saida bruta da simulacao atual |
| `resultado_ecommerce_melhorado.txt` | Saida bruta da simulacao melhorada |
