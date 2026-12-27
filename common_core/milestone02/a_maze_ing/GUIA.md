# Guia do código

Para a dupla estudar antes da avaliação. Os dois precisam saber explicar tudo.

## Palavras usadas

- **Célula:** um quadradinho do labirinto. É onde se pode estar.
- **Parede:** cada um dos 4 lados de uma célula. Fechada não passa, aberta passa.
- **Vizinha:** a célula encostada em outra, ao Norte, Leste, Sul ou Oeste.
- **Beco sem saída:** célula com 3 paredes fechadas. Só dá para voltar.
- **Loop:** caminho que dá a volta e retorna ao mesmo lugar sem voltar para trás.
- **Labirinto perfeito:** labirinto sem loops. Só há um caminho entre duas células.
- **Seed:** número que define o sorteio. A mesma seed dá o mesmo labirinto.

## 1. Ordem de leitura

| # | Arquivo | Responsabilidade |
|---|---|---|
| 1 | `config.txt` | as opções do labirinto |
| 2 | `a_maze_ing.py` | programa principal: chama todos os outros |
| 3 | `app/config_parser.py` | lê e valida o config |
| 4 | `mazegen/generator.py` | gera e resolve o labirinto (**o mais importante**) |
| 5 | `app/output_writer.py` | grava o `maze.txt` |
| 6 | `app/renderer.py` | desenha no terminal |
| 7 | `Makefile` | atalhos: `make run`, `make lint`, `make package`... |
| 8 | `pyproject.toml` | receita do pacote `mazegen`, usada por `make package` |
| 9 | `tests/test_maze.py` | confere as regras do PDF em muitos labirintos |

Arquivos pequenos: `mazegen/__init__.py` define o que `from mazegen import ...`
enxerga. `mazegen/py.typed` é vazio e avisa o mypy que o pacote tem tipos.

`mazegen/` é a parte reutilizável, que vira o pacote. `app/` só serve a este
programa.

## 2. O que acontece ao rodar

`python3 a_maze_ing.py config.txt` executa, nesta ordem:

1. `main` confere se veio exatamente 1 argumento.
2. `read_config` lê o arquivo e devolve um `Config`.
3. `MazeGenerator(...)` marca as células do "42" e gera o labirinto.
4. `solve_and_save` acha o caminho mais curto e grava o `maze.txt`. Se a entrada
   ou a saída está dentro do "42", o erro sai daqui (da função `solve`).
5. `run_menu` desenha, espera a escolha e repete até a opção 4.

Se algo dá errado, a função que achou o problema gera um erro. O `main` captura
e mostra a mensagem: `ValueError` é valor inválido, `OSError` é problema de
arquivo, `KeyboardInterrupt` é Ctrl+C e `EOFError` é Ctrl+D.

## 3. Como uma célula é guardada

Cada célula é um número: a soma das paredes **fechadas**.

| Norte | Leste | Sul | Oeste |
|---|---|---|---|
| 1 | 2 | 4 | 8 |

- Tudo fechado: 1 + 2 + 4 + 8 = 15, que é `f` em hexadecimal.
- Norte e Oeste fechadas: 1 + 8 = 9.
- Leste e Oeste fechadas: 2 + 8 = 10, que é `a`.

**Abrir** uma parede é subtrair. A mesma parede pertence a duas células, então
`_open_wall` subtrai nas duas. Exemplo: abrir o Leste da célula (0,0):

- célula (0,0): 15 - 2 = 13
- vizinha (1,0): 15 - 8 = 7 (o Leste de uma é o Oeste da outra)

**Testar** uma parede é usar `&`. O resultado é o valor da parede, se ela está
fechada, ou 0, se está aberta:

- `9 & 8` dá `8`: Oeste fechada.
- `9 & 2` dá `0`: Leste aberta.

No código aparece `(valor & parede) == 0`, que significa "a parede está aberta".

`grid[y][x]`: primeiro a linha (`y`), depois a coluna (`x`).

## 4. Um labirinto 3x3 passo a passo

`MazeGenerator(3, 3, seed=3, perfect=True)`. O `_carve` começa em (0,0):

| Está em | Sorteou | Vai para |
|---|---|---|
| (0,0) | Leste | (1,0) |
| (1,0) | Leste | (2,0) |
| (2,0) | Sul | (2,1) |
| (2,1) | Oeste | (1,1) |
| (1,1) | Sul | (1,2) |
| (1,2) | Leste | (2,2) |
| (2,2) | sem vizinho novo | volta para (1,2) |
| (1,2) | Oeste | (0,2) |
| (0,2) | Norte | (0,1) |
| (0,1) | sem vizinho novo | volta até (0,0) e termina |

São 9 células e 8 paredes abertas. Resultado:

```text
+---+---+---+
|           |      d53
+---+---+   +
|   |       |      b96
+   +   +---+
|           |      c47
+---+---+---+
```

Caminho de (0,0) a (2,2): `EESWSE`, 6 passos. É o único possível.

Com `perfect=False`, o `_braid` procura becos, que são células com 3 paredes
fechadas: 7, 11, 13 ou 14. Ele percorre as células em ordem:

- (0,0) vale `d` = 13: é beco. Abre o Sul: 13 - 4 = 9. A vizinha (0,1) vai de
  11 para 11 - 1 = 10 e deixa de ser beco.
- (2,2) vale 7: é beco. Abre o Norte: 7 - 1 = 6.

