# Wyniki testów niefunkcjonalnych OrangeHRM

6 grudnia 2026 r. wykonano cztery przypadki na [publicznej instancji OrangeHRM](https://opensource-demo.orangehrmlive.com/). Stopka aplikacji wskazywała OrangeHRM OS 5.9.1. Środowisko obejmowało Windows, Chrome 158.0.8127.36 w trybie headless, Python 3.13.5, Selenium 4.54.0 i pytest 9.2.0. Aktywny interfejs sieciowy z bramą domyślną korzystał z Wi-Fi.

| Przypadek | Wynik | Obserwacja |
|---|---|---|
| [NF-01](NF-01.md) | Zaliczony | Pięć kolejnych sesji zakończyło się wyświetleniem Dashboardu. Czasy od kliknięcia do wykrycia nagłówka wyniosły kolejno 1,5542 s, 1,5291 s, 1,9073 s, 1,3803 s i 1,1117 s. Mediana 1,5291 s spełniła roboczy próg ≤ 3,00 s. |
| [NF-02](NF-02.md) | Zaliczony | Początkowy fokus był na polu nazwy użytkownika. Kolejne naciśnięcia Tab przeniosły go na hasło i przycisk Login. Enter otworzył Dashboard. |
| [NF-03](NF-03.md) | Zaliczony w obu wariantach | Przy obszarze strony 360 × 800 szerokość treści i dostępna szerokość wynosiły po 350 px CSS. Przy 1280 × 800 obie wynosiły 1280 px CSS. Pola i przycisk mieściły się w poziomie, pozycja przewijania poziomego wynosiła 0 i oba logowania się powiodły. |
| [NF-04](NF-04.md) | Zaliczony | Po wpisaniu sztucznego ciągu oraz po opuszczeniu pola jego wartość była kompletna, typ kontrolki wynosił `password`, a ciąg nie występował w widocznym tekście formularza. |

pytest zgłosił **5 zaliczonych pozycji w 92,98 s**. NF-03 jest jednym przypadkiem uruchamianym z dwoma zestawami danych. Czas całego przebiegu obejmuje przygotowanie i zamykanie sesji Chrome. Pomiary NF-01 dotyczą jednego użytkownika publicznej instancji w podanych warunkach.

## Uruchomienie testów w widocznym oknie Chrome

W katalogu repozytorium, w środowisku Python z zależnościami z `requirements.txt`, uruchom:

```powershell
python -m pytest -v -s --durations=0 tests/test_nonfunctional.py
```
