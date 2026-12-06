# Macierz śledzenia OrangeHRM

Wiersz przedstawia jeden przypadek i funkcję, której zachowanie ten przypadek weryfikuje. Funkcje i ich identyfikatory są robocze do czasu uzgodnienia z analizą produktu. Priorytety testów są propozycją. Priorytety funkcji według MoSCoW uzupełni zespół po zakończeniu analizy produktu.

| ID testu | Funkcja | Oczekiwane zachowanie objęte testem | Priorytet testu | Źródło |
|---|---|---|---|---|
| FT-A01 | F01 Logowanie | Poprawne dane otwierają Dashboard. | Wysoki | A |
| FT-A02 | F01 Logowanie | Błędne hasło powoduje komunikat „Invalid credentials”, a formularz pozostaje widoczny. | Wysoki | A |
| FT-A03 | F01 Logowanie | Pusta nazwa użytkownika powoduje komunikat „Required” przy tym polu. | Średni | A |
| FT-A04 | F01 Logowanie | Puste hasło powoduje komunikat „Required” przy tym polu. | Średni | A |
| FT-A05 | F02 Wylogowanie | Ponowne otwarcie adresu Dashboardu po wylogowaniu przekierowuje do logowania. | Wysoki | A |
| FT-B01 | F03 Dodawanie stanowiska | Na liście pojawia się stanowisko z podaną nazwą i opisem. | Wysoki | B |
| FT-B02 | F03 Dodawanie stanowiska | Próba zapisu bez nazwy powoduje komunikat „Required”. | Średni | B |
| FT-B03 | F04 Edycja stanowiska | Po ponownym otwarciu formularza widać zapisany nowy opis. | Średni | B |
| FT-B04 | F05 Usuwanie stanowiska | Po potwierdzeniu usunięcia i odświeżeniu listy stanowisko znika. | Wysoki | B |
| FT-C01 | F06 Dodawanie pracownika | Zapis otwiera profil z podanym imieniem, nazwiskiem i ID. | Wysoki | C |
| FT-C02 | F06 Dodawanie pracownika | Brak nazwiska powoduje komunikat „Required”, a formularz dodawania pozostaje otwarty. | Średni | C |
| FT-C03 | F07 Wyszukiwanie pracownika po ID | Wynik dla istniejącego ID zawiera właściwy identyfikator i nazwisko. | Wysoki | C |
| FT-C04 | F07 Wyszukiwanie pracownika po ID | Dla ID bez dopasowania lista jest pusta i pojawia się „No Records Found”. | Średni | C |
| FT-C05 | F08 Edycja danych pracownika | Po zmianie nazwiska wyszukanie po ID zwraca wiersz z nowym nazwiskiem. | Wysoki | C |
| FT-D01 | F09 Dodawanie wakatu | Po ponownym otwarciu listy wiersz nowego wakatu zawiera wybrane stanowisko. | Wysoki | D |
| FT-D02 | F09 Dodawanie wakatu | Pusta nazwa powoduje komunikat „Required”, a formularz dodawania pozostaje otwarty. | Średni | D |
| FT-D03 | F10 Filtrowanie wakatów według stanowiska | Filtr pokazuje wakat wybranego stanowiska i ukrywa wakat kontrolny innego stanowiska. | Średni | D |
| FT-D04 | F11 Edycja wakatu | Po ponownym otwarciu listy widać nową nazwę wakatu, a wiersz ze starą nazwą znika. | Średni | D |
| NF-01 | F01 Logowanie | Mediana czasu do wyświetlenia nagłówka Dashboard spełnia przyjęty próg. | Wysoki | [Projekt przypadku](NF-01.md) |
| NF-02 | F01 Logowanie | Użytkownik przechodzi klawiszem Tab przez pola i przycisk w logicznej kolejności, a Enter otwiera Dashboard. | Wysoki | [Projekt przypadku](NF-02.md) |
| NF-03 | F01 Logowanie | Przy szerokościach 360 i 1280 pikseli CSS oba pola i przycisk mieszczą się w obszarze strony i pozwalają się zalogować bez przewijania w poziomie. | Średni | [Projekt przypadku](NF-03.md) |
| NF-04 | F01 Logowanie | Po wpisaniu hasła i opuszczeniu pola kontrolka zachowuje typ hasłowy, a wpisany ciąg nie pojawia się w widocznym tekście formularza. | Wysoki | [Projekt przypadku](NF-04.md) |

Grupy obejmują testy funkcjonalne Selenium w plikach [A — logowanie](../tests/test_login.py), [B — stanowiska](../tests/test_job_titles.py), [C — pracownicy](../tests/test_employee.py) i [D — wakaty](../tests/test_vacancies.py). FT-A03 i FT-A04 to osobne warianty jednego testu parametryzowanego. Wszystkie cztery przypadki niefunkcjonalne mają [implementację w pytest](../tests/test_nonfunctional.py) oraz [wyniki wykonania](wyniki-niefunkcjonalne.md).