Foram 2 paredes a mais, então são 2 loops. Agora o caminho mais curto é `EESS`,
com 4 passos.

Para ver você mesmo:

```sh
python3 -c "
from mazegen import MazeGenerator
maze = MazeGenerator(3, 3, seed=3, perfect=True)
print(maze.grid, maze.solve((0, 0), (2, 2)))"
```

## 5. As funções de `generator.py`

| Função | O que faz |
|---|---|
| `__init__` | guarda os parâmetros, marca o "42" e gera |
| `generate` | gera um labirinto novo; repete se aparecer uma área 3x3 aberta |
| `solve` | acha o caminho mais curto (BFS) |
| `_find_pattern_cells` | calcula onde ficam as células do "42" |
| `_neighbors` | lista os vizinhos, sem sair da grade e sem entrar no "42" |
| `_open_wall` | abre uma parede nas duas células |
| `_build` | fecha tudo, chama `_carve` e, se preciso, `_braid` |
| `_carve` | cria o labirinto perfeito |
| `_braid` | abre uma parede em cada beco |
| `_open_random_wall` | abre uma parede sorteada de uma célula |
| `_has_open_area` | procura uma área 3x3 aberta |

O `_` no início do nome significa: uso interno da classe.

**Como o BFS funciona.** A fila guarda pares (célula, caminho até ela). Sai
sempre o par mais antigo, e os vizinhos entram no fim. Assim, primeiro saem
todas as células a 1 passo, depois todas a 2 passos, e assim por diante. Quando
a saída aparece, o caminho dela é o mais curto.

**Como o desenho funciona.** Paredes também ocupam blocos. Com 3 células de
largura são 2 x 3 + 1 = 7 blocos. A célula x = 2 fica na coluna 2 x 2 + 1 = 5.

## 6. Perguntas prováveis

- **O que é um labirinto perfeito?** Existe um único caminho entre duas células
  quaisquer. Não há loops.
- **Onde vocês garantem as paredes coerentes?** Em `_open_wall`: toda parede é
  aberta nos dois lados ao mesmo tempo.
- **E as bordas fechadas?** `_neighbors` não devolve posições fora da grade.
  Então nenhuma parede da borda é aberta.
- **Como a seed funciona?** `random.Random(seed)` cria um sorteio só do objeto.
  A mesma seed dá os mesmos sorteios, então dá o mesmo labirinto.
- **Por que BFS e não DFS no caminho?** O BFS olha as células por ordem de
  distância. O DFS acha um caminho, mas não o mais curto.
- **Por que há pelo menos 2 loops?** Cada parede aberta no `_braid` cria 1 loop.
  Às vezes, abrir a parede entre 2 becos vizinhos resolve os dois e cria só 1
  loop. Aí o `while loops < 2` abre mais uma parede.
- **O centro é livre?** Sim. A coluna do meio do desenho do "42" é vazia, e ela
  fica no centro do labirinto. Com largura par há duas colunas centrais, e a
  livre é a `width // 2`: em 20 colunas, a x = 10.
- **O `_has_open_area` já encontrou alguma área 3x3?** Não, em mais de 80 mil
  labirintos de teste. Ele fica como garantia, porque o PDF proíbe.
- **Diferença entre `.whl` e `.tar.gz`?** O `.whl` está pronto para instalar. O
  `.tar.gz` é o código-fonte: o pip monta o pacote antes de instalar.
- **Por que MIT?** O PDF exige permitir reuso e distribuição. A MIT permite e é
  curta.

## 7. Treino: modificações ao vivo

A avaliação pode pedir uma mudança pequena. Tentem antes de abrir a resposta.

**A. Mostrar quantos passos tem o caminho mais curto.**
<details><summary>Resposta</summary>

Em `run_menu`, logo depois de `draw(...)`:

```python
print(f"Shortest path: {len(path)} steps")
```
</details>

**B. Adicionar uma cor de parede.**
<details><summary>Resposta</summary>

Em `app/renderer.py`, 105 é magenta claro:

```python
WALL_COLORS = (47, 43, 44, 42, 105)
```
</details>

**C. Adicionar a opção 5, que mostra o labirinto em hexadecimal.**
<details><summary>Resposta</summary>

Em `a_maze_ing.py`, acrescente `5. Show hexadecimal` ao `MENU` e, em `run_menu`,
antes do `else`:

```python
elif choice == "5":
    for row in maze.grid:
        print("".join(f"{cell:x}" for cell in row))
```

Troque também o texto `(1-4)` do `input` e a mensagem do `else`.
</details>

**D. Trocar o BFS por DFS e ver o que muda.**
<details><summary>Resposta</summary>

Em `solve`, troque `queue.popleft()` por `queue.pop()`. Com `PERFECT=False`, o
caminho continua válido, mas deixa de ser o mais curto. Com `PERFECT=True` nada
muda, porque só existe um caminho.
</details>

## 8. Antes da avaliação

- [ ] Trocar todos os `PREENCHER` do `README.md`.
- [ ] Rodar `make install`, `make lint` e `make test`.
- [ ] Baixar o `maze_analyzer.py` na página do projeto e rodar no `maze.txt`, com
      `PERFECT=True` e com `PERFECT=False`.
- [ ] Apagar os dois arquivos `mazegen-1.0.0*` e refazer com `make package`. Se
      vocês mudarem algo em `mazegen/`, este passo é obrigatório.
- [ ] Cada um explica o `generator.py` inteiro para o outro.
