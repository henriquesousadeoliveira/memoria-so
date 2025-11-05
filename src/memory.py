"""Módulo responsável pela abstração da memória física."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Iterator, List, Optional

from .utils import ensure_power_of_two


@dataclass(slots=True)
class FrameMetadata:
    """Representa um quadro (frame) da memória física."""

    index: int
    start: int
    size: int
    owner_pid: Optional[str] = None
    owner_page: Optional[int] = None

    @property
    def end(self) -> int:
        return self.start + self.size

    @property
    def is_free(self) -> bool:
        return self.owner_pid is None

    def clear_owner(self) -> None:
        self.owner_pid = None
        self.owner_page = None


class PhysicalMemory:
    """Representa a memória física e seus quadros."""

    def __init__(self, size: int, frame_size: int) -> None:
        if size <= 0:
            raise ValueError("O tamanho da memória física deve ser positivo")
        if frame_size <= 0:
            raise ValueError("O tamanho do quadro deve ser positivo")
        ensure_power_of_two(size, name="O tamanho da memória física")
        ensure_power_of_two(frame_size, name="O tamanho do quadro")
        if size % frame_size != 0:
            raise ValueError("O tamanho da memória deve ser múltiplo do tamanho do quadro")

        self.size = size
        self.frame_size = frame_size
        self._buffer = bytearray(size)
        self._frames: List[FrameMetadata] = [
            FrameMetadata(index=i, start=i * frame_size, size=frame_size) for i in range(size // frame_size)
        ]
        # Pilha de quadros livres (último elemento é o próximo a ser alocado)
        self._free_frames: List[int] = list(range(len(self._frames) - 1, -1, -1))

    # ------------------------------------------------------------------
    # Propriedades e informações gerais
    # ------------------------------------------------------------------
    @property
    def total_frames(self) -> int:
        return len(self._frames)

    @property
    def free_frame_count(self) -> int:
        return len(self._free_frames)

    @property
    def used_frame_count(self) -> int:
        return self.total_frames - self.free_frame_count

    @property
    def free_memory_bytes(self) -> int:
        return self.free_frame_count * self.frame_size

    @property
    def used_memory_bytes(self) -> int:
        return self.used_frame_count * self.frame_size

    @property
    def free_percentage(self) -> float:
        if self.total_frames == 0:
            return 0.0
        return (self.free_frame_count / self.total_frames) * 100

    def free_frames(self) -> List[int]:
        """Retorna uma lista ordenada de quadros livres."""

        return sorted(self._free_frames)

    def can_allocate(self, required_frames: int) -> bool:
        return self.free_frame_count >= required_frames

    def frames(self) -> Iterator[FrameMetadata]:
        """Itera sobre todos os quadros."""

        yield from self._frames

    # ------------------------------------------------------------------
    # Operações de alocação/liberação
    # ------------------------------------------------------------------
    def allocate_frame(self, pid: str, page_number: int) -> FrameMetadata:
        """Reserva um quadro livre para um processo/página."""

        if not self._free_frames:
            raise MemoryError("Memória física sem quadros livres")

        frame_index = self._free_frames.pop()
        frame = self._frames[frame_index]
        frame.owner_pid = pid
        frame.owner_page = page_number
        self._zero_frame(frame_index)
        return frame

    def release_frame(self, frame_index: int) -> None:
        """Libera um quadro, limpando seus dados e metadados."""

        frame = self._get_frame(frame_index)
        self._zero_frame(frame_index)
        frame.clear_owner()
        self._free_frames.append(frame_index)

    def release_process_frames(self, frame_indices: Iterable[int]) -> None:
        for frame_index in frame_indices:
            self.release_frame(frame_index)

    # ------------------------------------------------------------------
    # Operações de leitura/escrita
    # ------------------------------------------------------------------
    def write_frame(self, frame_index: int, data: bytes | bytearray | memoryview, *, offset: int = 0) -> None:
        """Escreve bytes em um quadro, respeitando o limite do tamanho do quadro."""

        frame = self._get_frame(frame_index)
        if frame.is_free:
            raise ValueError("Não é possível escrever em um quadro livre")

        data_len = len(data)
        if offset < 0 or offset + data_len > self.frame_size:
            raise ValueError("Dados excedem o tamanho do quadro")

        start = frame.start + offset
        end = start + data_len
        self._buffer[start:end] = data

    def read_frame(self, frame_index: int, *, offset: int = 0, length: Optional[int] = None) -> bytes:
        """Lê bytes de um quadro."""

        frame = self._get_frame(frame_index)
        if length is None:
            length = self.frame_size - offset
        if offset < 0 or offset + length > self.frame_size:
            raise ValueError("Leitura fora dos limites do quadro")

        start = frame.start + offset
        end = start + length
        return bytes(self._buffer[start:end])

    def frame_snapshot(self, frame_index: int, *, max_bytes: int = 16) -> dict[str, object]:
        """Retorna informações amigáveis sobre um quadro para visualização."""

        frame = self._get_frame(frame_index)
        data_preview = self.read_frame(frame_index, length=min(max_bytes, self.frame_size))
        return {
            "index": frame.index,
            "owner_pid": frame.owner_pid,
            "owner_page": frame.owner_page,
            "data_preview": list(data_preview),
        }

    # ------------------------------------------------------------------
    # Utilidades internas
    # ------------------------------------------------------------------
    def _get_frame(self, frame_index: int) -> FrameMetadata:
        if frame_index < 0 or frame_index >= self.total_frames:
            raise IndexError("Índice de quadro inválido")
        return self._frames[frame_index]

    def _zero_frame(self, frame_index: int) -> None:
        frame = self._frames[frame_index]
        self._buffer[frame.start : frame.end] = b"\x00" * self.frame_size


