import math
import sys
import time

PLIK = "male_rsa.txt"
BLOK = 4  # długość bloku tekstu jawnego w bajtach


def modpow(podstawa: int, wykladnik: int, modul: int) -> int:
    if modul == 1:
        return 0
    wynik = 1
    podstawa %= modul
    while wykladnik > 0:
        if wykladnik % 2 == 1:
            wynik = (wynik * podstawa) % modul
        podstawa = (podstawa * podstawa) % modul
        wykladnik //= 2
    return wynik


def faktoryzuj(n: int) -> tuple[int, int]:
    if n % 2 == 0:
        return 2, n // 2
    granica = math.isqrt(n)
    dzielnik = 3
    while dzielnik <= granica:
        if n % dzielnik == 0:
            return dzielnik, n // dzielnik
        dzielnik += 2
    raise ValueError("n nie ma dzielnika <= sqrt(n) - jest liczbą pierwszą")


def wczytaj(plik: str):
    wartosci = {}
    with open(plik, "r", encoding="utf-8") as f:
        for linia in f:
            if "=" in linia:
                klucz, wartosc = linia.split("=", 1)
                wartosci[klucz.strip()] = wartosc.strip()
    n = int(wartosci["n"])
    e = int(wartosci["e"])
    c = [int(x) for x in wartosci["c"].split(",")]
    return n, e, c


def main():
    # 1. testy potęgowania
    assert modpow(4, 13, 497) == 445
    assert modpow(12345, 0, 97) == 1
    assert modpow(65, 17, 3233) == 2790
    for a, b, m in [(2, 100, 1009), (7, 65537, 1466056398307), (0, 5, 11)]:
        assert modpow(a, b, m) == pow(a, b, m)
    print("Testy potęgowania: OK (4^13 mod 497 = 445, a^0 mod n = 1)")

    n, e, c = wczytaj(PLIK)
    print(f"n = {n} ({n.bit_length()} bitów), e = {e}, bloków: {len(c)}")

    # 2. faktoryzacja z pomiarem czasu
    t0 = time.perf_counter()
    p, q = faktoryzuj(n)
    czas = time.perf_counter() - t0
    assert p * q == n
    print(f"p = {p}, q = {q}  (p*q == n)  czas faktoryzacji: {czas:.3f} s")

    # 3. klucz prywatny
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)
    assert (e * d) % phi == 1
    print(f"phi = {phi}, d = {d}, (e*d) mod phi = {(e * d) % phi}")

    # odszyfrowanie
    bajty = b""
    for ci in c:
        m = modpow(ci, d, n)
        bajty += m.to_bytes(BLOK, "big")
    tekst = bajty.decode("utf-8")
    print(f"Tekst jawny ({len(bajty)} B): {tekst.rstrip(' ')!r}")


if __name__ == "__main__":
    main()