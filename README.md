# Simulador de Memória Paginada

Simulador em Python para demonstrar gerenciamento de memória por paginação. Inclui uma interface interativa em linha de comando que permite visualizar o estado da memória física, criar processos paginados e inspecionar tabelas de páginas.

## Requisitos

- Python 3.10 ou superior (nenhuma dependência externa adicional).

## Estrutura do Projeto

- `main.py` – ponto de entrada CLI e parsing de argumentos.
- `src/memory.py` – abstração da memória física e controle de quadros.
- `src/process.py` – representação de processos, memória lógica e tabela de páginas.
- `src/manager.py` – coordena alocação de quadros e operações em processos.
- `src/cli.py` – menu interativo para o usuário final.
- `src/config.py` – dataclass de configuração.
- `src/utils.py` – utilidades compartilhadas.

## Execução

No diretório do projeto, execute:

```bash
python main.py --physical-memory 256 --page-size 16 --max-process-size 128
```

Argumentos CLI disponíveis:

- `--physical-memory`: tamanho da memória física em bytes (potência de dois). Padrão: `256`.
- `--page-size`: tamanho da página/quadro em bytes (potência de dois). Padrão: `16`.
- `--max-process-size`: tamanho máximo permitido para um processo em bytes (potência de dois). Padrão: `128`.

Todos os parâmetros são validados para assegurar potências de dois e múltiplos coerentes entre si.

## Menu Interativo

```
==================================================
Simulador de Memória Paginada
==================================================
1 - Visualizar memória física
2 - Criar processo
3 - Visualizar tabela de páginas
4 - Finalizar processo
0 - Sair
Escolha uma opção:
```

### Exemplo 1 – Visualizar memória física (opção 1)

```
Resumo da memória física:
- Tamanho total: 256 bytes
- Tamanho do quadro: 16 bytes
- Quadros livres: 16 / 16
- Percentual livre: 100.00%

Quadros:
Quadro   0: Livre      | dados: 00 00 00 00 00 00 00 00
...
Quadro  15: Livre      | dados: 00 00 00 00 00 00 00 00
```

### Exemplo 2 – Criar processo (opção 2)

```
Informe o identificador do processo: P1
Informe o tamanho do processo em bytes (até 128): 64

Processo criado com sucesso!
PID: P1
Tamanho: 64 bytes
Páginas alocadas: 4
Quadros físicos: [15, 14, 13, 12]
```

### Exemplo 3 – Visualizar tabela de páginas (opção 3)

```
Informe o PID do processo: P1

Tabela de páginas do processo:
PID: P1
Tamanho: 64 bytes
Total de páginas: 4

Página -> Quadro
    0 ->    12
    1 ->    13
    2 ->    14
    3 ->    15
```

### Exemplo 4 – Finalizar processo (opção 4)

```
Informe o PID a finalizar: P1
Processo 'P1' finalizado e quadros liberados.
```

Após liberar, a visualização da memória voltará a exibir os quadros como livres.

## Uso Programático (exemplo)

```python
from src.memory import PhysicalMemory
from src.manager import MemoryManager

physical = PhysicalMemory(size=256, frame_size=16)
manager = MemoryManager(physical, page_size=16, max_process_size=128)

process = manager.create_process(pid="P2", size=32)
print(manager.get_page_table("P2"))
manager.terminate_process("P2")
```

## Decisões Técnicas

- **Pilha de quadros livres**: os quadros livres são armazenados em uma lista tratada como pilha para alocações O(1).
- **Pré-zero dos quadros**: toda alocação e liberação zera os bytes do quadro, facilitando depuração visual.
- **Tabelas por dicionário ordenado**: as tabelas de páginas são dicionários, com iteração ordenada para exibição estável no CLI.
- **Potências de dois**: validações centrais em `utils.py` garantem que todos os tamanhos atendam ao requisito de potências de dois.
- **Interface desacoplada**: CLI recebe funções de entrada/saída injetáveis para facilitar testes e reutilização.

## Notas

- Nenhuma biblioteca externa foi utilizada; somente a biblioteca padrão do Python.
- Para encerrar rapidamente o simulador, pressione `Ctrl+C`.


