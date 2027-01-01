# Memoroid

Jedną z bolączek przy serwisowaniu Meritum jest to, że RAM komputera znajduje się na płycie klawiatury, nie można więc bez niej uruchomić komputera. Ale jednocześnie założenie płyty klawiatury skutecznie uniemożliwia dostanie się do płyty głównej sondą oscyloskopu czy końcówką multimetru.

Projekt *Memoroid* to mała płytka z pamięcią RAM, którą można zainstalować w złączu `ZM1` płyty głównej (prawy tylny róg), dzięki czemu możemy uruchomić komputer, nie tracąc przy tym dojścia do elementów na płycie. Przy uruchamianiu przydatna może też być klawiatura serwisowa [KlawiCord](../klawicord/).

Dodatkowo *Memoroid* zawiera 8 LED-ów które można ustawiać (logika dodatnia, tj 1 - LED zapalony) przez zapis pod dowolny adres I/O z zakresu `0xC0..0xCF`, np. z poziomu BASIC-a:

```
OUT 192, 170
```

Planowane zastosowanie to wyświetlanie kodów błędów EPROM-u serwisowego.

![](memoroid_render.png)

Projekt używa pamięci SRAM 1MBit (128k x 8), które są ciągle łatwo osiągalne i tanie (w wersji SMD). Polecam tu ofertę [TVSAT-SHOP](https://shop.tvsat.com.pl/pl/c/Uklady-SRAM/578) (trzeba tylko uważać, aby wybrać pamięć zasilaną napięciem 5V).

W tym katalogu:

* [memoroid.kicad_pro](memoroid.kicad_pro) - projekt w formacie KiCad
* [pliki Gerber](memoroid_gerbers.zip) - gotowe do zamówienia płytki
* [interaktywny BOM](memoroid_ibom.html)
* schemat w PDF - [kolorowy](memoroid.pdf) i [czarno-biały](memoroid_bw.pdf)
* [gal](gal) - logika układu GAL16V8
  * [memoroid.pld](gal/memoroid.pld) - kod źródłowy
  * [memoroid.jed](gal/memoroid.jed) - plik JEDEC, gotowy do zaprogramowania układu
  * [memoroid.pin](gal/memoroid.pin) - opis wyprowadzeń

