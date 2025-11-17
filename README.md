# gra-w-zycie

## 2D Gra w życie
### Użycie:
    python game_of_life.py [opcje]
### Opcje:
    --rows INT          Liczba wierszy siatki (domyślnie: 200)
    --cols INT          Liczba kolumn siatki (domyślnie: 200)
    --pattern NAZWA     Wzorzec startowy: glider, block, toad, pulsar (domyślnie: glider)
    --boundary TYP      Typ granicy: periodic, reflect (domyślnie: periodic)
    --rule REGUŁA       Zasady gry: classic, custom (domyślnie: classic)
    --interval MS       Opóźnienie między klatkami w ms (domyślnie: 60)
### Sterowanie:
    SPACJA             Pauza/wznowienie
    STRZAŁKA W PRAWO   Pojedynczy krok
    R                  Reset symulacji
### Przykłady:
    python game_of_life.py --pattern pulsar --boundary reflect
    python game_of_life.py --rows 300 --cols 300 --rule custom --interval 100
