#!/usr/bin/env python3
from __future__ import annotations

import heapq
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


EXIT_TARGETS = {"exit", "saida", "out", "outside", None}


class RandomLimitReached(Exception):
    pass


class LinearCongruentialGenerator:
    def __init__(self, a: int, c: int, m: int, seed: int, count: int) -> None:
        self.a = a
        self.c = c
        self.m = m
        self.previous = seed
        self.remaining = count
        self.used = 0

    def next(self) -> float:
        if self.remaining <= 0:
            raise RandomLimitReached

        self.previous = ((self.a * self.previous) + self.c) % self.m
        self.remaining -= 1
        self.used += 1
        return self.previous / self.m

    def uniform(self, low: float, high: float) -> float:
        return low + ((high - low) * self.next())


@dataclass
class Route:
    probability: float
    target: str | None


@dataclass
class QueueModel:
    id: str
    servers: int
    capacity: int | None
    service_min: float
    service_max: float
    routes: list[Route]
    customers: int = 0
    busy_servers: int = 0
    lost: int = 0
    entered: int = 0
    completed: int = 0
    state_times: list[float] = field(default_factory=lambda: [0.0])

    def has_space(self) -> bool:
        return self.capacity is None or self.customers < self.capacity

    def ensure_state(self, state: int) -> None:
        while len(self.state_times) <= state:
            self.state_times.append(0.0)

    def add_time(self, delta: float) -> None:
        self.ensure_state(self.customers)
        self.state_times[self.customers] += delta

    def label(self) -> str:
        capacity = "" if self.capacity is None else f"/{self.capacity}"
        return f"G/G/{self.servers}{capacity}"


@dataclass(order=True)
class Event:
    time: float
    sequence: int
    kind: str = field(compare=False)
    queue_id: str = field(compare=False)


