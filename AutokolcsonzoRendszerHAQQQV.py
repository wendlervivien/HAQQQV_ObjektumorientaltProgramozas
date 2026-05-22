from abc import ABC, abstractmethod
from datetime import datetime, date, timedelta

#Absztrakt osztály
class Auto(ABC):
    def __init__(self, rendszam: str, tipus: str, berleti_dij: int):
        self.__rendszam = rendszam
        self.__tipus = tipus
        self.__berleti_dij = berleti_dij

    #Getters (non-public attribútumokhoz)
    @property
    def rendszam(self):
        return self.__rendszam

    @property
    def tipus(self):
        return self.__tipus

    @property
    def berleti_dij(self):
        return self.__berleti_dij

    #Absztrakt metódus, ami kikényszeríti, hogy a leszármazottak megvalósítsák
    @abstractmethod
    def info(self):
        pass


#Leszármazott osztályok
class Szemelyauto(Auto):
    def __init__(self, rendszam: str, tipus: str, berleti_dij: int, utasok_szama: int):
        super().__init__(rendszam, tipus, berleti_dij)
        self.__utasok_szama = utasok_szama

    @property
    def utasok_szama(self):
        return self.__utasok_szama

    def info(self):
        return f"Személyautó | Rendszám: {self.rendszam} | Típus: {self.tipus} | Férőhely: {self.utasok_szama} fő | Díj: {self.berleti_dij} Ft/nap"


class Teherauto(Auto):
    def __init__(self, rendszam: str, tipus: str, berleti_dij: int, teherbiras_kg: int):
        super().__init__(rendszam, tipus, berleti_dij)
        self.__teherbiras_kg = teherbiras_kg

    @property
    def teherbiras_kg(self):
        return self.__teherbiras_kg

    def info(self):
        return f"Teherautó   | Rendszám: {self.rendszam} | Típus: {self.tipus} | Teherbírás: {self.teherbiras_kg} kg | Díj: {self.berleti_dij} Ft/nap"


#Bérlés osztály
class Berles:
    def __init__(self, auto: Auto, datum: date):
        self.__auto = auto
        self.__datum = datum

    @property
    def auto(self):
        return self.__auto

    @property
    def datum(self):
        return self.__datum


#Kölcsönző osztály
class Autokolcsonzo:
    def __init__(self, nev: str):
        self.__nev = nev
        self.__autok = []
        self.__berlesek = []

    @property
    def nev(self):
        return self.__nev

    def auto_hozzadas(self, auto: Auto):
        self.__autok.append(auto)

    def get_autok(self):
        return self.__autok

    def _auto_kereses(self, rendszam: str):
        """Belső segédmetódus egy autó megkeresésére rendszám alapján."""
        for auto in self.__autok:
            if auto.rendszam.upper() == rendszam.upper():
                return auto
        return None

    def berles(self, rendszam: str, datum: date):
        auto = self._auto_kereses(rendszam)
        if not auto:
            raise ValueError("Hiba: Nincs ilyen rendszámú autó a rendszerben.")
        
        if datum < date.today():
            raise ValueError("Hiba: A bérlés dátuma nem lehet a múltban.")
        
        for b in self.__berlesek:
            if b.auto.rendszam.upper() == rendszam.upper() and b.datum == datum:
                raise ValueError("Hiba: Az autó ezen a napon már ki van bérelve.")
        
        uj_berles = Berles(auto, datum)
        self.__berlesek.append(uj_berles)
        return auto.berleti_dij

    def lemondas(self, rendszam: str, datum: date):
        for b in self.__berlesek:
            if b.auto.rendszam.upper() == rendszam.upper() and b.datum == datum:
                self.__berlesek.remove(b)
                return True
        raise ValueError("Hiba: Nem található ilyen bérlés a megadott adatokkal.")

    def list_berlesek(self):
        if not self.__berlesek:
            print("Jelenleg nincsenek aktív bérlések.")
            return
        
        #Dátum szerinti rendezés a szebb megjelenítésért
        rendezett_berlesek = sorted(self.__berlesek, key=lambda x: x.datum)
        for b in rendezett_berlesek:
            print(f"Dátum: {b.datum.strftime('%Y-%m-%d')} | Autó: {b.auto.rendszam} ({b.auto.tipus}) | Ár: {b.auto.berleti_dij} Ft")


#Főprogram és Felhasználói interfész
def main():
    # Rendszer előkészítése és adatok betöltése
    kolcsonzo = Autokolcsonzo("Király Autókölcsönző")
    
    #autó hozzáadása
    a1 = Szemelyauto("ABC-123", "Ford Focus", 15000, 5)
    a2 = Szemelyauto("XYZ-987", "Opel Astra", 14000, 5)
    t1 = Teherauto("TEH-001", "Mercedes Sprinter", 25000, 3500)
    
    kolcsonzo.auto_hozzadas(a1)
    kolcsonzo.auto_hozzadas(a2)
    kolcsonzo.auto_hozzadas(t1)
    
    #bérlés hozzáadása (dinamikusan a jövőbe, hogy mindig érvényes maradjon a tesztadat)
    ma = date.today()
    kolcsonzo.berles("ABC-123", ma + timedelta(days=1))
    kolcsonzo.berles("ABC-123", ma + timedelta(days=2))
    kolcsonzo.berles("XYZ-987", ma + timedelta(days=5))
    kolcsonzo.berles("TEH-001", ma + timedelta(days=10))

    #Felhasználói interfész (konzolos menü)
    while True:
        print(f"\n--- {kolcsonzo.nev} Rendszere ---")
        print("1. Autó bérlése")
        print("2. Bérlés lemondása")
        print("3. Bérlések listázása")
        print("4. Kilépés")
        valasztas = input("Válassz egy menüpontot (1-4): ")

        if valasztas == "1":
            print("\nElérhető autók:")
            for a in kolcsonzo.get_autok():
                print(a.info())
            
            rendszam = input("\nAdd meg a bérelni kívánt autó rendszámát: ")
            datum_str = input("Add meg a bérlés dátumát (ÉÉÉÉ-HH-NN formátumban): ")
            try:
                datum = datetime.strptime(datum_str, "%Y-%m-%d").date()
                ar = kolcsonzo.berles(rendszam, datum)
                print(f"\nSikeres bérlés! A fizetendő összeg: {ar} Ft.")
            except ValueError as e:
                # Hibakezelés (rossz formátum vagy üzleti logikai hiba)
                if "time data" in str(e):
                    print("Hiba: Rossz dátumformátum! Használd a kötőjeles ÉÉÉÉ-HH-NN formátumot.")
                else:
                    print(e)

        elif valasztas == "2":
            rendszam = input("Add meg a lemondani kívánt autó rendszámát: ")
            datum_str = input("Add meg a lemondandó bérlés dátumát (ÉÉÉÉ-HH-NN): ")
            try:
                datum = datetime.strptime(datum_str, "%Y-%m-%d").date()
                if kolcsonzo.lemondas(rendszam, datum):
                    print("\nSikeresen lemondtad a bérlést.")
            except ValueError as e:
                if "time data" in str(e):
                    print("Hiba: Rossz dátumformátum!")
                else:
                    print(e)

        elif valasztas == "3":
            print("\n--- Aktuális Bérlések ---")
            kolcsonzo.list_berlesek()

        elif valasztas == "4":
            print("Kilépés a programból...")
            break
        else:
            print("Érvénytelen választás, kérlek 1 és 4 közötti számot adj meg!")

#Ez biztosítja hogy csak közvetlen futtatás esetén induljon el a menü
if __name__ == "__main__":
    main()