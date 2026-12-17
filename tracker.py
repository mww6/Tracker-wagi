import tkinter as tk
from tkinter import messagebox
import json
import os
from datetime import date

# kolory - pastelowy fiolet / lawenda kawaii
KOLOR_TLO = "#dcc6f0"        # jasny pastelowy fiolet - tlo okna
KOLOR_TLO_PANEL = "#b89ee0"  # troche ciemniejszy fiolet - pola/panele
KOLOR_AKCENT = "#9a6fd6"     # mocniejszy fiolet - przycisk glowny
KOLOR_LINIA = "#7c4fc9"      # kolor linii na wykresie
KOLOR_TEKST = "white"

# plik w ktorym zapisujemy historie wpisow (obok skryptu)
FOLDER_SKRYPTU = os.path.dirname(os.path.abspath(__file__))
PLIK_DANYCH = os.path.join(FOLDER_SKRYPTU, "dane_wagi.json")


def wczytaj_dane():
    if not os.path.exists(PLIK_DANYCH):
        return []
    try:
        with open(PLIK_DANYCH, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def zapisz_dane(wpisy):
    with open(PLIK_DANYCH, "w", encoding="utf-8") as f:
        json.dump(wpisy, f, ensure_ascii=False, indent=2)


# lista wpisow trzymana w pamieci przez caly czas dzialania programu
wpisy = wczytaj_dane()
# sortujemy po dacie zeby zawsze byly w dobrej kolejnosci
wpisy.sort(key=lambda w: w["data"])


def dodaj_lub_zaktualizuj_wpis(dzis, nowa_waga):
    # jesli na dzisiaj juz jest wpis to go nadpisujemy, jesli nie ma to dodajemy nowy
    for wpis in wpisy:
        if wpis["data"] == dzis:
            wpis["waga"] = nowa_waga
            return
    wpisy.append({"data": dzis, "waga": nowa_waga})
    wpisy.sort(key=lambda w: w["data"])


def pokaz_glowny_widok():
    for widget in okno.winfo_children():
        widget.destroy()

    tk.Label(okno, text="🌙 ✨ 🦄 ✨ 🌙", font=("Segoe UI Emoji", 13),
             bg=KOLOR_TLO, fg=KOLOR_TEKST).pack(pady=(15, 0))

    tk.Label(okno, text="💜 Tracker Wagi 💜", font=("Arial", 20, "bold"),
             bg=KOLOR_TLO, fg=KOLOR_TEKST).pack(pady=(0, 2))

    tk.Label(okno, text="(｡•ᴗ•｡) ♡  śledź się z miłością  ♡", font=("Segoe UI Emoji", 11),
             bg=KOLOR_TLO, fg=KOLOR_TEKST).pack(pady=(0, 12))

    # ---- panel wpisywania wagi ----
    ramka_wpis = tk.Frame(okno, bg=KOLOR_TLO)
    ramka_wpis.pack(pady=5)

    tk.Label(ramka_wpis, text="🔮 Twoja dzisiejsza waga (kg):", font=("Arial", 11),
             bg=KOLOR_TLO, fg=KOLOR_TEKST).grid(row=0, column=0, padx=5, pady=6)

    pole_waga = tk.Entry(ramka_wpis, font=("Arial", 12), width=10, bg=KOLOR_TLO_PANEL,
                          fg="white", insertbackground="white", relief="flat", bd=5)
    pole_waga.grid(row=0, column=1, padx=5, pady=6)
    pole_waga.focus()

    lbl_komunikat = tk.Label(okno, text="", font=("Arial", 12, "bold"), wraplength=400,
                              bg=KOLOR_TLO, fg=KOLOR_TEKST, justify="center")
    lbl_komunikat.pack(pady=(8, 4))

    # ---- wykres na canvasie ----
    canvas = tk.Canvas(okno, width=420, height=180, bg=KOLOR_TLO_PANEL,
                        highlightthickness=0)
    canvas.pack(pady=10)

    def narysuj_wykres():
        canvas.delete("all")
        if len(wpisy) < 2:
            canvas.create_text(210, 90, text="🍇 Dodaj co najmniej 2 wpisy,\nżeby zobaczyć wykres 🍇",
                                fill="white", font=("Arial", 11), justify="center")
            return

        wagi = [w["waga"] for w in wpisy]
        min_waga = min(wagi)
        max_waga = max(wagi)
        # zeby wykres nie byl plaski jak wagi sa bardzo podobne
        if max_waga == min_waga:
            max_waga += 1
            min_waga -= 1

        margines = 25
        szerokosc = 420 - 2 * margines
        wysokosc = 180 - 2 * margines
        krok_x = szerokosc / (len(wagi) - 1)

        punkty = []
        for i, w in enumerate(wagi):
            x = margines + i * krok_x
            # odwracamy os y, bo w tkinterze 0 jest na gorze
            y = margines + wysokosc - ((w - min_waga) / (max_waga - min_waga)) * wysokosc
            punkty.append((x, y))

        # rysujemy linie laczaca punkty
        for i in range(len(punkty) - 1):
            canvas.create_line(*punkty[i], *punkty[i + 1], fill=KOLOR_LINIA, width=3)

        # rysujemy kropki na kazdym punkcie
        for x, y in punkty:
            canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill="white", outline=KOLOR_LINIA, width=2)

        # podpisujemy pierwsza i ostatnia wartosc
        canvas.create_text(punkty[0][0], punkty[0][1] - 14, text=f"{wagi[0]:.1f}",
                            fill="white", font=("Arial", 9, "bold"))
        canvas.create_text(punkty[-1][0], punkty[-1][1] - 14, text=f"{wagi[-1]:.1f}",
                            fill="white", font=("Arial", 9, "bold"))

    narysuj_wykres()

    # ---- historia wpisow (przewijana lista) ----
    tk.Label(okno, text="🐰 Historia pomiarów 🐰", font=("Arial", 11, "bold"),
             bg=KOLOR_TLO, fg=KOLOR_TEKST).pack(pady=(5, 2))

    ramka_lista = tk.Frame(okno, bg=KOLOR_TLO)
    ramka_lista.pack(pady=(0, 10))

    scrollbar = tk.Scrollbar(ramka_lista)
    scrollbar.pack(side="right", fill="y")

    lista = tk.Listbox(ramka_lista, width=40, height=6, font=("Arial", 10),
                        bg=KOLOR_TLO_PANEL, fg="white", relief="flat",
                        yscrollcommand=scrollbar.set, justify="center")
    lista.pack(side="left")
    scrollbar.config(command=lista.yview)

    def odswiez_liste():
        lista.delete(0, tk.END)
        # pokazujemy od najnowszych do najstarszych
        for wpis in reversed(wpisy):
            lista.insert(tk.END, f"  {wpis['data']}   —   {wpis['waga']:.1f} kg")

    odswiez_liste()

    def kliknij_zapisz():
        tekst = pole_waga.get().strip().replace(",", ".")

        if tekst == "":
            messagebox.showerror("Ups! 🥺", "Wpisz swoją wagę, zanim zapiszesz. 💜")
            return

        try:
            nowa_waga = float(tekst)
        except ValueError:
            messagebox.showerror("Ups! 🥺", "To nie wygląda na poprawną liczbę. 💜")
            return

        if nowa_waga <= 0 or nowa_waga > 400:
            messagebox.showerror("Ups! 🥺", "Podaj realistyczną wagę w kilogramach. 💜")
            return

        dzis = date.today().isoformat()

        # szukamy ostatniego wpisu SPRZED dzisiaj, zeby miec z czym porownac
        poprzednie = [w for w in wpisy if w["data"] < dzis]
        poprzednia_waga = poprzednie[-1]["waga"] if poprzednie else None

        dodaj_lub_zaktualizuj_wpis(dzis, nowa_waga)
        zapisz_dane(wpisy)

        if poprzednia_waga is None:
            komunikat = "🌙 Zapisano pierwszy pomiar! Witaj w Twojej podróży ✨"
        else:
            roznica = nowa_waga - poprzednia_waga
            if roznica < 0:
                komunikat = f"🎉💜 Waga spadła o {abs(roznica):.1f} kg! Świetna robota, tak trzymaj! 🦄✨"
            elif roznica > 0:
                komunikat = f"🌸 Waga wzrosła o {roznica:.1f} kg. To normalne wahania — bądź dla siebie miła 💜🤍"
            else:
                komunikat = "🔮 Waga taka sama jak ostatnio — stabilnie! ✨"

        lbl_komunikat.config(text=komunikat)
        pole_waga.delete(0, tk.END)
        narysuj_wykres()
        odswiez_liste()

    tk.Button(okno, text="💜 Zapisz wagę 💜", font=("Arial", 12, "bold"),
              command=kliknij_zapisz, bg=KOLOR_AKCENT, fg="white",
              relief="flat", pady=6, width=18).pack(pady=(0, 12))

    tk.Label(okno, text="(๑>ᴗ<๑)  jesteś silna, tak trzymaj  (๑>ᴗ<๑)", font=("Segoe UI Emoji", 10),
             bg=KOLOR_TLO, fg=KOLOR_TEKST).pack(pady=(0, 15))


okno = tk.Tk()
okno.title("💜 Tracker Wagi 💜")
okno.geometry("480x680")
okno.resizable(False, False)
okno.configure(bg=KOLOR_TLO)

pokaz_glowny_widok()

okno.mainloop()
