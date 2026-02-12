import json
from IPython.display import display, Markdown
import ipywidgets as widgets

file_path = "/content/data.json.txt"

list_of_buku = [
    "Petualangan di Negeri Awan",
    "Rahasia Hutan Terlarang",
    "Legenda Danau Biru",
    "Jejak Sang Penjelajah",
    "Misteri Rumah Tua"
]

display(Markdown("## 📚 Selamat datang ke perpustakaan"))
display(Markdown("### Buku yang tersedia:"))
for buku in list_of_buku:
    display(Markdown(f"- {buku}"))

nama_input = widgets.Text(description="Nama:")
judul_input = widgets.Text(description="Judul Buku:")

simpan_btn = widgets.Button(description="Simpan Data", button_style="success")
tampil_btn = widgets.Button(description="Tampilkan Data", button_style="info")

output = widgets.Output()

def simpan_data(b):
    with output:
        output.clear_output()
        nama = nama_input.value
        judul = judul_input.value

        if not nama or not judul:
            print("❌ Nama dan judul buku harus diisi")
            return

        if judul not in list_of_buku:
            print("❌ Buku tidak ditemukan dalam daftar")
            return

        data = {
            "nama_peminjam": nama,
            "judul_buku": judul
        }

        with open(file_path, "w") as f:
            json.dump(data, f, indent=4)

        print("✅ Data berhasil disimpan!")

def tampilkan_data(b):
    with output:
        output.clear_output()
        try:
            with open(file_path, "r") as f:
                data = json.load(f)

            print("📄 DATA TERSIMPAN")
            print("Nama Peminjam :", data["nama_peminjam"])
            print("Judul Buku    :", data["judul_buku"])
        except FileNotFoundError:
            print("❌ File data belum ada")

simpan_btn.on_click(simpan_data)
tampil_btn.on_click(tampilkan_data)

display(nama_input, judul_input)
display(simpan_btn, tampil_btn)
display(output)