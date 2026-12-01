import tkinter as tk

class Soal:

    def __init__(self, nomor, kategori, pertanyaan, jawaban, baris, kolom, arah):
        self.nomor = nomor
        self.kategori = kategori
        self.pertanyaan = pertanyaan
        self.jawaban = jawaban
        self.baris = baris      
        self.kolom = kolom    
        self.arah = arah      

    def posisi(self):
        daftar = []
        for k in range(len(self.jawaban)):
            if self.arah == "menurun":
                daftar.append((self.baris + k, self.kolom))
            else:
                daftar.append((self.baris, self.kolom + k))
        return daftar

    def teks_petunjuk(self):
        return (str(self.nomor) + ". [" + self.kategori + "] " + self.pertanyaan
                + " (" + str(len(self.jawaban)) + " huruf)")

class TTSApp:
    WARNA_BENAR = "#a5d6a7"
    WARNA_SALAH = "#ef9a9a"
    WARNA_HINT = "#ffe082"
    WARNA_KOSONG = "white"

    def __init__(self, root, daftar_soal):
        self.root = root
        self.daftar_soal = daftar_soal
        self.kunci = {}     
        self.nomor = {}      
        self.entri = {}    
        self.teks = {}        
        self.terakhir = None 
        self.skor = 0
        self.siapkan_data()
        self.buat_tampilan()

    def siapkan_data(self):
        for soal in self.daftar_soal:
            self.nomor[(soal.baris, soal.kolom)] = soal.nomor
            for k, kotak in enumerate(soal.posisi()):
                self.kunci[kotak] = soal.jawaban[k]

    def buat_tampilan(self):
        self.root.title("Teka-Teki Silang Sederhana")
        self.root.geometry("700x680")
        self.root.configure(bg="#f5f5f5")

        tk.Label(self.root, text="TEKA-TEKI SILANG", font=("Arial", 18, "bold"),
                 bg="#f5f5f5").pack(pady=(10, 0))
        self.label_skor = tk.Label(self.root, text="Skor: 0 / 100",
                                   font=("Arial", 12), bg="#f5f5f5")
        self.label_skor.pack()

        self.buat_papan()
        self.buat_petunjuk()
        self.buat_tombol()

        self.label_status = tk.Label(
            self.root, text="Isi huruf di kotak, lalu tekan Cek Jawaban.",
            font=("Arial", 10), bg="#f5f5f5")
        self.label_status.pack(pady=4)

    def buat_papan(self):
        papan = tk.Frame(self.root, bg="#f5f5f5")
        papan.pack(pady=10)
        for (r, c) in self.kunci:
            bingkai = tk.Frame(papan, width=46, height=46)
            bingkai.grid(row=r, column=c, padx=1, pady=1)
            bingkai.pack_propagate(False)

            sv = tk.StringVar()
            sv.trace_add("write", lambda *a, s=sv: self.perbaiki(s))
            e = tk.Entry(bingkai, textvariable=sv, justify="center",
                         font=("Arial", 16, "bold"), bd=1, relief="solid",
                         bg=self.WARNA_KOSONG)
            e.pack(fill="both", expand=True)
            e.bind("<FocusIn>", lambda ev, k=(r, c): self.fokus(k))

            if (r, c) in self.nomor:   
                tk.Label(bingkai, text=str(self.nomor[(r, c)]),
                         font=("Arial", 7), bg="white").place(x=1, y=0)

            self.entri[(r, c)] = e
            self.teks[(r, c)] = sv

    def buat_petunjuk(self):
        petunjuk = tk.Frame(self.root, bg="#f5f5f5")
        petunjuk.pack(fill="x", padx=20)

        for judul in ("menurun", "mendatar"):
            isi = judul.upper() + "\n"
            for soal in self.daftar_soal:
                if soal.arah == judul:
                    isi += soal.teks_petunjuk() + "\n"
            tk.Label(petunjuk, text=isi, font=("Arial", 10), bg="#f5f5f5",
                     justify="left", anchor="w").pack(fill="x", pady=2)

    def buat_tombol(self):
        baris = tk.Frame(self.root, bg="#f5f5f5")
        baris.pack(pady=8)
        tk.Button(baris, text="Cek Jawaban", width=14,
                  command=self.cek).pack(side="left", padx=4)
        tk.Button(baris, text="Hint", width=10,
                  command=self.hint).pack(side="left", padx=4)
        tk.Button(baris, text="Reset", width=10,
                  command=self.reset).pack(side="left", padx=4)

    def perbaiki(self, sv):
        t = sv.get()
        baru = t[-1:].upper()
        if not baru.isalpha():
            baru = ""
        if t != baru:
            sv.set(baru)

    def fokus(self, kotak):
        self.terakhir = kotak

    def cek(self):
        for kotak, huruf in self.kunci.items():
            isi = self.teks[kotak].get()
            if isi == "":
                warna = self.WARNA_KOSONG
            elif isi == huruf:
                warna = self.WARNA_BENAR
            else:
                warna = self.WARNA_SALAH
            self.entri[kotak].config(bg=warna)

        self.skor = 0
        for soal in self.daftar_soal:
            benar = True
            for k, kotak in enumerate(soal.posisi()):
                if self.teks[kotak].get() != soal.jawaban[k]:
                    benar = False
            if benar:
                self.skor += 20

        self.label_skor.config(text="Skor: " + str(self.skor) + " / 100")
        if self.skor == 100:
            self.label_status.config(text="SELESAI! Semua jawaban benar!",
                                     fg="blue", font=("Arial", 12, "bold"))
        else:
            self.label_status.config(
                text="Kata yang benar: " + str(self.skor // 20) + " dari 5",
                fg="black", font=("Arial", 10))

    def hint(self):
        if self.terakhir is None:
            self.label_status.config(text="Klik dulu kotak yang mau dibantu.",
                                     fg="red", font=("Arial", 10))
            return
        self.teks[self.terakhir].set(self.kunci[self.terakhir])
        self.entri[self.terakhir].config(bg=self.WARNA_HINT)

    def reset(self):
        self.skor = 0
        for kotak in self.kunci:
            self.teks[kotak].set("")
            self.entri[kotak].config(bg=self.WARNA_KOSONG)
        self.label_skor.config(text="Skor: 0 / 100")
        self.label_status.config(text="Papan sudah dikosongkan.", fg="black",
                                 font=("Arial", 10))

if __name__ == "__main__":
    daftar_soal = [
        Soal(1, "Anime", "Tokoh utama One Piece yang bertopi jerami", "LUFFY", 0, 3, "menurun"),
        Soal(2, "Bahasa Inggris", "Bahasa Inggris dari 'buku'", "BOOK", 0, 5, "menurun"),
        Soal(3, "Anime", "Ninja berambut pirang dari desa Konoha", "NARUTO", 1, 0, "mendatar"),
        Soal(4, "Pengetahuan Umum", "Benua terbesar di dunia", "ASIA", 1, 1, "menurun"),
        Soal(5, "Bahasa Indonesia", "Lawan kata dari 'besar'", "KECIL", 3, 5, "mendatar"),
        Soal(6, "Pengetahuan Umum", "Negara di timur tengah", "OMAN", 3, 9, "menurun"),
        Soal(7, "Bahasa Indonesia", "Arti Kata need", "BUTUH", 0, 5, "mendatar"),
        Soal(8, "Bahasa Indonesia", "Arti kata name", "NAMA", 4, 7, "mendatar"),
        Soal(9, "Pengetahuan Umum", "Baris di sholat", "SAF", 2, 1, "mendatar"),
        Soal(10, "Bahasa Inggris", "Bahasa Inggris dari apa aja", "ANY", 4, 1, "mendatar")
    from Nucleon.Runner import *
    ]

    jendela = tk.Tk()
    TTSApp(jendela, daftar_soal)
    jendela.mainloop()