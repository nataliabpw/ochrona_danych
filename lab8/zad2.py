import os
import sys
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa

KATALOG = Path(".")
DOKUMENTY = KATALOG / "dokumenty"
KLUCZ_PODPISU = KATALOG / "klucz_podpisu.pem"

MOJ_PUBLICZNY = Path("moj_klucz_publiczny.pem")
MOJ_PRYWATNY = Path("moj_klucz_prywatny.pem")

PSS = padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=32)
HASH = hashes.SHA256()


def czytaj(sciezka: Path) -> bytes:
    with open(sciezka, "rb") as f:
        return f.read()


def zapisz(sciezka: Path, dane: bytes):
    with open(sciezka, "wb") as f:
        f.write(dane)


def weryfikuj(klucz_publiczny, dane: bytes, podpis: bytes) -> bool:
    try:
        klucz_publiczny.verify(podpis, dane, PSS, HASH)
        return True
    except InvalidSignature:
        return False


def czesc1():
    print("-- 1. Weryfikacja dokumentów kluczem klucz_podpisu.pem --")
    klucz = serialization.load_pem_public_key(czytaj(KLUCZ_PODPISU))
    for dok in sorted(DOKUMENTY.glob("*.txt")):
        sig = dok.with_name(dok.name + ".sig")
        try:
            ok = weryfikuj(klucz, czytaj(dok), czytaj(sig))
        except (OSError, ValueError) as ex:
            print(f"{dok.name}: BŁĄD ({ex})")
            continue
        print(f"{dok.name}: {'OK' if ok else 'BŁĄD'}")


def wczytaj_lub_utworz_klucz():
    if MOJ_PRYWATNY.exists():
        haslo = os.environ.get("LAB8_HASLO", "").encode() or None
        return serialization.load_pem_private_key(czytaj(MOJ_PRYWATNY), password=haslo)
    prywatny = rsa.generate_private_key(public_exponent=65537, key_size=3072)
    haslo = os.environ.get("LAB8_HASLO", "").encode()
    szyfr = (serialization.BestAvailableEncryption(haslo) if haslo
             else serialization.NoEncryption())
    zapisz(MOJ_PRYWATNY, prywatny.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, szyfr))
    zapisz(MOJ_PUBLICZNY, prywatny.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
    print(f"Wygenerowano RSA 3072: {MOJ_PUBLICZNY} (publiczny), {MOJ_PRYWATNY} (prywatny, poza repo)")
    return prywatny


def czesc2(login: str):
    print("\n-- 2. Własny podpis --")
    prywatny = wczytaj_lub_utworz_klucz()
    assert prywatny.key_size == 3072
    tresc = f"Laboratorium 8: {login}".encode("utf-8")
    zapisz(Path("podpis.txt"), tresc)
    podpis = prywatny.sign(tresc, PSS, HASH)
    zapisz(Path("podpis.txt.sig"), podpis)
    print(f"podpis.txt = {tresc!r}, podpis.txt.sig = {len(podpis)} B")


    publiczny = serialization.load_pem_public_key(czytaj(MOJ_PUBLICZNY))
    ok = weryfikuj(publiczny, czytaj(Path("podpis.txt")), czytaj(Path("podpis.txt.sig")))
    print(f"Weryfikacja podpis.txt (przed zmianą): {'OK' if ok else 'BŁĄD'}")
    return publiczny


def czesc3(publiczny):
    print("\n-- 3. Zmiana jednego bajtu w kopii --")
    kopia = bytearray(czytaj(Path("podpis.txt")))
    kopia[0] ^= 0x01
    zapisz(Path("podpis_zmieniony.txt"), bytes(kopia))
    ok = weryfikuj(publiczny, bytes(kopia), czytaj(Path("podpis.txt.sig")))
    print(f"Kopia: {bytes(kopia)!r}")
    print(f"Weryfikacja kopii (po zmianie): {'OK' if ok else 'BŁĄD'}")


def main():
    login = "nataliabpw"
    czesc1()
    publiczny = czesc2(login)
    czesc3(publiczny)


if __name__ == "__main__":
    main()
