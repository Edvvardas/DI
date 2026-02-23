import heapq
import os
import sys
from collections import deque

# Įgalinti ANSI spalvas ir UTF-8 Windows terminale
os.system("")
sys.stdout.reconfigure(encoding="utf-8")

# =====================================================================
# 1. AIMA UŽDAVINIO (PROBLEM) IR MAZGO (NODE) STRUKTŪRA
# =====================================================================

class Problem:
    """
    Abstrakti klasė paieškos uždaviniui, atitinkanti AIMA architektūrą.
    Apibrėžia pradinę būseną, tikslą, veiksmus ir perėjimų modelį.
    """
    def __init__(self, initial, goal=None):
        self.initial = initial
        self.goal = goal

    def actions(self, state):
        raise NotImplementedError

    def result(self, state, action):
        raise NotImplementedError

    def goal_test(self, state):
        return state == self.goal

    def path_cost(self, c, state1, action, state2):
        return c + 1

class Node:
    """
    Paieškos medžio mazgo struktūra. Saugo būseną, tėvinį mazgą, 
    atliktą veiksmą ir sukauptą kelio kainą iki šio mazgo.
    """
    def __init__(self, state, parent=None, action=None, path_cost=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.path_cost = path_cost

    def expand(self, problem):
        """Generuoja galimus mazgo vaikus pritaikant leistinus veiksmus."""
        return [self.child_node(problem, action)
                for action in problem.actions(self.state)]

    def child_node(self, problem, action):
        next_state = problem.result(self.state, action)
        next_node = Node(next_state, self, action,
                         problem.path_cost(self.path_cost, self.state, action, next_state))
        return next_node

    def path(self):
        """Atkuria kelią (mazgų seką) nuo pradinio taško iki esamo mazgo."""
        node, path_back = self, []
        while node:
            path_back.append(node)
            node = node.parent
        return list(reversed(path_back))

"""
PAAIŠKINIMAS 1 (AIMA architektūra):
Ši dalis apibrėžia pamatines abstrakčias klases pagal „Artificial Intelligence: A Modern Approach“.
- `Problem` savyje laiko problemos specifikaciją: initial state, goal test, successor (actions + result).
- `Node` padengia paieškos medžio reprezentaciją. Skirtingai nuo pačios problemos (kuri nežino, kaip mes jos ieškosime), `Node` saugo informaciją apie nueitą kelią: tėvą, veiksmą ir sukauptą kainą. Šis atskyrimas yra kritinis AIMA sprendimas, leidžiantis problemas ir algoritmus laikyti izoliuotus vienas nuo kito.
"""

# =====================================================================
# 2. MAZE PROBLEM PANAUDOJIMAS
# =====================================================================

class MazeProblem(Problem):
    """
    Labirinto uždavinys, aprašantis specifišką Problemos įgyvendinimą.
    """
    def __init__(self, grid):
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0])
        initial = None
        goal = None
        
        # Surandame S(Start) ir G(Goal) koordinates dvimačiame tinklelyje
        for r in range(self.rows):
            for c in range(self.cols):
                if grid[r][c] == 'S':
                    initial = (r, c)
                elif grid[r][c] == 'G':
                    goal = (r, c)
        
        super().__init__(initial, goal)

    def actions(self, state):
        """Išveda galimus ėjimus atsižvelgiant į sienas ir labirinto ribas."""
        r, c = state
        possible_actions = []
        moves = [(-1, 0, 'UP'), (1, 0, 'DOWN'), (0, -1, 'LEFT'), (0, 1, 'RIGHT')]
        for dr, dc, act in moves:
            nr, nc = r + dr, c + dc
            # Tikriname, ar neišeiname už kraštų ir ar tai nėra siena ('#')
            if 0 <= nr < self.rows and 0 <= nc < self.cols:
                if self.grid[nr][nc] != '#': 
                    possible_actions.append(act)
        return possible_actions

    def result(self, state, action):
        """Grąžina naują koordinatę (r, c) pagal pasirinktą judėjimo veiksmo kryptį."""
        r, c = state
        if action == 'UP': return (r - 1, c)
        elif action == 'DOWN': return (r + 1, c)
        elif action == 'LEFT': return (r, c - 1)
        elif action == 'RIGHT': return (r, c + 1)
        return state

    def path_cost(self, c, state1, action, state2):
        """
        Kainos paskaičiavimas pridedant naujos ląstelės svorį. 
        Jei ląstelė yra skaičius, ji priima tą reikšmę, kitaip bazinė kaina 1.
        """
        r, c = state2
        cell = self.grid[r][c]
        step_cost = 1
        if cell not in ('S', 'G', ' ', '#'):
            try:
                step_cost = int(cell)
            except ValueError:
                pass
        return c + step_cost

