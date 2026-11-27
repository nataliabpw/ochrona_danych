# Laboratorium 8 - RSA i podpis cyfrowy

**Natalia Biernacka - 331665**

## Zadanie 1

- **Testy potęgowania:** OK (4^13 mod 497 = 445, a^0 mod n = 1)
- n = 1466056398307 (41 bitów), e = 65537, bloków: 30
- p = 1048601, q = 1398107  (p*q == n)  czas faktoryzacji: 0.129 s (dzielenie próbne)
- phi = 1466053951600, d = 1396416556673, (e*d) mod phi = 1
- **Tekst jawny (120 B):** 'Klucz RSA o długości 41 bitów rozkładasz na czynniki w ułamku sekundy. Bezpieczne RSA ma co najmniej 2048 bitów.'
- **Wniosek:** dzielenie próbne wymaga ok. sqrt(n) prób, czyli dla 2048-bitowego n ok. 2^1024 dzieleń, co jest niewykonalne w żadnym realnym czasie (nawet najlepsze znane algorytmy faktoryzacji nie łamią dziś takiego modułu).

## Zadanie 2

| Dokument | Wynik |
|---|---|
| faktura.txt | BŁĄD |
| protokol.txt | OK |
| regulamin.txt | BŁĄD |
| umowa.txt | OK |

- Własny klucz RSA 3072, `podpis.txt` = „Laboratorium 8: nataliabpw”, podpis 384 B
- Weryfikacja **przed zmianą: OK**; po zmianie jednego bajtu kopii ('L' -> 'M'): **BŁĄD**.
- **Wniosek:** poprawny podpis z kluczem z niezaufanego źródła potwierdza tylko, że podpisał właściciel tego klucza i treść się nie zmieniła – nie potwierdza, kim jest ten właściciel (atakujący mógł podsunąć własny klucz), dlatego klucz trzeba powiązać z osobą przez certyfikat lub porównanie odcisku innym kanałem


## Zadanie 3

- `paczka.bin`: **L = 256** (RSA 2048), rozmiar pliku = 452 B; format sprawdzony (>= 2 B, L = długość modułu, >= L + 30 B)
- Pierwszy wiersz tekstu: **„Gratulacje, paczka odszyfrowana poprawnie.”**
- `odpowiedz.bin`: **L = 384**
- Zmiana 1 bajtu kryptogramu w kopii paczki: **odrzucono – błędny tag GCM (InvalidTag)**, tekst nie został ujawniony; Plik ucięty też odrzucony (zły format).
- **Wniosek:** RSA-OAEP zaszyfruje jednorazowo najwyżej k - 2*hLen - 2 B (190 B dla RSA 2048) i jest wolne, więc dane dowolnej długości szyfruje szybki AES-GCM (który dodatkowo chroni integralność tagiem), a RSA tylko 32-bajtowy klucz AES, dzięki czemu nie trzeba wcześniej uzgadniać wspólnego klucza z odbiorcą
