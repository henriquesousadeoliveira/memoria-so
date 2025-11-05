"""Configurações padrão para o simulador de memória paginada."""

from dataclasses import dataclass


@dataclass
class SimulationConfig:
    """Estrutura de configuração do simulador."""

    physical_memory_size: int
    max_process_size: int
    page_size: int



