# 🎮 Games / Adversarial Search (Skyrius 5)

Šis modulis implementuoja **žaidimų teoriją** ir **priešiškos paieškos** algoritmus dirbtinio intelekto kursui.

---

## 📋 Turinys

1. [Apžvalga](#apžvalga)
2. [TicTacToe žaidimas](#tictactoe-žaidimas)
3. [Žaidėjų strategijos](#žaidėjų-strategijos)
4. [Paieškos algoritmai](#paieškos-algoritmai)
5. [Naudojimo pavyzdžiai](#naudojimo-pavyzdžiai)
6. [Kiti žaidimai](#kiti-žaidimai)

---

## 🎯 Apžvalga

### Kas yra žaidimų teorija?

Žaidimų teorija DI kontekste nagrinėja:
- **Du žaidėjai** (arba daugiau) konkuruoja
- **Paeiliui ėjimai** (turn-based)
- **Terminali būsena** (laimėjimas/pralaimėjimas/lygiosios)
- **Utility funkcija** (būsenos vertė)

### Pagrindinė klasė `Game`

Visos žaidimų klasės paveldi iš bazinės `Game` klasės:

```python
class Game:
    def actions(self, state):        # Galimi ėjimai
    def result(self, state, move):   # Nauja būsena po ėjimo
    def utility(self, state, player): # Būsenos vertė
    def terminal_test(self, state):   # Ar žaidimas baigtas?
    def to_move(self, state):         # Kieno eilė?
    def display(self, state):         # Parodo būseną
    def play_game(self, *players):    # Žaidžia žaidimą
```

---

## 🎲 TicTacToe žaidimas

### Klasės struktūra

```python
class TicTacToe(Game):
    def __init__(self, h=3, v=3, k=3):
        # h = lentos plotis
        # v = lentos aukštis
        # k = kiek iš eilės reikia laimėti
```

### 1. **Inicializacija** (`__init__`)

**Parametrai:**
- `h=3` → horizontalus dydis (3 langeliai)
- `v=3` → vertikalus dydis (3 langeliai)
- `k=3` → kiek iš eilės reikia laimėti

**Sukuria pradinę būseną:**
```python
GameState(
    to_move='X',      # X pradeda
    utility=0,        # Niekas dar nelaimėjo
    board={},         # Tuščia lenta (dict)
    moves=[(1,1), (1,2), ..., (3,3)]  # Visi galimi ėjimai
)
```

**Pavyzdys:**
```python
game = TicTacToe()          # 3x3, reikia 3 iš eilės
game = TicTacToe(4, 4, 3)   # 4x4, reikia 3 iš eilės
game = TicTacToe(3, 3, 2)   # 3x3, reikia tik 2 iš eilės (lengvesnis)
```

---

### 2. **Galimi ėjimai** (`actions`)

```python
def actions(self, state):
    return state.moves  # Grąžina visus laisvus langelius
```

**Pavyzdys:**
```python
# Pradžioje (tuščia lenta):
actions(state) → [(1,1), (1,2), (1,3), (2,1), (2,2), (2,3), (3,1), (3,2), (3,3)]

# Po kelių ėjimų:
# X . O
# . X .
# . . .
actions(state) → [(1,2), (2,1), (2,3), (3,1), (3,2), (3,3)]
```

---

### 3. **Atlieka ėjimą** (`result`)

```python
def result(self, state, move):
    # 1. Tikrina ar ėjimas legalus
    if move not in state.moves:
        return state

    # 2. Kopijuoja lentą
    board = state.board.copy()
    board[move] = state.to_move

    # 3. Pašalina ėjimą iš galimų
    moves = list(state.moves)
    moves.remove(move)

    # 4. Grąžina naują būseną
    return GameState(
        to_move=('O' if state.to_move == 'X' else 'X'),
        utility=self.compute_utility(board, move, state.to_move),
        board=board,
        moves=moves
    )
```

**Svarbu:** Metodas **nekei čia** originalios būsenos - sukuria **naują**!

**Pavyzdys:**
```python
# Prieš ėjimą:
state.board = {(1,1): 'X'}
state.to_move = 'O'

# Po result(state, (2,2)):
new_state.board = {(1,1): 'X', (2,2): 'O'}
new_state.to_move = 'X'  # Pasikeitė eilė
```

---

### 4. **Būsenos vertė** (`utility`)

```python
def utility(self, state, player):
    return state.utility if player == 'X' else -state.utility
```

**Utility reikšmės:**
- **+1** = Laimėjimas
- **-1** = Pralaimėjimas
- **0** = Lygiosios arba žaidimas tęsiasi

**Perspektyva:**
- `state.utility` visada saugoma **X požiūriu**
- Jei klausiam apie O → apverčiame ženklą

**Pavyzdys:**
```python
# X laimėjo:
state.utility = +1
utility(state, 'X') → +1  # X mato: laimėjimas
utility(state, 'O') → -1  # O mato: pralaimėjimas

# O laimėjo:
state.utility = -1
utility(state, 'X') → -1  # X mato: pralaimėjimas
utility(state, 'O') → +1  # O mato: laimėjimas
```

---

### 5. **Ar žaidimas baigtas?** (`terminal_test`)

```python
def terminal_test(self, state):
    return state.utility != 0 or len(state.moves) == 0
```

**Terminali būsena kai:**
1. Kas nors laimėjo (`utility ≠ 0`)
2. Nėra laisvų langelių (`moves == []`)

**Pavyzdys:**
```python
# X laimėjo:
state.utility = 1
terminal_test(state) → True

# Lenta pilna (lygiosios):
state.utility = 0
state.moves = []
terminal_test(state) → True

# Žaidimas tęsiasi:
state.utility = 0
state.moves = [(2,3), (3,3)]
terminal_test(state) → False
```

---

### 6. **Skaičiuoja laimėjimą** (`compute_utility`)

```python
def compute_utility(self, board, move, player):
    # Tikrina 4 kryptis:
    if (self.k_in_row(board, move, player, (0, 1)) or   # →
        self.k_in_row(board, move, player, (1, 0)) or   # ↓
        self.k_in_row(board, move, player, (1, -1)) or  # ↗
        self.k_in_row(board, move, player, (1, 1))):    # ↘
        return +1 if player == 'X' else -1
    else:
        return 0
```

**Tikrina 4 kryptis:**

| Kryptis | Delta | Pavadinimas |
|---------|-------|-------------|
| → | `(0, 1)` | Horizontali |
| ↓ | `(1, 0)` | Vertikali |
| ↗ | `(1, -1)` | Įstriža (aukštyn-dešinėn) |
| ↘ | `(1, 1)` | Įstriža (žemyn-dešinėn) |

**Pavyzdys:**
```python
# X padeda (1,3) ir laimi:
X X X  ← Horizontali linija!
O O .
. . .

compute_utility(board, (1,3), 'X')
# k_in_row(..., (0,1)) → True
# return +1
```

---

### 7. **Tikrina liniją** (`k_in_row`)

```python
def k_in_row(self, board, move, player, delta_x_y):
    (delta_x, delta_y) = delta_x_y
    x, y = move
    n = 0

    # Skaičiuoja vienoje kryptyje (+delta)
    while board.get((x, y)) == player:
        n += 1
        x, y = x + delta_x, y + delta_y

    # Skaičiuoja priešinga kryptimi (-delta)
    x, y = move
    while board.get((x, y)) == player:
        n += 1
        x, y = x - delta_x, y - delta_y

    n -= 1  # Atėmė move (suskaičiavo 2 kartus)
    return n >= self.k
```

**Kaip veikia:**

1. **Eina viena kryptimi** ir skaičiuoja žaidėjo ženklus
2. **Eina priešinga kryptimi** ir toliau skaičiuoja
3. **Atima 1** (nes move pozicija suskaičiuota abu kartus)
4. **Palygina su k** (ar pakanka laimėti?)

**Pavyzdys:**
```python
# Lenta:
. X X
. . .

move = (1, 2)
delta = (0, 1)  # Horizontaliai

# Eina dešinėn:
(1,2)='X' ✓ n=1
(1,3)='X' ✓ n=2
(1,4)=None ✗ STOP

# Eina kairėn:
(1,2)='X' ✓ n=3
(1,1)='.' ✗ STOP

# Atima move:
n = 3 - 1 = 2

# Rezultatas:
return 2 >= 3 → False
```

---

### 8. **Žaidžia žaidimą** (`play_game`)

```python
def play_game(self, *players):
    state = self.initial
    while True:
        for player in players:
            move = player(self, state)
            state = self.result(state, move)
            if self.terminal_test(state):
                self.display(state)
                return self.utility(state, self.to_move(self.initial))
```

**Eiga:**

1. **Pradeda** nuo `self.initial`
2. **Ciklas** per visus žaidėjus
3. Kiekvienas **žaidėjas** parenka ėjimą
4. **Atnaujina** būseną
5. **Tikrina** ar baigtas
6. Jei baigtas → **parodo** ir **grąžina** rezultatą

---

## 🤖 Žaidėjų strategijos

### 1. **Atsitiktinis žaidėjas** (`random_player`)

```python
def random_player(game, state):
    return random.choice(game.actions(state)) if game.actions(state) else None
```

- Pasirenka **atsitiktinį** legalų ėjimą
- Naudojamas testavimui

### 2. **Žmogus** (`query_player`)

```python
def query_player(game, state):
    print("current state:")
    game.display(state)
    print("available moves: {}".format(game.actions(state)))
    move_string = input('Your move? ')
    return eval(move_string)
```

- Parodo būseną ir klausia vartotojo
- Įvedi ėjimą kaip `(x, y)`

### 3. **MinMax žaidėjas** (`minmax_player`)

```python
def minmax_player(game, state):
    return minmax_decision(state, game)
```

- Naudoja **MinMax algoritmą**
- Randa **optimalų** ėjimą
- Peržiūri **visą žaidimo medį**

### 4. **Alpha-Beta žaidėjas** (`alpha_beta_player`)

```python
def alpha_beta_player(game, state):
    return alpha_beta_search(state, game)
```

- Naudoja **Alpha-Beta pjaustymus**
- Greitesnis už MinMax
- Toks pat optimalus rezultatas

---

## 🧠 Paieškos algoritmai

### 1. **MinMax algoritmas**

**Idėja:**
- **MAX** nori maksimizuoti utility
- **MIN** nori minimizuoti utility
- Rekursyviai tikrina visus ėjimus

**Pseudokodas:**
```
function MINMAX-DECISION(state):
    return arg max action: MIN-VALUE(RESULT(state, action))

function MAX-VALUE(state):
    if TERMINAL-TEST(state): return UTILITY(state)
    v = -∞
    for each action:
        v = max(v, MIN-VALUE(RESULT(state, action)))
    return v

function MIN-VALUE(state):
    if TERMINAL-TEST(state): return UTILITY(state)
    v = +∞
    for each action:
        v = min(v, MAX-VALUE(RESULT(state, action)))
    return v
```

**Implementacija:**
```python
def minmax_decision(state, game):
    player = game.to_move(state)

    def max_value(state):
        if game.terminal_test(state):
            return game.utility(state, player)
        v = -np.inf
        for a in game.actions(state):
            v = max(v, min_value(game.result(state, a)))
        return v

    def min_value(state):
        if game.terminal_test(state):
            return game.utility(state, player)
        v = np.inf
        for a in game.actions(state):
            v = min(v, max_value(game.result(state, a)))
        return v

    return max(game.actions(state), key=lambda a: min_value(game.result(state, a)))
```

---

#### 📚 Detalus MinMax algoritmo paaiškinimas

### MinMax algoritmo esmė

**MinMax** algoritmas:
- **Maksimizuoja** savą laimėjimą
- **Minimizuoja** priešininko laimėjimą
- Peržiūri **visą žaidimo medį** iki galo
- Grąžina **optimalų ėjimą**

---

### Kodo analizė po dalis

#### 1. Inicializacija

```python
def minmax_decision(state, game):
    numbr_of_steps = 0  # Skaičiuoja funkcijos kvietimus
    player = game.to_move(state)
```

**Kas vyksta:**
- `player` → Išsaugo kas dabar žaidžia ('X' arba 'O')
- Šis žaidėjas bus **MAX** (nori maksimizuoti)
- Priešininkas bus **MIN** (nori minimizuoti)

---

#### 2. MAX žaidėjas

```python
def max_value(state):
    if game.terminal_test(state):
        return game.utility(state, player)
    v = -np.inf
    for a in game.actions(state):
        v = max(v, min_value(game.result(state, a)))
    return v
```

**A. Bazinis atvejis:**
- Jei žaidimas **baigtas** → grąžina **galutinę vertę**
- Pvz.: X laimėjo → +1, O laimėjo → -1, lygiosios → 0

**B. Rekursinis atvejis:**
1. Pradeda su `v = -∞` (blogiausia galima vertė)
2. Peržiūri **VISUS** galimus ėjimus
3. Kiekvienam ėjimui:
   - Atlieka ėjimą: `game.result(state, a)`
   - Kviečia `min_value()` → priešininkas atsakys
   - Ima **maksimalią** vertę: `max(v, ...)`
4. Grąžina **geriausią** vertę MAX žaidėjui

**Kodėl MAX?** MAX žaidėjas nori **maksimizuoti** savo pelną.

---

#### 3. MIN žaidėjas

```python
def min_value(state):
    if game.terminal_test(state):
        return game.utility(state, player)
    v = np.inf
    for a in game.actions(state):
        v = min(v, max_value(game.result(state, a)))
    return v
```

**Logika:**
1. Pradeda su `v = +∞` (geriausia galima vertė MAX požiūriu)
2. Peržiūri **VISUS** galimus ėjimus
3. Kiekvienam ėjimui:
   - Atlieka ėjimą: `game.result(state, a)`
   - Kviečia `max_value()` → MAX atsakys
   - Ima **minimalią** vertę: `min(v, ...)`
4. Grąžina **blogiausią** vertę MAX žaidėjui

**Kodėl MIN?** MIN žaidėjas nori **minimizuoti** MAX pelną.

---

#### 4. Geriausio ėjimo pasirinkimas

```python
return max(game.actions(state), key=lambda a: min_value(game.result(state, a)))
```

**Išskaidyta:**
```python
actions = game.actions(state)  # Visi galimi ėjimai

def evaluate_move(a):
    next_state = game.result(state, a)  # Atlieka ėjimą
    return min_value(next_state)         # Priešininkas atsakys

best_move = max(actions, key=evaluate_move)
```

**Lambda funkcija:**
- `a` → ėjimas (pvz., `(2,2)`)
- `game.result(state, a)` → nauja būsena po ėjimo
- `min_value(...)` → kokią vertę grąžins priešininkas?

**`max(..., key=...)`** pasirenka ėjimą su **didžiausia** verte.

---

### Pilnas pavyzdys su TicTacToe

**Pradinė būsena:**
```
X O .
. X .
. . .
```
- X eilė žaisti
- Galimi ėjimai: `[(1,3), (2,1), (2,3), (3,1), (3,2), (3,3)]`

**MinMax medis:**
```
                MAX (X žaidžia)
                     |
    +----------------+----------------+
    |                |                |
ėjimas:(1,3)    ėjimas:(2,1)    ėjimas:(3,3)
    |                |                |
MIN (O žaidžia)  MIN (O žaidžia)  MIN (O žaidžia)
    |                |                |
   +1              +0              +0
X LAIMI!      lygiosios         lygiosios
```

**Vykdymo eiga:**

1. **MAX tikrina ėjimą (1,3):**
```python
# Būsena po (1,3):
X O X  ← X laimi horizontaliai!
. X .
. . .

value = min_value(next_state)
# Bet žaidimas baigtas! terminal_test = True
# → return utility = +1
```

2. **MAX pasirenka geriausią:**
```
Ėjimai ir jų vertės:
- (1,3) → +1  ✓ LAIMĖJIMAS!
- (2,1) → 0   (lygiosios)
- (3,3) → 0   (lygiosios)

→ Pasirenka (1,3) su verte +1
```

---

### Sudėtingesnis pavyzdys

**Būsena (tuščia lenta):**
```
. . .
. . .
. . .
```

**MinMax medis (supaprastintas):**
```
                    MAX (X)
                       |
            +----------+----------+
            |          |          |
        ėj:(1,1)   ėj:(2,2)   ėj:(1,2)
            |          |          |
          MIN (O)    MIN (O)    MIN (O)
            |          |          |
      +-----+----+     |     +----+----+
      |          |     |     |         |
  MAX(X)    MAX(X)  ......  ......  ......
      |          |
   (tęsiasi iki galo...)
```

**Rekursija:** MAX → MIN → MAX → MIN → ... → terminal state

---

### Kodėl tai veikia?

**1. MAX strategija:**
```python
v = max(v, min_value(...))
```
- Daro prielaidą, kad **priešininkas žais optimaliai**
- Pasirenka ėjimą, kuris **maksimizuoja** rezultatą
- Net jei priešininkas žais idealiai, MAX gauna geriausią įmanomą rezultatą

**2. MIN strategija:**
```python
v = min(v, max_value(...))
```
- Priešininkas taip pat žaidžia **optimaliai**
- Pasirenka ėjimą, kuris **minimizuoja** MAX pelną

**3. Rekursija:**
- Grįžta atgal su vertėmis
- Kiekvienas lygis pasirenka **sau geriausią** variantą

---

### Vizualizacija su vertėmis

```
                MAX (X)
                   |
    +--------------+---------------+
    |              |               |
(1,1):0        (2,2):0         (3,3):+1
    |              |               |
  MIN            MIN             MIN
   |              |               |
+---+---+      +---+---+       TERMINAL!
|       |      |       |       utility=+1
MAX   MAX    MAX     MAX
|       |      |       |
0      -1      0      +1
```

**MAX pasirenka:** `max(0, 0, +1)` → **+1** (geriausias ėjimas: **(3,3)**)

---

### Efektyvumas

**Laiko sudėtingumas:** O(b^m)
- `b` = branching factor (vid. ėjimų skaičius)
- `m` = maksimalus gylis (žaidimo ilgis)

**TicTacToe 3x3:**
- Pradžioje: ~9 ėjimai
- Po 1 ėjimo: ~8 ėjimai
- **Teoriškai:** ~9! ≈ 362,880 būsenų
- **Praktiškai:** Mažiau dėl terminalių būsenų

**Kodėl lėtas?**
```
Gylis 0: 1 būsena
Gylis 1: 9 būsenų
Gylis 2: 9 × 8 = 72 būsenų
Gylis 3: 9 × 8 × 7 = 504 būsenų
...
EKSPONENTINIS AUGIMAS!
```

---

### Praktinis pavyzdys

```python
from games import TicTacToe, minmax_player, random_player

game = TicTacToe()

# MinMax prieš random - MinMax NIEKADA nepralaimės!
result = game.play_game(minmax_player, random_player)
print(result)  # +1 arba 0 (laimės arba lygiosios)

# Du MinMax - visada lygiosios!
result = game.play_game(minmax_player, minmax_player)
print(result)  # 0 (lygiosios, abu žaidžia idealiai)
```

---

### 2. **Alpha-Beta pjaustymas**

**Idėja:**
- Pjausto šakas, kurios **negali pagerinti** rezultato
- **Alpha** (α): geriausias MAX variantas
- **Beta** (β): geriausias MIN variantas

**Taisyklės:**
- MAX pjausto kai `v >= β`
- MIN pjausto kai `v <= α`

**Implementacija:**
```python
def alpha_beta_search(state, game):
    player = game.to_move(state)

    def max_value(state, alpha, beta):
        if game.terminal_test(state):
            return game.utility(state, player)
        v = -np.inf
        for a in game.actions(state):
            v = max(v, min_value(game.result(state, a), alpha, beta))
            if v >= beta:
                return v  # Pjaustymas!
            alpha = max(alpha, v)
        return v

    def min_value(state, alpha, beta):
        if game.terminal_test(state):
            return game.utility(state, player)
        v = np.inf
        for a in game.actions(state):
            v = min(v, max_value(game.result(state, a), alpha, beta))
            if v <= alpha:
                return v  # Pjaustymas!
            beta = min(beta, v)
        return v

    best_score = -np.inf
    beta = np.inf
    best_action = None
    for a in game.actions(state):
        v = min_value(game.result(state, a), best_score, beta)
        if v > best_score:
            best_score = v
            best_action = a
    return best_action
```

---

## 🚀 Naudojimo pavyzdžiai

### Pavyzdys 1: Du atsitiktiniai žaidėjai

```python
from games import TicTacToe, random_player

game = TicTacToe()
result = game.play_game(random_player, random_player)

print(f"Rezultatas: {result}")
# +1 = X laimėjo
# -1 = O laimėjo
#  0 = lygiosios
```

### Pavyzdys 2: Žmogus prieš kompiuterį

```python
from games import TicTacToe, query_player, alpha_beta_player

game = TicTacToe()
result = game.play_game(query_player, alpha_beta_player)

# Žaidimas:
# current state:
# . . .
# . . .
# . . .
# available moves: [(1,1), (1,2), ...]
# Your move? (2,2)
```

### Pavyzdys 3: MinMax prieš Alpha-Beta

```python
from games import TicTacToe, minmax_player, alpha_beta_player

game = TicTacToe()
result = game.play_game(minmax_player, alpha_beta_player)

print(f"Rezultatas: {result}")
# Turėtų būti lygiosios (0) - abu optimalūs!
```

### Pavyzdys 4: Didesnis laukelis

```python
from games import TicTacToe, alpha_beta_player

game = TicTacToe(h=4, v=4, k=3)  # 4x4, reikia 3 iš eilės
result = game.play_game(alpha_beta_player, alpha_beta_player)
```

### Pavyzdys 5: Testavimas

```python
from games import TicTacToe

game = TicTacToe()

# Testuoja actions:
print(game.actions(game.initial))
# [(1,1), (1,2), (1,3), (2,1), (2,2), (2,3), (3,1), (3,2), (3,3)]

# Testuoja result:
state = game.result(game.initial, (2,2))
print(state.board)  # {(2,2): 'X'}
print(state.to_move)  # 'O'

# Testuoja utility:
print(game.utility(state, 'X'))  # 0 (dar nepabaigtą)
```

---

## 🎮 Kiti žaidimai

### ConnectFour

```python
class ConnectFour(TicTacToe):
    def __init__(self, h=7, v=6, k=4):
        # 7x6 lenta, reikia 4 iš eilės
        # Galima eiti tik į apatinę eilutę arba virš užimto langelio
```

**Skirtumas:**
- Ėjimai ribojami (kaip tikrame Connect Four)

### Gomoku

```python
class Gomoku(TicTacToe):
    def __init__(self, h=15, v=16, k=5):
        # 15x16 lenta, reikia 5 iš eilės
```

### Backgammon (Stochastic Game)

```python
class Backgammon(StochasticGame):
    # Žaidimas su kauliukais
    # Turi chances() ir outcome() metodus
```

---

## 📊 Algoritmo efektyvumas

| Algoritmas | Lankomų būsenų | Laiko sudėtingumas |
|------------|----------------|-------------------|
| MinMax | O(b^m) | Eksponentinis |
| Alpha-Beta | O(b^(m/2)) | Geresnis, bet vis tiek eksponentinis |
| Alpha-Beta su cutoff | O(b^d) | Kontroliuojamas gylis |

Kur:
- **b** = šakų faktorius (vidutinis ėjimų skaičius)
- **m** = maksimalus gylis (žaidimo ilgis)
- **d** = nustatytas gylis (cutoff)

---

## 💡 Patarimai

1. **TicTacToe 3x3** - Alpha-Beta randa idealų sprendimą greitai
2. **Didesni laukeliai** - naudok `alpha_beta_cutoff_search` su ribojimu
3. **Testavimui** - naudok `random_player`
4. **Derinimui** - naudok `query_player`

---

## 🔗 Nuorodos

- **Vadovėlis**: "Artificial Intelligence: A Modern Approach" (Russell & Norvig)
- **Skyrius**: Chapter 5 - Adversarial Search
- **Figūros**: 5.2, 5.3, 5.7, 5.11

---

## 📝 Licencija

Šis kodas skirtas edukaciniais tikslais AI kursui.

---

**Sukurta:** 2026-02-22
**Autorius:** Artificial Intelligence Course