"""
PAAIŠKINIMAS 2 (Problem implementacija):
Kuriama `MazeProblem` klasė, kuri paveldi bendrąją `Problem`. 
- Reprezentacija (State): Naudojamos dvimatės matricos koordinatės `(eilutė, stulpelis)`.
- Veiksmai (Successor function): `actions()` fiksuoja ribų kirtimus bei sienas. `result()` formuluoja perėjimą.
- Kaina (`path_cost`): pritaiko sąlygą svoriniam labirintui pridedant žingsnio kainą.
Šis objektas tiesiog aprašo *kas* yra mūsų labirintas ir užkoduoją jo „žemiško“ pasaulio taisykles.
"""

# =====================================================================
# 3. PAIEŠKOS ALGORITMAI: BFS
# =====================================================================

def breadth_first_search(problem):
    """
    Breadth-First Search (Paieška į plotį) panaudojant aibę aplankytų viršūnių atmintyje.
    """
    node = Node(problem.initial)
    if problem.goal_test(node.state):
        return node, 0
        
    frontier = deque([node]) # Eilė (Queue) struktūra FIFO principui
    explored = set()
    expanded_count = 0
    
    # Optimizacija (standartiškai naudojama grafuose): palaikoma informacija apie nodes in frontier
    frontier_states = {node.state}
    
    while frontier:
        node = frontier.popleft()
        frontier_states.remove(node.state)
        
        expanded_count += 1
        explored.add(node.state)
        
        for child in node.expand(problem):
            s = child.state
            if s not in explored and s not in frontier_states:
                if problem.goal_test(s):
                    return child, expanded_count
                frontier.append(child)
                frontier_states.add(s)
                
    return None, expanded_count

"""
PAAIŠKINIMAS 3 (Breadth-First Search veikimas):
Ką daro ši dalis: Paeiliui ir radialiai lygis po lygio tikrina visas artimiausias pasiekiamas viršūnes.
Kaip veikia BFS: Naudoja FIFO (First-in First-out) principo struktūrą (Deque). Tai garantuoja, kad išplėsime visus gylio d mazgus, kol pereisime į mazgus lygyje d+1. 
Jei kaina visur pastovi (kiekvieno žingsnio kaina 1), atrandamas trumpiausias kelias. Deja, kai esame svoriniame labirinte, BFS randa taką turintį mažiausią elementų/žingsnių skaičių, bet užignoruoja pačius sunkumo svorius (jam neįdomu kainos dydžiai sumaruose).
"""

# =====================================================================
# 4. PAIEŠKOS ALGORITMAI: A* IR HEURISTIKA
# =====================================================================

def manhattan_distance(node, problem):
    """Heuristikos funkcija h(n): Manhattan atstumas atmetant sienas ir kitas kliūtis."""
    r1, c1 = node.state
    r2, c2 = problem.goal
    return abs(r1 - r2) + abs(c1 - c2)

