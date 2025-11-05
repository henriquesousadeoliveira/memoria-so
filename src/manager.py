"""Gerente responsável por coordenar memória física e processos."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from .memory import PhysicalMemory
from .process import Process
from .utils import ensure_power_of_two


@dataclass(slots=True)
class ProcessInfo:
    """Resumo das informações de um processo gerenciado."""

    pid: str
    size: int
    total_pages: int
    frames: List[int]


class MemoryManager:
    """Controla alocação de quadros e acompanhamento de processos."""

    def __init__(self, physical_memory: PhysicalMemory, *, page_size: int, max_process_size: int) -> None:
        if page_size <= 0:
            raise ValueError("O tamanho da página deve ser positivo")
        if max_process_size <= 0:
            raise ValueError("O tamanho máximo do processo deve ser positivo")

        self.physical_memory = physical_memory
        self.page_size = page_size
        self.max_process_size = max_process_size
        ensure_power_of_two(page_size, name="O tamanho da página")
        ensure_power_of_two(max_process_size, name="O tamanho máximo do processo")
        if self.physical_memory.frame_size != page_size:
            raise ValueError("O tamanho da página deve ser igual ao tamanho do quadro físico configurado")
        self.processes: Dict[str, Process] = {}
        self._process_frames: Dict[str, List[int]] = {}

    # ------------------------------------------------------------------
    # Operações com processos
    # ------------------------------------------------------------------
    def create_process(self, pid: str, size: int) -> Process:
        if pid in self.processes:
            raise ValueError(f"Já existe um processo com PID '{pid}'")
        if size > self.max_process_size:
            raise ValueError("Tamanho do processo excede o máximo configurado")

        process = Process(pid=pid, size=size, page_size=self.page_size)
        required_frames = process.total_pages
        if not self.physical_memory.can_allocate(required_frames):
            raise MemoryError("Memória física insuficiente para o processo solicitado")

        frames_alocados: List[int] = []
        for page_number in range(process.total_pages):
            frame_metadata = self.physical_memory.allocate_frame(pid, page_number)
            process.map_page(page_number, frame_metadata.index)
            frames_alocados.append(frame_metadata.index)

        self.processes[pid] = process
        self._process_frames[pid] = frames_alocados
        return process

    def terminate_process(self, pid: str) -> None:
        process = self.processes.pop(pid, None)
        if process is None:
            raise KeyError(f"Processo '{pid}' não encontrado")

        frames = self._process_frames.pop(pid, [])
        if frames:
            self.physical_memory.release_process_frames(frames)
        process.clear_mappings()

    def get_process(self, pid: str) -> Optional[Process]:
        return self.processes.get(pid)

    def list_processes(self) -> List[ProcessInfo]:
        infos: List[ProcessInfo] = []
        for pid, process in sorted(self.processes.items()):
            frames = list(self._process_frames.get(pid, []))
            infos.append(ProcessInfo(pid=pid, size=process.size, total_pages=process.total_pages, frames=frames))
        return infos

    def get_process_frames(self, pid: str) -> List[int]:
        return list(self._process_frames.get(pid, []))

    def get_page_table(self, pid: str) -> List[tuple[int, int]]:
        process = self.get_process(pid)
        if process is None:
            raise KeyError(f"Processo '{pid}' não encontrado")
        return [(entry.page_number, entry.frame_number) for entry in process.iter_page_table()]

    # ------------------------------------------------------------------
    # Informações da memória física
    # ------------------------------------------------------------------
    def memory_overview(self) -> dict[str, object]:
        return {
            "total_bytes": self.physical_memory.size,
            "frame_size": self.page_size,
            "total_frames": self.physical_memory.total_frames,
            "free_frames": self.physical_memory.free_frame_count,
            "used_frames": self.physical_memory.used_frame_count,
            "free_percentage": self.physical_memory.free_percentage,
        }



