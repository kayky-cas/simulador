# Simulador de Rede de Filas

Simulador de eventos discretos para uma rede com qualquer quantidade de filas, servidores, capacidades e rotas probabilisticas.

## Como executar

O simulador roda apenas com Python 3. Se `PyYAML` estiver instalado, ele sera usado para ler o arquivo; caso contrario, o proprio simulador usa um leitor simples compativel com o formato da entrega.

Instalacao opcional da dependencia:

```bash
python3 -m pip install -r requirements.txt
```

Execute o modelo padrao da entrega:

```bash
python3 simulador.py modelo.yml
```

Se nenhum arquivo for informado, o simulador tenta carregar `modelo.yml`:

```bash
python3 simulador.py
```

## Formato do YAML

O arquivo de entrada deve conter:

- `random`: parametros do gerador congruente linear (`a`, `c`, `m`, `seed`).
- `simulation`: quantidade maxima de aleatorios (`random_count`) e chegada inicial (`first_arrival`).
- `arrivals`: fila que recebe chegadas externas e intervalo uniforme entre chegadas.
- `queues`: lista de filas com servidores, capacidade, atendimento uniforme e rotas.

Use `capacity: infinite` para fila sem limite. Em `routes`, use `target: exit` para saida do sistema. As probabilidades de cada fila devem somar `1.0`.

## Modelo da validacao

O arquivo `modelo.yml` representa a rede solicitada:

- Fila 1: `G/G/1`, atendimento entre 1 e 2 minutos, chegada externa entre 2 e 4 minutos.
- Fila 2: `G/G/2/5`, atendimento entre 4 e 6 minutos.
- Fila 3: `G/G/2/10`, atendimento entre 5 e 15 minutos.
- Primeiro cliente chega no tempo `2.0`.
- A simulacao encerra ao consumir o 100.000o numero pseudoaleatorio.

O resultado gerado para esse modelo esta em `resultado_modelo.txt`.
