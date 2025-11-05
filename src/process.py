"""Módulo que define a abstração de processos lógicos."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional

from .utils import ensure_power_of_two


@dataclass(slots=True)
class PageTableEntry:
    """Mapeia uma página lógica para um quadro físico."""

    page_number: int
    frame_number: int


@dataclass
class Process:
    """Representa um processo com memória lógica paginada."""

    pid: str
    size: int
    page_size: int
    logical_memory: bytearray = field(init=False)
    page_table: Dict[int, PageTableEntry] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.size <= 0:
            raise ValueError("O tamanho do processo deve ser positivo")
        if self.page_size <= 0:
            raise ValueError("O tamanho da página deve ser positivo")
        ensure_power_of_two(self.page_size, name="O tamanho da página")
        self.logical_memory = bytearray(self.size)

    # ------------------------------------------------------------------
    # Propriedades úteis
    # ------------------------------------------------------------------
    @property
    def total_pages(self) -> int:
        return (self.size + self.page_size - 1) // self.page_size

    @property
    def allocated_pages(self) -> List[int]:
        return sorted(self.page_table.keys())

    @property
    def allocated_frames(self) -> List[int]:
        return [self.page_table[page].frame_number for page in self.allocated_pages]

    # ------------------------------------------------------------------
    # Operações na tabela de páginas
    # ------------------------------------------------------------------
    def map_page(self, page_number: int, frame_number: int) -> None:
        self._validate_page_number(page_number)
        self.page_table[page_number] = PageTableEntry(page_number=page_number, frame_number=frame_number)

    def unmap_page(self, page_number: int) -> None:
        self.page_table.pop(page_number, None)

    def clear_mappings(self) -> None:
        self.page_table.clear()

    def get_frame_for_page(self, page_number: int) -> Optional[int]:
        entry = self.page_table.get(page_number)
        return entry.frame_number if entry else None

    def iter_page_table(self) -> Iterable[PageTableEntry]:
        for page_number in self.allocated_pages:
            yield self.page_table[page_number]

    # ------------------------------------------------------------------
    # Operações de leitura/escrita na memória lógica
    # ------------------------------------------------------------------
    def write_logical(self, offset: int, data: bytes | bytearray | memoryview) -> None:
        data_len = len(data)
        end = offset + data_len
        if offset < 0 or end > self.size:
            raise ValueError("Escrita fora dos limites da memória lógica do processo")
        self.logical_memory[offset:end] = data

    def read_logical(self, offset: int, length: int) -> bytes:
        end = offset + length
        if offset < 0 or end > self.size:
            raise ValueError("Leitura fora dos limites da memória lógica do processo")
        return bytes(self.logical_memory[offset:end])

    def logical_address_to_page(self, address: int) -> tuple[int, int]:
        if address < 0 or address >= self.size:
            raise ValueError("Endereço lógico fora dos limites do processo")
        page = address // self.page_size
        offset = address % self.page_size
        return page, offset

    # ------------------------------------------------------------------
    # Utilidades internas
    # ------------------------------------------------------------------
    def _validate_page_number(self, page_number: int) -> None:
        if page_number < 0 or page_number >= self.total_pages:
            raise ValueError("Número de página inválido para este processo")


