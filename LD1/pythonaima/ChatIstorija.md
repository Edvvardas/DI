# Žingsnių ir pokalbių istorija: „Maze Problem“ su AIMA

Šis `README.md` failas aprašo istoriją ir procesą, kaip buvo kuriamas `mazeProblem.py` projektas pagal naudotojo instrukcijas.

## 1. Sukurti AIMA Pagrindus ir Paieškos Algoritmus
**Naudotojo užklausa (1 žingsnis):**  
Reikėjo sukurti pilnai veikiančią „Maze Problem“ užduotį naudojant „Artificial Intelligence: A Modern Approach“ (AIMA) architektūros standartus. Buvo paprašyta:
- Pagrindinių klasių struktūros: `Problem` ir `Node`.
- Kelių paieškos algoritmų: **BFS** (Breadth-First Search) ir **A\*** (A-Star su Manhateno atstumo heuristika).
- Rodyti pradinį labirintą, apskaičiuotą rastą kelią, kelio ilgį, bendrą kainą, ir ištirtų būsenų skaičius (expanded nodes).
- Parašyti išsamius akademinius komentarus su atsiskaitymui naudotu paaiškinimu, kaip sistema veikia ir kuo algoritmai skiriasi (pvz. kodėl A* sumūrija mažiau būsenų ląstelėse su skirtingais svoriais).

**Rezultatas:**  
Sukurtas `mazeProblem.py` veikiantis kodas. A* algoritmas vizualiai sėkmingai atskleidė savo pranašumą orientuodamasis optimaliau nei aklai plūstantis BFS.

## 2. Pagerinti Labirinto Atvaizdavimą (UI)
**Naudotojo užklausa (2 žingsnis):**  
_„Padaryk, kad labirinto UI būtų suprantamesnis žmogui“_

**Rezultatas:**  
Buvo pakeista `print_maze` funkcija, atvaizduojant pradinį terminalo spausdinimą su aiškiais blokais ir tinklelio sistema (`+---+---+`). Pradžia pažymėta `[S]`, Tikslas – `[G]`, o sienos pavaizduotos aiškiais ASCII simboliais (naudojome `###`). Pėdsakai išskirti naudojant žvaigždutes ` * `.

## 3. Pridėti Spalvas bei Padidinti Labirinto Sudėtingumą
**Naudotojo užklausa (3 žingsnis):**  
_„Windows konsolė pagal nutylėjimą nenaudoja UTF-8 ir ANSI... naudok sita grazesniam ui, padaryk labirinta didesni ir sunkesni“_

**Rezultatas:**  
Kodas dar kartą atnaujintas, papildant:
- `os.system("")` ir `sys.stdout.reconfigure(encoding="utf-8")` įgalino standartinę „Windows Terminal“ konsolę spausdinti ANSI spalvas ir pilnaverčius UTF-8 Unicode brūkšninius simbolius.
- Tinklelis (`+---+`) pakeistas ištisiniais brūkšneliais (`┌───┐`, `│`).
- Sienos atvaizduojamos su pilno užpildymo bloku (`███`).
- Pridėtos ryškios ANSI spalvos elementams: žydrokiai pradžiai/pabaigai, geltona svoriams, bei žalia kelio pėdsakui.
- **Labirinto evoliucija:** Pakeistas laukas į daug didesnę schemą (9x20), kurioje įdėtos didžiulės kliūtys, priverčiančios algoritmus priimti visiškai skirtingus maršrutus. (BFS dabar atkakliai lenda tiesiai per „pelkės“ ląsteles vertės 9, o A* apskaičiuoja atstumo kainų efektyvumą ir daro tolimą, bet realiai „pigesnį“ apvažiavimą).

## 4. README failas (Dabartinis)
**Naudotojo užklausa (4 žingsnis):**  
_„Sukurk readme.md faila su musu pokalbiu istorija“_

**Rezultatas:**  
Sugeneruotas šis dokumentas su istorijos išklotine.
