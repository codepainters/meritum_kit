# Generator znaków - Meritum vs TRS-80

W tym katalogu:

* [meritum_ic72.bin](meritum_ic72.bin) - zawartość EPROM-u oryginalnego generatora znaków z Meritum
* [mcm6670p.z29](mcm6670p.z29) - zawartość ROM-u generatora znaków z TRS-80 Model 1
* [chargen_map.py](chargen_map.py) - skrypt w Pythonie generujący PNG z wizualizacją zestawu znaków
* [m_trs80.bin](m_trs80.bin) - zestaw znaków z TRS-80 Model 1 w formacie Meritum, gotowy do wgrania do EPROM-u 2732
* [m_dual.bin](m_dual.bin) - oba zestawy znaków razem, do użycia z płytką [ROMek](../romek/) i pamięcią 2764

## O co chodzi

Próby odpalenia gier z TRS-80 na Meritum kończą się częściowym sukcesem, a to za sprawą innego zestawu znaków w EPROM-ie Meritum - zamiast małych liter pojawiają się ogonki lub puste miejsca:

![](defense_meritum.png)

Podczas gdy ten sam ekran na TRS-80 wygląda tak:

![](defense_trs80.png)

## Technikalia

Meritum i TRS-80 używają nieco  innego formatu danych generatora znaków:

|                           | TRS-80               | Meritum                                        |
| ------------------------- | -------------------- | ---------------------------------------------- |
| Wielkość ROM-u            | 1 kB (`MCM6670P`)    | 4  kB (EPROM `2732`)                           |
| Bajtów na znak (*stride*) | 8                    | 16                                             |
| Wysokość matrycy znaku    | 7                    | 12 (indeksy 0..11, indeksy 12..15 niewidoczne) |
| Szerokość matrycy znaku   | 5                    | 6 (bity D5..D0, pozostałe niewidoczne)         |
| Semigrafika               | sprzętowa            | część zawartości EPROM-u                       |
| Logika                    | piksel zapalony to 1 | piksel zapalony to 0                           |

Znaki semigrafiki w przypadku Meritum są częścią zawartości EPROM-u, podczas gdy TRS-80 **generuje semigrafikę sprzętowo**. Stąd różnica w wielkości pamięci - 50% odpada z powodu semigrafiki, kolejne 50% z powodu mniejszej matrycy (8 bajtów na znak zamiast 16).

### Zestaw znaków Meritum

Plik wygenerowany poleceniem `python chargen_map.py --meritum --output meritum_ic72.png meritum_ic72.bin`. Każda komórka to 6 kolumn (bity `D5..D0`) * 12 wierszy:

![](meritum_ic72.png)

Widzimy, że:

* wyższe (w sensie adresów) 2kB to semigrafika - zgodnie z oczekiwaniami bit `D7` bufora ekranu wybiera tryb semigrafikę, a bit `D6` nie jest używany (jest tylko 2^6 możliwych znaków semigrafiki)

* większość znaków Meritum ma 3 linie marginesu od góry i 2 linie od dołu (pozostawiając 7 linii)
  * wyjątkami są `$`, `,` ,`;`, `Ą`, `Ę`, `Ń`, `Ó`, `Ś`,  `Ź`, `Ż` - maksymalnie po 2 piksele nad / pod (linia 0 jest zawsze pusta)
* wszystkie znaki (poza semigrafiką) mają pustą skrajnie prawą kolumnę (bit `D0`) - de facto matryca znaku ma 5 kolumn

### Zestaw znaków TRS-80

Plik wygenerowany poleceniem `python chargen_map.py --trs --output mcm6670p.png mcm6670p.z29 --scale 8`. Każda komórka to 5 kolumn (bity `D4..D0`) * 8 wierszy.

![mcm6670p.png](mcm6670p.png)

Widać, że:

* nie ma (jak w Meritum) pustej kolumny z prawej - w TRS-80 dodatkowa kolumna pikseli jest realizowana sprzętowo
* odstęp między wierszami znaków zapewnia pusta pierwsza linia pikseli w każdym znaku
* ze względu na tylko 7 wierszy wysokości, znaki takie jak `p`, `q` czy `,` są przesunięte do góry

Pojedynczy znak jest wyświetlany w takim układzie (na bazie screenshotu z `mame`):

![chr_a.png](chr_a.png)

Widać więc, że sprzęt dokłada skrajnie lewą pustą kolumnę i 4 puste linie pod znakiem.

### Konwersja

Konwersja z formatu TRS-80 do Meritum sprowadza się więc do:

* zanegowania każdego bajtu i ustawienia 3 najstarszych bitów na 1 (ponieważ znaki są wyrównane do prawej, załatwia to też lewą, pustą kolumnę pikseli)
* dołożenia do każdego znaku 8 bajtów `0xFF` - 4 puste linie pod znakiem + 4 bajty dopełniające do 16 bajtów per znak
* uzupełnienia o blok semigrafiki 

Dokładnie to robi skrypt [tsr2mer.py](tsr2mer.py). 

Tak wygląda porównanie obu zestawów - Meriutm i TRS-80 po konwersji. Widać wyraźnie przesunięcie znaków, ale tutaj wzoruję się na `mame`.

![combined.png](combined.png) 

