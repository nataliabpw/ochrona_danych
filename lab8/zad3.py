import os
import sys
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

KATALOG = Path(".")
PACZKA = KATALOG / "paczka.bin"
KLUCZ_PRYWATNY = KATALOG / "klucz_prywatny.pem"
KLUCZ_PROWADZACEGO = KATALOG / "klucz_prowadzacego.pem"
HASLO_KLUCZA = b"Lab8-cwiczenie"

OAEP = padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(), label=None)
NONCE_LEN = 12
TAG_LEN = 16


class BladFormatu(Exception):
    pass


def czytaj(sciezka: Path) -> bytes:
    with open(sciezka, "rb") as f:
        return f.read()


def rozbierz(dane: bytes, k: int):
    if len(dane) < 2:
        raise BladFormatu("plik krótszy niż 2 B nagłówka")
    L = int.from_bytes(dane[0:2], "big")
    if L != k:
        raise BladFormatu(f"L = {L}, a moduł RSA ma {k} B")
    if len(dane) < 2 + L + NONCE_LEN + TAG_LEN:
        raise BladFormatu(f"plik ma {len(dane)} B, minimum to {2 + L + NONCE_LEN + TAG_LEN} B")
    enc_klucz = dane[2:2 + L]
    nonce = dane[2 + L:2 + L + NONCE_LEN]
    kryptogram = dane[2 + L + NONCE_LEN:]
    return L, enc_klucz, nonce, kryptogram


def odszyfruj(dane: bytes, prywatny) -> tuple[int, bytes]:
    k = prywatny.key_size // 8
    L, enc_klucz, nonce, kryptogram = rozbierz(dane, k)
    klucz_aes = prywatny.decrypt(enc_klucz, OAEP)
    if len(klucz_aes) != 32:
        raise BladFormatu("odszyfrowany klucz AES nie ma 32 B")
    
    tekst = AESGCM(klucz_aes).decrypt(nonce, kryptogram, None)
    return L, tekst


def zaszyfruj(tekst: bytes, publiczny) -> bytes:
    klucz_aes = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(NONCE_LEN)
    kryptogram = AESGCM(klucz_aes).encrypt(nonce, tekst, None)
    enc_klucz = publiczny.encrypt(klucz_aes, OAEP)
    return len(enc_klucz).to_bytes(2, "big") + enc_klucz + nonce + kryptogram


def bezpiecznie_odszyfruj(dane: bytes, prywatny, opis: str):
    try:
        L, tekst = odszyfruj(dane, prywatny)
        return L, tekst
    except BladFormatu as ex:
        print(f"{opis}: ODRZUCONO - zły format ({ex})")
    except InvalidTag:
        print(f"{opis}: ODRZUCONO - błędny tag GCM")
    except ValueError as ex:
        print(f"{opis}: ODRZUCONO - błąd RSA-OAEP ({ex})")
    return None


def main():
    login = 'nataliabpw'

    prywatny = serialization.load_pem_private_key(czytaj(KLUCZ_PRYWATNY), password=HASLO_KLUCZA)
    print(f"Wczytano klucz prywatny PKCS#8: RSA {prywatny.key_size} bitów")

    print("\n-- 1. paczka.bin --")
    paczka = czytaj(PACZKA)
    wynik = bezpiecznie_odszyfruj(paczka, prywatny, "paczka.bin")
    if wynik is None:
        sys.exit(1)
    L, tekst = wynik
    tekst = tekst.decode("utf-8")
    print(f"L = {L}, rozmiar pliku = {len(paczka)} B")
    print("Tekst:\n" + tekst)
    slowo = next(w.split(":", 1)[1].strip() for w in tekst.splitlines()
                 if w.lower().startswith("słowo kontrolne"))

    for opis, zle in [("plik 1 B", paczka[:1]),
                      ("plik ucięty", paczka[:2 + L + NONCE_LEN + TAG_LEN - 1])]:
        bezpiecznie_odszyfruj(zle, prywatny, opis)

    print("\n-- 2. odpowiedz.bin --")
    publiczny = serialization.load_pem_public_key(czytaj(KLUCZ_PROWADZACEGO))
    tresc = f"{slowo}\n{login}".encode("utf-8")
    odpowiedz = zaszyfruj(tresc, publiczny)
    with open("odpowiedz.bin", "wb") as f:
        f.write(odpowiedz)
    L_odp = int.from_bytes(odpowiedz[:2], "big")
    print(f"Zapisano odpowiedz.bin: {len(odpowiedz)} B = 2 + L({L_odp}) + 12 + "
          f"{len(tresc)} (tekst) + 16 (tag)")

    print("\n-- 3. Kopia paczki ze zmienionym bajtem kryptogramu --")
    kopia = bytearray(paczka)
    kopia[2 + L + NONCE_LEN] ^= 0x01
    with open("paczka_zmieniona.bin", "wb") as f:
        f.write(kopia)
    if bezpiecznie_odszyfruj(bytes(kopia), prywatny, "paczka_zmieniona.bin") is not None:
        print("UWAGA: zmieniona paczka została zaakceptowana - błąd!")


if __name__ == "__main__":
    main()