def astar_search(problem, h_func):
    """
    A* (A-Star) paieškos algoritmas.
    Pasikliaujama informuota vertinimo formule f(n) = g(n) + h(n)
    """
    node = Node(problem.initial)
    if problem.goal_test(node.state):
        return node, 0
        
    # counter skirtas tvarkos palaikymui PriorityQueue tarp vienodas lyginimo kainas turinčių mazgų
    counter = 0 
    frontier = []
    # Pirminė prioriteto eilės inicializacija. Elementas: (f(n), counter, Node)
    heapq.heappush(frontier, (node.path_cost + h_func(node, problem), counter, node))
    
    explored = set()
    expanded_count = 0
    
    while frontier:
        _, _, node = heapq.heappop(frontier) # Plėtojamas geriausią persekiojimo rodiklį turintis mazgas
        
        if problem.goal_test(node.state):
            return node, expanded_count
            
        if node.state in explored:
            continue
            
        expanded_count += 1
        explored.add(node.state)
        
        for child in node.expand(problem):
            if child.state not in explored:
                counter += 1
                f_n = child.path_cost + h_func(child, problem)
                heapq.heappush(frontier, (f_n, counter, child))
                
    return None, expanded_count

"""
PAAIŠKINIMAS 4 (A* Search ir Heuristika veikimas):
Ką daro: A*  yra informuotosios (heuristic) paieškos algoritmas. Ši priemonė sužino, kuris kelias ne tik trumpiausias, bet ir bendrai „pigiausias“ įskaičius ląstelių svorius.
Kaip veikia A*: A* naudoją Prioritetų Eilę (PriorityQueue, naudojant heapq). Plečiamas tas mazgas, kuris turi mažiausią f(n) kainą.
  - g(n): Realiai išleisti resursai, akumuliuoti per mazgus `path_cost` (bendra patirta kainų suma)
  - h(n): Manheteno atstumas. Mūms nurodo minimalų prognozuojamą atstumą iki tikslo, leidžiant neapdoroti spėjamo labai lėto kelio.
Kodėl A* efektyvesnis: BFS bando ištirti visas kryptis (tame tarpe tolyn nuo tikslo einančius akligatvius). A* naudodamas h(n), savo „paieškos žvilgsnį“ nukreipia į finalinio tikslo pusę, palikęs šoninius tyrinėjimus neliestiems, dėl to paprastai išplečia žymiai mažiau resursų eikvojančių būsenų (mazgų).
"""

# =====================================================================
# 5. LABIRINTO ATVEJO TESTAVIMO APLINKA (PALEIDIMO BLOKAS)
# =====================================================================

# ANSI Spalvų kodai gražesniam UI
COLOR_RESET = "\033[0m"
COLOR_WALL = "\033[38;5;239m"  # Tamsiai pilka
COLOR_PATH = "\033[1;32m"      # Žalia
COLOR_START_GOAL = "\033[1;36m"# Žydra (Cyan)
COLOR_WEIGHT = "\033[1;33m"    # Geltona

