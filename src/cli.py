"""Interface de linha de comando para interação com o simulador."""

from __future__ import annotations

from typing import Callable, Dict, Mapping

from .manager import MemoryManager
from .utils import is_power_of_two


class CommandLineInterface:
    """Menu interativo do simulador."""

    def __init__(
        self,
        manager: MemoryManager,
        *,
        input_func: Callable[[str], str] | None = None,
        output_func: Callable[[str], None] | None = None,
    ) -> None:
        self.manager = manager
        self._input = input_func or input
        self._output = output_func or print
        self._running = False
        self._actions: Mapping[str, tuple[str, Callable[[], None]]] = {
            "1": ("Visualizar memória física", self._handle_show_memory),
            "2": ("Criar processo", self._handle_create_process),
            "3": ("Visualizar tabela de páginas", self._handle_show_page_table),
            "4": ("Finalizar processo", self._handle_terminate_process),
            "0": ("Sair", self._handle_exit),
        }

    # ------------------------------------------------------------------
    # Loop principal
    # ------------------------------------------------------------------
    def run(self) -> None:
        self._running = True
        while self._running:
            self._print_header()
            self._print_menu()
            option = self._input("Escolha uma opção: ").strip()
            action = self._actions.get(option)
            if action is None:
                self._output("Opção inválida. Tente novamente.\n")
                continue
            self._output("")
            action[1]()
            self._output("")

    # ------------------------------------------------------------------
    # Tratadores de menu
    # ------------------------------------------------------------------
    def _handle_show_memory(self) -> None:
        overview = self.manager.memory_overview()
        self._output(
            "Resumo da memória física:\n"
            f"- Tamanho total: {overview['total_bytes']} bytes\n"
            f"- Tamanho do quadro: {overview['frame_size']} bytes\n"
            f"- Quadros livres: {overview['free_frames']} / {overview['total_frames']}\n"
            f"- Percentual livre: {overview['free_percentage']:.2f}%\n"
        )

        self._output("Quadros:")
        for frame in self.manager.physical_memory.frames():
            snapshot = self.manager.physical_memory.frame_snapshot(frame.index, max_bytes=8)
            owner = snapshot["owner_pid"] or "Livre"
            page = snapshot["owner_page"]
            dados = " ".join(f"{byte:02X}" for byte in snapshot["data_preview"])
            if not dados:
                dados = "(vazio)"
            if page is None:
                descricao = f"Quadro {frame.index:>3}: {owner:<10} | dados: {dados}"
            else:
                descricao = f"Quadro {frame.index:>3}: PID={owner} página={page} | dados: {dados}"
            self._output(descricao)

    def _handle_create_process(self) -> None:
        pid = self._prompt_pid()
        if pid is None:
            return

        size = self._prompt_process_size()
        if size is None:
            return

        try:
            process = self.manager.create_process(pid=pid, size=size)
        except MemoryError as exc:
            self._output(f"Erro: {exc}")
            return
        except ValueError as exc:
            self._output(f"Erro: {exc}")
            return

        self._output(
            "Processo criado com sucesso!\n"
            f"PID: {process.pid}\n"
            f"Tamanho: {process.size} bytes\n"
            f"Páginas alocadas: {process.total_pages}\n"
            f"Quadros físicos: {self.manager.get_process_frames(process.pid)}"
        )

    def _handle_show_page_table(self) -> None:
        pid = self._input("Informe o PID do processo: ").strip()
        if not pid:
            self._output("PID não pode ser vazio.")
            return

        process = self.manager.get_process(pid)
        if process is None:
            self._output("Processo não encontrado.")
            return

        self._output(
            "Tabela de páginas do processo:\n"
            f"PID: {process.pid}\n"
            f"Tamanho: {process.size} bytes\n"
            f"Total de páginas: {process.total_pages}\n"
        )

        if not process.allocated_pages:
            self._output("Nenhuma página alocada.")
            return

        self._output("Página -> Quadro")
        for page, frame in self.manager.get_page_table(pid):
            self._output(f"{page:>5} -> {frame:>5}")

    def _handle_terminate_process(self) -> None:
        pid = self._input("Informe o PID a finalizar: ").strip()
        if not pid:
            self._output("PID não pode ser vazio.")
            return

        if self.manager.get_process(pid) is None:
            self._output("Processo não encontrado.")
            return

        try:
            self.manager.terminate_process(pid)
        except KeyError as exc:
            self._output(str(exc))
            return

        self._output(f"Processo '{pid}' finalizado e quadros liberados.")

    def _handle_exit(self) -> None:
        self._output("Encerrando simulador...")
        self._running = False

    # ------------------------------------------------------------------
    # Auxiliares de entrada/saída
    # ------------------------------------------------------------------
    def _print_header(self) -> None:
        self._output("=" * 50)
        self._output("Simulador de Memória Paginada")
        self._output("=" * 50)

    def _print_menu(self) -> None:
        for key, (label, _) in self._actions.items():
            self._output(f"{key} - {label}")

    def _prompt_pid(self) -> str | None:
        while True:
            pid = self._input("Informe o identificador do processo: ").strip()
            if not pid:
                self._output("PID não pode ser vazio. Tente novamente.")
                continue
            if self.manager.get_process(pid) is not None:
                self._output("Já existe um processo com esse PID. Escolha outro identificador.")
                continue
            return pid

    def _prompt_process_size(self) -> int | None:
        limite = self.manager.max_process_size
        while True:
            raw = self._input(
                f"Informe o tamanho do processo em bytes (até {limite}): "
            ).strip()
            if not raw:
                self._output("Tamanho não pode ser vazio.")
                continue
            try:
                size = int(raw, 10)
            except ValueError:
                self._output("Valor inválido. Digite um número inteiro.")
                continue
            if size <= 0:
                self._output("O tamanho deve ser positivo.")
                continue
            if size > limite:
                self._output("Valor excede o máximo permitido. Tente novamente.")
                continue
            if not is_power_of_two(size):
                self._output("O tamanho do processo deve ser potência de dois.")
                continue
            return size



