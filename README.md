# ROS2 alapú automatikus vészfékező rendszer szimulációja

## 1. Projekt bemutatása

A projekt célja egy ROS2 alapú automatikus vészfékező rendszer (Automatic Emergency Braking – AEB) szimulációjának megvalósítása Python programozási nyelven.

A rendszer egy haladó jármű és egy előtte elhelyezkedő, álló akadály közötti távolságot figyeli. A jármű sebessége és az akadály távolsága alapján folyamatosan meghatározza az ütközés kockázatát, majd szükség esetén figyelmeztetést vagy automatikus fékezési parancsot generál.

A rendszer működése RViz2 segítségével háromdimenziós környezetben követhető nyomon, ahol megjelenik a jármű, az akadály, az aktuális sebesség, a távolság és az AEB állapota.

A projekt a Széchenyi István Egyetem Autonóm járművek és robotok programozása (GKNB_AUTM078) tantárgyának nagy féléves beadandójaként készült.

## 2. Felhasznált technológiák

- ROS2 Humble
- Python 3
- Ubuntu 22.04
- WSL2
- RViz2
- ROS2 topic kommunikáció
- TF2 koordinátarendszer-kezelés
- Colcon build rendszer

## 3. A rendszer felépítése

A rendszer négy különálló ROS2 node-ból épül fel, amelyek topicokon keresztül kommunikálnak egymással.

### 3.1. Járműszimulátor

Fájl: `vehicle_simulator.py`

A jármű mozgását szimulálja, és folyamatosan frissíti annak sebességét és pozícióját.

Feladatai:
- A jármű kezdeti sebességének beállítása.
- A pozíció folyamatos frissítése.
- A fékezési parancsok fogadása.
- A sebesség csökkentése a megadott lassulás alapján.
- A jármű állapotadatainak publikálása.

### 3.2. Akadályszimulátor

Fájl: `obstacle_simulator.py`

A jármű előtt található álló akadályt modellezi.

A rendszer a jármű aktuális pozíciója és az akadály rögzített pozíciója alapján számítja ki a közöttük lévő távolságot.

### 3.3. AEB vezérlő

Fájl: `aeb_controller.py`

A rendszer központi eleme, amely a jármű sebességéből és az akadály távolságából meghatározza a szükséges beavatkozást.

A vezérlő kiszámítja:
- Az ütközésig hátralévő időt (Time To Collision – TTC).
- A fékezéshez szükséges távolságot.
- A reakcióidő alatt megtett utat.
- A biztonságos megálláshoz szükséges teljes távolságot.

A vezérlő négy állapotot különböztet meg:

| Állapot | Jelentés |
|---|---|
| SAFE | A jármű biztonságos távolságban halad. |
| WARNING | A jármű megközelíti az akadályt, figyelmeztetés szükséges. |
| BRAKING | A rendszer automatikus fékezést hajt végre. |
| STOPPED | A jármű megállt. |

### 3.4. Vizualizáció

Fájl: `visualizer.py`

A vizualizációs node RViz2 markerekkel jeleníti meg a szimuláció aktuális állapotát.

A megjelenítés tartalmazza:
- A jármű és az akadály háromdimenziós modelljét.
- A jármű sebességét.
- Az akadály távolságát.
- Az AEB aktuális állapotát.
- Az állapotnak megfelelő színjelzést.
- Automatikus kamerakövetést TF2 segítségével.

A jármű színe az aktuális állapottól függően változik: zöld (SAFE), sárga (WARNING), narancssárga (BRAKING), illetve kék (STOPPED). Az akadály piros színnel jelenik meg.

## 4. ROS2 kommunikáció

A node-ok közötti adatátvitel ROS2 topicokon keresztül történik.

| Topic | Üzenettípus | Funkció |
|---|---|---|
| `/vehicle/speed` | Float32 | Jármű sebessége m/s-ban |
| `/vehicle/position` | Float32 | Jármű pozíciója méterben |
| `/obstacle/distance` | Float32 | Akadály távolsága méterben |
| `/vehicle/brake_command` | Float32 | Fékezési lassulás m/s²-ben |
| `/aeb/status` | String | AEB aktuális állapota |
| `/aeb/ttc` | Float32 | Ütközésig hátralévő idő másodpercben |
| `/aeb/markers` | MarkerArray | RViz2 vizualizáció |

A vizualizáció ezenfelül a `map` és `vehicle_frame` koordinátarendszerek közötti transzformációt is publikálja.

## 5. A fékezési algoritmus működése

A vezérlő a jármű aktuális sebessége és az akadály távolsága alapján határozza meg az ütközés kockázatát.

### Time To Collision (TTC)

A TTC megadja, hogy változatlan sebesség mellett mennyi idő múlva érné el a jármű az akadályt.

**TTC = távolság / sebesség**

A jelenlegi modell álló akadállyal számol.

### Féktávolság

A fékezés során szükséges út:

**Féktávolság = sebesség² / (2 × lassulás)**

A teljes megállási távolság meghatározásakor a vezérlő figyelembe veszi a reakcióidő alatt megtett utat és az előírt biztonsági távolságot is.

A rendszer alapértelmezett paraméterei:

| Paraméter | Érték |
|---|---:|
| Maximális lassulás | 7 m/s² |
| Reakcióidő a távolságszámításhoz | 0,5 s |
| Biztonsági távolság | 5 m |
| Figyelmeztetési TTC-küszöb | 5 s |
| Vezérlési ciklus | 0,1 s |