class Simulator:
    def __init__(self, config: dict[str, Any]) -> None:
        random_config = config["random"]
        simulation_config = config["simulation"]

        self.rng = LinearCongruentialGenerator(
            a=int(random_config["a"]),
            c=int(random_config["c"]),
            m=int(random_config["m"]),
            seed=int(random_config["seed"]),
            count=int(simulation_config["random_count"]),
        )

        self.arrivals = config["arrivals"]
        self.queues = self._build_queues(config["queues"])
        self.clock = 0.0
        self.last_time = 0.0
        self.sequence = 0
        self.events: list[Event] = []
        self.stopped_by_random_limit = False

        first_arrival = float(simulation_config["first_arrival"])
        arrival_queue = str(self.arrivals["queue"])
        self.schedule("external_arrival", arrival_queue, first_arrival)

    def _build_queues(self, queue_configs: list[dict[str, Any]]) -> dict[str, QueueModel]:
        queues: dict[str, QueueModel] = {}

        for queue_config in queue_configs:
            queue_id = str(queue_config["id"])
            if queue_id in queues:
                raise ValueError(f"Fila duplicada no modelo: {queue_id}")

            service = queue_config["service"]
            capacity_value = queue_config.get("capacity")
            capacity = None if capacity_value in (
                None, "infinite", "inf") else int(capacity_value)
            routes = [
                Route(float(route["probability"]),
                      self._normalize_target(route.get("target")))
                for route in queue_config["routes"]
            ]

            if int(queue_config["servers"]) <= 0:
                raise ValueError(
                    f"A fila {queue_id} precisa ter ao menos um servidor.")
            if capacity is not None and capacity < int(queue_config["servers"]):
                raise ValueError(f"A capacidade da fila {
                                 queue_id} nao pode ser menor que os servidores.")

            queues[queue_id] = QueueModel(
                id=queue_id,
                servers=int(queue_config["servers"]),
                capacity=capacity,
                service_min=float(service["min"]),
                service_max=float(service["max"]),
                routes=routes,
            )

        for queue in queues.values():
            probability_sum = sum(route.probability for route in queue.routes)
            if abs(probability_sum - 1.0) > 0.000001:
                raise ValueError(f"As rotas da fila {queue.id} somam {
                                 probability_sum:.6f}, nao 1.0.")
            for route in queue.routes:
                if route.target is not None and route.target not in queues:
                    raise ValueError(
                        f"A fila {queue.id} possui rota para fila inexistente: {route.target}")

        return queues

    def _normalize_target(self, target: Any) -> str | None:
        if isinstance(target, str) and target.lower() in EXIT_TARGETS:
            return None
        if target in EXIT_TARGETS:
            return None
        return str(target)

    def schedule(self, kind: str, queue_id: str, time: float) -> None:
        self.sequence += 1
        heapq.heappush(self.events, Event(time, self.sequence, kind, queue_id))

    def update_times(self, new_time: float) -> None:
        delta = new_time - self.last_time
        if delta < -0.000000001:
            raise ValueError("Evento fora de ordem cronologica.")

        for queue in self.queues.values():
            queue.add_time(delta)
        self.last_time = new_time

    def run(self) -> None:
        while self.events:
            event = heapq.heappop(self.events)
            self.update_times(event.time)
            self.clock = event.time

            try:
                if event.kind == "external_arrival":
                    self.handle_external_arrival(event.queue_id)
                elif event.kind == "service_completion":
                    self.handle_service_completion(event.queue_id)
                else:
                    raise ValueError(f"Evento desconhecido: {event.kind}")
            except RandomLimitReached:
                self.stopped_by_random_limit = True
                break

            if self.rng.remaining == 0:
                self.stopped_by_random_limit = True
                break

    def handle_external_arrival(self, queue_id: str) -> None:
        self.enter_queue(queue_id)
        interval = self.rng.uniform(
            float(self.arrivals["min"]), float(self.arrivals["max"]))
        self.schedule("external_arrival", queue_id, self.clock + interval)

    def handle_service_completion(self, queue_id: str) -> None:
        queue = self.queues[queue_id]
        queue.completed += 1
        queue.customers -= 1
        queue.busy_servers -= 1

        target = self.choose_route(queue)
        if target is not None:
            self.enter_queue(target)

        if queue.busy_servers < queue.servers and queue.customers > queue.busy_servers:
            self.start_service(queue)

    def enter_queue(self, queue_id: str) -> None:
        queue = self.queues[queue_id]
        queue.entered += 1

        if not queue.has_space():
            queue.lost += 1
            return

        queue.customers += 1
        queue.ensure_state(queue.customers)

        if queue.busy_servers < queue.servers:
            self.start_service(queue)

    def start_service(self, queue: QueueModel) -> None:
        queue.busy_servers += 1
        service_time = self.rng.uniform(queue.service_min, queue.service_max)
        self.schedule("service_completion", queue.id,
                      self.clock + service_time)

    def choose_route(self, queue: QueueModel) -> str | None:
        draw = self.rng.next()
        cumulative = 0.0

        for route in queue.routes:
            cumulative += route.probability
            if draw < cumulative or abs(cumulative - 1.0) < 0.000001:
                return route.target

        return queue.routes[-1].target

    def report(self) -> str:
        lines = [
            "Simulacao de rede de filas",
            f"Tempo global da simulacao: {self.clock:.4f}",
            f"Numeros pseudoaleatorios utilizados: {self.rng.used}",
            f"Encerrada por limite de aleatorios: {
                'sim' if self.stopped_by_random_limit else 'nao'}",
            "",
        ]

        total_lost = 0
        for queue_id in sorted(self.queues, key=self._queue_sort_key):
            queue = self.queues[queue_id]
            total_lost += queue.lost
            lines.extend(self.queue_report(queue))
            lines.append("")

        lines.append(f"Total de clientes perdidos na rede: {total_lost}")
        return "\n".join(lines)

    def queue_report(self, queue: QueueModel) -> list[str]:
        lines = [
            f"Fila {queue.id} ({queue.label()})",
            f"Clientes que entraram: {queue.entered}",
            f"Clientes atendidos: {queue.completed}",
            f"Clientes perdidos: {queue.lost}",
            "Estado | Tempo acumulado | Probabilidade",
        ]

        population_mean = 0.0
        for state, accumulated_time in enumerate(queue.state_times):
            probability = accumulated_time / self.clock if self.clock > 0 else 0.0
            population_mean += state * probability
            lines.append(f"{state:>6} | {accumulated_time:>15.4f} | {
                         probability:>12.6f}")

        lines.append(f"Populacao media: {population_mean:.6f}")
        return lines

    def _queue_sort_key(self, queue_id: str) -> tuple[int, str]:
        return (0, f"{int(queue_id):09d}") if queue_id.isdigit() else (1, queue_id)


