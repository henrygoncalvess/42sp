*This project has been created as part of the 42 curriculum by hegoncal, PREENCHER_LOGIN_DA_DUPLA.*

# A-Maze-ing

## Description

Gerador de labirintos em Python. O programa lê um arquivo de configuração, gera
um labirinto aleatório com um "42" no centro, grava o resultado em hexadecimal
e mostra o labirinto no terminal com um menu.

Há dois modos:

- `PERFECT=True`: existe um único caminho entre duas células quaisquer.
- `PERFECT=False`: tabuleiro no estilo Pac-Man, com vários caminhos e nenhum
  beco sem saída.

Para entender o código por dentro, leia o [GUIA.md](GUIA.md).

## Instructions

Requisito: Python 3.10 ou superior. O programa não tem dependências.

```sh
python3 a_maze_ing.py config.txt    # ou: make run
```

Menu: `1` gera outro labirinto, `2` mostra ou esconde o caminho mais curto,
`3` troca a cor das paredes, `4` sai.

| Comando | O que faz |
|---|---|
| `make install` | cria o `.venv` e instala as ferramentas (rode antes dos próximos) |
| `make lint` | roda flake8 e mypy |
| `make lint-strict` | roda flake8 e mypy em modo estrito |
| `make test` | roda os testes |
| `make package` | gera o `.whl` e o `.tar.gz` do `mazegen` na raiz |
| `make debug` | roda o programa no depurador `pdb` |
| `make clean` | apaga caches |

## Config file

Uma `KEY=VALUE` por linha. Linhas vazias e linhas que começam com `#` são
ignoradas. O arquivo padrão é o `config.txt`.

| Chave | Obrigatória | Significado | Exemplo |
|---|---|---|---|
| `WIDTH` | sim | número de colunas, de 1 a 500 | `WIDTH=20` |
| `HEIGHT` | sim | número de linhas, de 1 a 500 | `HEIGHT=15` |
| `ENTRY` | sim | entrada em `x,y` (`0,0` = canto superior esquerdo) | `ENTRY=0,0` |
| `EXIT` | sim | saída em `x,y`, diferente da entrada | `EXIT=19,14` |
| `OUTPUT_FILE` | sim | arquivo onde o labirinto é gravado | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | sim | `True` ou `False` | `PERFECT=True` |
| `SEED` | não | número inteiro; a mesma seed gera o mesmo labirinto | `SEED=42` |

A entrada e a saída não podem ficar dentro do "42". Em labirintos menores que
9x9 o "42" não cabe: o programa avisa e continua sem ele.

## Output file

Um dígito hexadecimal por célula, uma linha por fileira. O dígito é a soma das
paredes fechadas: Norte = 1, Leste = 2, Sul = 4, Oeste = 8. Depois de uma linha
vazia vêm a entrada, a saída e o caminho mais curto.

## Maze generation algorithm

**Recursive backtracker**, feito com uma pilha:

1. Todas as paredes começam fechadas.
2. A partir de uma célula, sorteia um vizinho não visitado e abre a parede.
3. Se não há vizinho novo, volta uma célula.
4. Termina quando voltou até o início.

O resultado é um labirinto perfeito. Com `PERFECT=False`, o programa depois abre
uma parede em cada beco sem saída. Cada parede aberta cria um loop.

O caminho mais curto é achado com **BFS** (busca em largura).

### Why this algorithm

- É curto e fácil de explicar.
- Entra em cada célula nova uma única vez e liga todas elas.
- Cria corredores longos.
- Usa uma pilha, e não recursão, porque o Python limita a recursão a cerca de
  1000 chamadas. Um labirinto de 50x50 já tem 2500 células.

## Reusable module

A pasta `mazegen/` contém a classe `MazeGenerator`. Ela só gera e resolve: não lê
config, não grava arquivo e não imprime. Por isso pode ser usada em outro
projeto. O pacote pronto está na raiz (`mazegen-1.0.0-py3-none-any.whl`).

```sh
pip install mazegen-1.0.0-py3-none-any.whl
```

```python
from mazegen import MazeGenerator

# Tamanho e seed são parâmetros. O labirinto já nasce gerado.
maze = MazeGenerator(width=20, height=15, seed=42, perfect=True)

maze.grid[0][0]                 # estrutura: paredes da célula x=0, y=0
maze.solve((0, 0), (19, 14))    # solução: "EESEN..."
maze.generate()                 # gera outro labirinto
```

Para reconstruir o pacote a partir do código:

```sh
make install
make package
```

Licença: [MIT](LICENSE.md). Ela permite usar, modificar e distribuir o código,
desde que o aviso de copyright seja mantido.

## Bonus

- Com `PERFECT=False`, o labirinto não tem nenhum beco sem saída.

## Team and project management

- **Papéis:** PREENCHER (quem ficou com qual parte)
- **Planejamento e como mudou:** PREENCHER
- **O que funcionou bem:** PREENCHER
- **O que pode melhorar:** PREENCHER
- **Ferramentas:** Git, flake8, mypy, pytest, build, Claude Code. PREENCHER outras

## Resources

- [Maze generation algorithm (Wikipedia)](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Breadth-first search (Wikipedia)](https://en.wikipedia.org/wiki/Breadth-first_search)
- [Módulo random](https://docs.python.org/3/library/random.html)
- [Python Packaging User Guide](https://packaging.python.org/en/latest/tutorials/packaging-projects/)
- [Códigos ANSI de cor](https://en.wikipedia.org/wiki/ANSI_escape_code#Colors)

**Uso de IA:** o Claude (Claude Code) escreveu a primeira versão do código, dos
testes e da documentação a partir do PDF, e um guia de estudo. PREENCHER: o que a
dupla revisou, testou e mudou.