Amennyiben a jármű eléri a számított megállási távolság küszöbét, a vezérlő fékezési parancsot küld a járműszimulátornak. A fékezés a megállásig aktív marad.

A reakcióidő a döntési távolság számításában szerepel, a szimulált fékparancs végrehajtása viszont külön késleltetés nélkül történik.

## 6. Telepítés és indítás

### 6.1. Repository klónozása

A megfelelően telepített ROS2 Humble környezetben:

```bash
mkdir -p ~/ros2_ws/src
cd ~/ros2_ws/src

git clone https://github.com/turorudi666/ros2_aeb_simulation.git
```

### 6.2. Build

```bash
source /opt/ros/humble/setup.bash
cd ~/ros2_ws

colcon build --packages-select ros2_aeb_simulation --symlink-install
```

### 6.3. Környezet betöltése

```bash
source ~/ros2_ws/install/setup.bash
```

### 6.4. Teljes szimuláció indítása

```bash
ros2 launch ros2_aeb_simulation aeb_simulation.launch.py
```

A launch fájl elindítja a járműszimulátort, az akadályszimulátort, az AEB vezérlőt, a vizualizációs node-ot, valamint az RViz2 alkalmazást.

Az RViz2 automatikusan betölti a `config/aeb.rviz` konfigurációt.

A járműszimulátor késleltetve indul, hogy a többi komponensnek legyen ideje elindulni.

A szimuláció a terminálban a `Ctrl + C` billentyűkombinációval állítható le.

## 7. RViz2 vizualizáció

A vizualizáció a jármű mozgását és az automatikus fékezés folyamatát szemlélteti.

A mentett RViz2 konfiguráció a következő beállításokat használja:

- Fixed Frame: `map`
- MarkerArray topic: `/aeb/markers`
- Target Frame: `vehicle_frame`
- Kameratípus: Orbit

A kamerakövetés lehetővé teszi, hogy a nézet automatikusan a mozgó járműhöz igazodjon, így nem szükséges manuálisan módosítani a kamera pozícióját.

### A szimuláció képernyőképei

**Biztonságos haladás (SAFE)**

![SAFE állapot](img/safe.png)

**Figyelmeztetési állapot (WARNING)**

![WARNING állapot](img/warning.png)

**Automatikus fékezés (BRAKING)**

![BRAKING állapot](img/braking.png)

**Megállás az akadály előtt (STOPPED)**

![STOPPED állapot](img/stopped.png)

## 8. Tesztelés

A rendszer működését három különböző szimulációs helyzetben ellenőriztem.

| Teszteset | Kezdősebesség | Akadály kezdeti távolsága | Megállás az akadály előtt | Eredmény |
|---|---:|---:|---:|---|
| Normál fékezés | 50 km/h | 120 m | 12,5 m | Sikeres |
| Nagy sebesség | 90 km/h | 150 m | 16,6 m | Sikeres |
| Közeli akadály | 50 km/h | 30 m | 11,4 m | Sikeres |

### 8.1. Normál fékezés

A jármű 50 km/h kezdősebességről indult, az akadály 120 méterre helyezkedett el.

Az AEB vezérlő érzékelte a csökkenő távolságot, majd automatikusan fékezést kezdeményezett. A jármű 12,5 méterrel az akadály előtt megállt.

### 8.2. Nagy sebesség

A második tesztben a kezdősebesség 90 km/h, az akadály távolsága pedig 150 méter volt.

A vezérlő a nagyobb sebességhez tartozó féktávolságot figyelembe véve kezdeményezte a fékezést. A jármű 16,6 méterrel az akadály előtt állt meg.

### 8.3. Közeli akadály

A harmadik teszt 50 km/h kezdősebességgel és 30 méterre elhelyezkedő akadállyal történt.

A vezérlő a közeli akadály miatt gyorsan fékezési állapotba váltott. A jármű 11,4 méterrel az akadály előtt megállt.

### 8.4. Tesztelési eredmények összegzése

Mindhárom vizsgált esetben működött az automatikus fékezés, és a jármű az akadály előtt megállt.

A tesztek alapján a rendszer az alkalmazott egyszerűsített szimulációs modellben különböző kezdősebességek és akadálytávolságok mellett is képes volt a fékezés végrehajtására.

## 9. Korlátok és továbbfejlesztési lehetőségek

A jelenlegi rendszer egy egyszerűsített, egydimenziós járműmodellt alkalmaz, amely egy álló akadály megközelítését vizsgálja.

A szimuláció nem tartalmaz valós járműdinamikai modellt, szenzorzajt vagy külön modellezett fékreakció-késleltetést.

Lehetséges továbbfejlesztések:
- Mozgó akadályok támogatása.
- Különböző fékezési intenzitások alkalmazása.
- Szenzoradatok késleltetésének és zajának modellezése.
- A szimulációs paraméterek futás közbeni módosítása.
- További forgalmi szituációk tesztelése.

A megvalósított rendszer oktatási és demonstrációs célú szimuláció, nem használható valós jármű biztonsági vezérlőjeként.

## 10. Projektinformációk

**Készítette:** Danis Balázs

**Egyetem:** Széchenyi István Egyetem

**Tantárgy:** Autonóm járművek és robotok programozása (GKNB_AUTM078)

**Fejlesztési környezet:** ROS2 Humble, Python, Ubuntu 22.04, WSL2

**GitHub:** https://github.com/turorudi666/ros2_aeb_simulation