def print_maze(grid, path_nodes=None):
    """Atspausdina labirintą su Unicode lentelių rėmeliais ir ANSI spalvomis."""
    path_coords = set()
    if path_nodes:
        # Sugeneruojamas rasto sprendimo taškų rinkinys
        path_coords = {node.state for node in path_nodes}
        
    cols = len(grid[0])
    
    # Viršutinis rėmelis
    print(f"{COLOR_WALL}┌" + "───┬" * (cols - 1) + f"───┐{COLOR_RESET}")
    
    for r in range(len(grid)):
        row_str = [f"{COLOR_WALL}│{COLOR_RESET}"]
        for c in range(cols):
            cell = grid[r][c]
            in_path = (r, c) in path_coords
            
            # Pasirenkamas ląstelės atvaizdavimas
            if cell == 'S':
                char = f"{COLOR_START_GOAL} S {COLOR_RESET}"
            elif cell == 'G':
                char = f"{COLOR_START_GOAL} G {COLOR_RESET}"
            elif cell == '#':
                char = f"{COLOR_WALL}███{COLOR_RESET}"
            else:
                # Svorinės ląstelės arba laisvos vietos
                if in_path:
                    # Rodyti kelią su spalva
                    if cell == ' ':
                        char = f"{COLOR_PATH} • {COLOR_RESET}"
                    else:
                        char = f"{COLOR_PATH}*{cell}*{COLOR_RESET}"
                else:
                    if cell != ' ':
                        char = f"{COLOR_WEIGHT} {cell} {COLOR_RESET}"
                    else:
                        char = "   "
                        
            row_str.append(char)
            row_str.append(f"{COLOR_WALL}│{COLOR_RESET}")
            
        print("".join(row_str))
        
        # Tarpinis rėmelis
        if r < len(grid) - 1:
            print(f"{COLOR_WALL}├" + "───┼" * (cols - 1) + f"───┤{COLOR_RESET}")
            
    # Apatinis rėmelis
    print(f"{COLOR_WALL}└" + "───┴" * (cols - 1) + f"───┘{COLOR_RESET}")

if __name__ == '__main__':
    # Simbolika: 
    # 'S' - Pradžia, 'G' - Tikslas, '#' - Neįkopiamas siena, 
    # ' ' - Laisva ėjimo zona (kaina: 1), 
    # {Skaičiai} - Klampus perėjimas su unikalia, apsunknančia kaina. 
    # Sukuriamas didesnis labirintas, kur aiškiai išryškėja A* ir BFS skirtumas.
    # BFS eis tiesiai per "pelkę" (9), nes ten mažiausiai žingsnių.
    # A* matys svorius ir darys didelį "gyvatėlės" apvažiavimą be svorių, nes suminė kaina bus mažesnė.
    labyrinth = [
        ['S', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', '9', '9', '9', '9', ' '],
        [' ', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', ' '],
        ['9', '9', ' ', ' ', ' ', ' ', ' ', ' ', '9', '9', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' '],
        ['#', ' ', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', ' ', '#'],
        [' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' '],
        ['9', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', ' '],
        [' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' '],
        ['#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', '#', ' ', '#'],
        [' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', ' ', 'G', ' ', ' ']
    ]
    
    print("\n===== Pradinis Labirintas =====")
    print_maze(labyrinth)
    print("===============================\n")
    
    problem = MazeProblem(labyrinth)
    
    # ---------------- BFS ----------------
    bfs_goal_node, bfs_expanded = breadth_first_search(problem)
    if bfs_goal_node:
        bfs_path = bfs_goal_node.path()
        print(f"[>] BFS (Neinformuota paieška į plotį): RASTAS KELIAS")
        print_maze(labyrinth, bfs_path)
        print(f"(-) Išplėsta būsenų (Expanded states): {bfs_expanded}")
        print(f"(-) Kelio ilgis (Žingsnių kiekis): {len(bfs_path) - 1}")
        print(f"(-) Bendra kelio kaina (Path cost su svoriais): {bfs_goal_node.path_cost}")
    else:
        print("BFS kelio rasti negalėjo.")
        
    print("\n===============================\n")
        
    # ---------------- A* -----------------
    astar_goal_node, astar_expanded = astar_search(problem, manhattan_distance)
    if astar_goal_node:
        astar_path = astar_goal_node.path()
        print(f"[>] A* (Informuota paieška, Manhattan heuristika): RASTAS KELIAS")
        print_maze(labyrinth, astar_path)
        print(f"(-) Išplėsta būsenų (Expanded states): {astar_expanded}")
        print(f"(-) Kelio ilgis (Žingsnių kiekis): {len(astar_path) - 1}")
        print(f"(-) Bendra kelio kaina (Path cost su svoriais): {astar_goal_node.path_cost}")
    else:
        print("A* kelio rasti negalėjo.")
