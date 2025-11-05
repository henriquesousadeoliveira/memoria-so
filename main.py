"""Ponto de entrada para o simulador de memória paginada."""

from __future__ import annotations

import argparse
import sys
from typing import Optional

from src.cli import CommandLineInterface
from src.config import SimulationConfig
from src.manager import MemoryManager
from src.memory import PhysicalMemory
from src.utils import ensure_power_of_two


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Simulador de gerenciamento de memória paginada")
    parser.add_argument(
        "--physical-memory",
        type=int,
        default=256,
        help="Tamanho da memória física em bytes (potência de dois)",
    )
    parser.add_argument(
        "--page-size",
        type=int,
        default=16,
        help="Tamanho da página/quadro em bytes (potência de dois)",
    )
    parser.add_argument(
        "--max-process-size",
        type=int,
        default=128,
        help="Tamanho máximo permitido para um processo em bytes (potência de dois)",
    )
    return parser.parse_args(argv)


def build_config(args: argparse.Namespace) -> SimulationConfig:
    physical = args.physical_memory
    page_size = args.page_size
    max_process = args.max_process_size

    if physical <= 0 or page_size <= 0 or max_process <= 0:
        raise ValueError("Todos os tamanhos devem ser positivos")

    ensure_power_of_two(physical, name="O tamanho da memória física")
    ensure_power_of_two(page_size, name="O tamanho da página")
    ensure_power_of_two(max_process, name="O tamanho máximo do processo")

    if physical < page_size:
        raise ValueError("A memória física deve ser maior ou igual ao tamanho do quadro")
    if max_process > physical:
        raise ValueError("O tamanho máximo do processo não pode exceder a memória física")
    if physical % page_size != 0:
        raise ValueError("A memória física deve ser múltiplo do tamanho do quadro")

    return SimulationConfig(
        physical_memory_size=physical,
        page_size=page_size,
        max_process_size=max_process,
    )


def main(argv: Optional[list[str]] = None) -> int:
    try:
        args = parse_args(argv)
        config = build_config(args)
    except ValueError as exc:
        print(f"Configuração inválida: {exc}")
        return 1

    physical_memory = PhysicalMemory(size=config.physical_memory_size, frame_size=config.page_size)
    manager = MemoryManager(
        physical_memory,
        page_size=config.page_size,
        max_process_size=config.max_process_size,
    )
    cli = CommandLineInterface(manager)

    try:
        cli.run()
    except KeyboardInterrupt:
        print("\nEncerrando simulador...")

    return 0


if __name__ == "__main__":
    sys.exit(main())

