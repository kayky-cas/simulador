def NextRandom():
    global previous, count
    if count <= 0:
        return None

    previous = ((a * previous) + c) % M
    count -= 1
    return previous / M


def Uniform(low, high):
    x = NextRandom()
    if x is None:
        return None
    return low + ((high - low) * x)


tempoGlobal = 0.0
ultimoTempo = 0.0

servidores = 1
K = 5

chegadaMin = 2.0
chegadaMax = 5.0
atendimentoMin = 3.0
atendimentoMax = 5.0

clientesSistema = 0
fila = []
emAtendimento = []

proximaChegada = 0.0

times = []
perdidos = 0
chegaram = 0
atendidos = 0


def inicializar(quantidade_servidores, capacidade, c_min, c_max, a_min, a_max):
    global tempoGlobal, ultimoTempo
    global servidores, K
    global chegadaMin, chegadaMax, atendimentoMin, atendimentoMax
    global clientesSistema, fila, emAtendimento
    global proximaChegada, saidas
    global times, perdidos, chegaram, atendidos

    servidores = quantidade_servidores
    K = capacidade

    chegadaMin = c_min
    chegadaMax = c_max
    atendimentoMin = a_min
    atendimentoMax = a_max

    tempoGlobal = 0.0
    ultimoTempo = 0.0

    clientesSistema = 0
    fila = []
    emAtendimento = []
    saidas = []

    proximaChegada = 0.0

    times = [0.0 for _ in range(K + 1)]

    perdidos = 0
    chegaram = 0
    atendidos = 0


def atualizarTempos(novoTempo):
    global ultimoTempo, clientesSistema, times
    delta = novoTempo - ultimoTempo
    if 0 <= clientesSistema <= K:
        times[clientesSistema] += delta
    ultimoTempo = novoTempo


def NextEvent():
    global proximaChegada, saidas

    menorSaida = min(saidas) if len(saidas) > 0 else None

    if proximaChegada is None and menorSaida is None:
        return None, None

    isMenorSaida = menorSaida is None or proximaChegada <= menorSaida

    if proximaChegada is not None and isMenorSaida:
        return "CHEGADA", proximaChegada

    return "SAIDA", menorSaida


def agendarProximaChegada():
    global proximaChegada, tempoGlobal
    intervalo = Uniform(chegadaMin, chegadaMax)
    if intervalo is None:
        proximaChegada = None
    else:
        proximaChegada = tempoGlobal + intervalo


def agendarSaida():
    global tempoGlobal, saidas
    tempoAtendimento = Uniform(atendimentoMin, atendimentoMax)
    if tempoAtendimento is None:
        return False
    saidas.append(tempoGlobal + tempoAtendimento)
    return True


def CHEGADA():
    global tempoGlobal, clientesSistema, perdidos, chegaram
    global fila, emAtendimento

    chegaram += 1

    if clientesSistema >= K:
        perdidos += 1
    else:
        clientesSistema += 1

        if len(emAtendimento) < servidores:
            emAtendimento.append("cliente")
            ok = agendarSaida()
            if not ok:
                return False
        else:
            fila.append("cliente")

    agendarProximaChegada()
    return True


def SAIDA():
    global clientesSistema, atendidos
    global fila, emAtendimento, saidas

    atendidos += 1
    clientesSistema -= 1

    menorSaida = min(saidas)
    saidas.remove(menorSaida)

    if len(emAtendimento) > 0:
        emAtendimento.pop(0)

    if len(fila) > 0:
        fila.pop(0)
        emAtendimento.append("cliente")
        ok = agendarSaida()
        if not ok:
            return False

    return True


def simular():
    global tempoGlobal

    while True:
        evento, tempoEvento = NextEvent()

        if evento is None:
            break

        atualizarTempos(tempoEvento)
        tempoGlobal = tempoEvento

        if evento == "CHEGADA":
            ok = CHEGADA()
            if not ok:
                break
        elif evento == "SAIDA":
            ok = SAIDA()
            if not ok:
                break


def imprimirResultados(titulo):
    print(titulo)
    print(f"Tempo total de simulação: {tempoGlobal:.4f}")
    print(f"Clientes que chegaram: {chegaram}")
    print(f"Clientes atendidos: {atendidos}")
    print(f"Clientes perdidos: {perdidos}")
    print()

    print("Estado | Tempo acumulado | Probabilidade")
    for i in range(K + 1):
        prob = times[i] / tempoGlobal if tempoGlobal > 0 else 0.0
        print(f"{i:>6} | {times[i]:>15.4f} | {prob:>11.6f}")

    print()

    populacaoMedia = 0.0
    for i in range(K + 1):
        prob = times[i] / tempoGlobal if tempoGlobal > 0 else 0.0
        populacaoMedia += i * prob

    print(f"População média: {populacaoMedia:.6f}")


a = 24
c = 6
M = 2003
previous = 8
count = 100000

inicializar(
    quantidade_servidores=1,
    capacidade=5,
    c_min=2.0,
    c_max=5.0,
    a_min=3.0,
    a_max=5.0
)

simular()
imprimirResultados("Simulação G/G/1/5:")

previous = 8
count = 100000

inicializar(
    quantidade_servidores=2,
    capacidade=5,
    c_min=2.0,
    c_max=5.0,
    a_min=3.0,
    a_max=5.0
)

simular()
imprimirResultados("Simulação G/G/2/5:")