def load_model(path: Path) -> dict[str, Any]:
    try:
        import yaml  # type: ignore
    except ModuleNotFoundError:
        return load_simple_yaml(path)

    with path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)

    if not isinstance(data, dict):
        raise ValueError("O arquivo YAML deve conter um objeto na raiz.")
    return data


def load_simple_yaml(path: Path) -> dict[str, Any]:
    lines: list[tuple[int, str]] = []
    with path.open("r", encoding="utf-8") as file:
        for raw_line in file:
            line = raw_line.split("#", 1)[0].rstrip()
            if not line.strip():
                continue
            indent = len(line) - len(line.lstrip(" "))
            lines.append((indent, line.strip()))

    data, index = parse_yaml_block(lines, 0, 0)
    if index != len(lines):
        raise ValueError("Nao foi possivel interpretar todo o arquivo YAML.")
    if not isinstance(data, dict):
        raise ValueError("O arquivo YAML deve conter um objeto na raiz.")
    return data


def parse_yaml_block(lines: list[tuple[int, str]], index: int, indent: int) -> tuple[Any, int]:
    if index >= len(lines):
        return {}, index

    current_indent, content = lines[index]
    if current_indent < indent:
        return {}, index
    if current_indent != indent:
        raise ValueError(f"Indentacao invalida na linha: {content}")

    if content.startswith("- "):
        return parse_yaml_list(lines, index, indent)
    return parse_yaml_mapping(lines, index, indent)


def parse_yaml_list(lines: list[tuple[int, str]], index: int, indent: int) -> tuple[list[Any], int]:
    values: list[Any] = []

    while index < len(lines):
        current_indent, content = lines[index]
        if current_indent != indent or not content.startswith("- "):
            break

        item_content = content[2:].strip()
        index += 1

        if not item_content:
            value, index = parse_yaml_block(lines, index, indent + 2)
            values.append(value)
            continue

        if ":" in item_content:
            item = parse_inline_mapping(item_content)
            if index < len(lines) and lines[index][0] > indent:
                nested, index = parse_yaml_mapping(lines, index, indent + 2)
                item.update(nested)
            values.append(item)
        else:
            values.append(parse_scalar(item_content))

    return values, index


def parse_yaml_mapping(lines: list[tuple[int, str]], index: int, indent: int) -> tuple[dict[str, Any], int]:
    values: dict[str, Any] = {}

    while index < len(lines):
        current_indent, content = lines[index]
        if current_indent < indent:
            break
        if current_indent != indent:
            raise ValueError(f"Indentacao invalida na linha: {content}")
        if content.startswith("- "):
            break

        key, raw_value = split_key_value(content)
        index += 1

        if raw_value == "":
            value, index = parse_yaml_block(lines, index, indent + 2)
            values[key] = value
        else:
            values[key] = parse_scalar(raw_value)

    return values, index


def parse_inline_mapping(content: str) -> dict[str, Any]:
    key, raw_value = split_key_value(content)
    return {key: parse_scalar(raw_value)}


def split_key_value(content: str) -> tuple[str, str]:
    if ":" not in content:
        raise ValueError(f"Linha YAML invalida: {content}")
    key, raw_value = content.split(":", 1)
    return key.strip().strip("\"'"), raw_value.strip()


def parse_scalar(value: str) -> Any:
    if value in ("", "null", "Null", "NULL", "~"):
        return None
    if value in ("true", "True", "TRUE"):
        return True
    if value in ("false", "False", "FALSE"):
        return False
    if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
        return value[1:-1]
    if value.lower() in ("inf", "infinite"):
        return "infinite"

    try:
        if any(character in value for character in (".", "e", "E")):
            return float(value)
        return int(value)
    except ValueError:
        return value


def main(argv: list[str]) -> int:
    model_path = Path(argv[1]) if len(argv) > 1 else Path("modelo.yml")
    if not model_path.exists():
        print(f"Arquivo de modelo nao encontrado: {
              model_path}", file=sys.stderr)
        return 1

    try:
        config = load_model(model_path)
        simulator = Simulator(config)
        simulator.run()
    except (KeyError, TypeError, ValueError) as exc:
        print(f"Erro no modelo: {exc}", file=sys.stderr)
        return 1

    print(simulator.report())
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
