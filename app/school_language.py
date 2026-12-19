"""Materi Bahasa Indonesia SD kelas 1-3. Judul unit mengikuti bab buku; soal dan bacaannya disusun untuk aplikasi ini.

Satu baris satu soal: pertanyaan|jawaban benar|pengecoh|pengecoh. Tambah soal cukup dengan menambah baris.
"""

from .school_types import Skill, Unit, bank

GRADE_1 = [
    Unit("Bunyi Apa?", "mengenali bunyi dan huruf", "Setiap kata dimulai dengan bunyi. Kata “bola” dimulai dengan bunyi b.", "Tebak huruf awal nama benda di rumah.", [
        Skill("Huruf awal", bank("""
            Huruf awal kata “bola” adalah …|b|d|p
            Huruf awal kata “meja” adalah …|m|n|w
            Huruf awal kata “sapi” adalah …|s|z|c
            Huruf awal kata “ikan” adalah …|i|e|a
            Huruf awal kata “topi” adalah …|t|d|f
            Huruf awal kata “ular” adalah …|u|o|a
            Huruf awal kata “rusa” adalah …|r|l|n
            """)),
        Skill("Bunyi di sekitar", bank("""
            Hewan yang berbunyi “meong” adalah …|kucing|ayam|sapi
            Hewan yang berbunyi “kukuruyuk” adalah …|ayam jago|bebek|kambing
            Hewan yang berbunyi “kwek kwek” adalah …|bebek|kucing|ikan
            Hewan yang berbunyi “mbek” adalah …|kambing|burung|ayam
            Huruf akhir kata “bebek” adalah …|k|b|e
            Huruf akhir kata “ayam” adalah …|m|a|y
            """)),
    ]),
    Unit("Ayo, Bermain!", "merangkai suku kata", "Suku kata digabung menjadi kata. “bo” dan “la” dibaca “bola”.", "Tulis suku kata di kertas, lalu susun menjadi kata.", [
        Skill("Menggabungkan suku kata", bank("""
            bo + la dibaca …|bola|balo|lobo
            ma + in dibaca …|main|mani|imam
            ta + li dibaca …|tali|lita|tila
            ku + da dibaca …|kuda|daku|kado
            la + ri dibaca …|lari|rila|lira
            da + du dibaca …|dadu|duda|dada
            la + yang dibaca …|layang|yang|layar
            """)),
        Skill("Melengkapi kata", bank("""
            Lengkapi: bo-… (benda bulat untuk ditendang)|la|ka|ti
            Lengkapi: se-pe-… (kendaraan beroda dua)|da|ma|ku
            Lengkapi: bo-ne-… (mainan seperti orang)|ka|la|si
            Lengkapi: ke-le-… (bola kaca kecil)|reng|rang|rung
            Lengkapi: ta-… (dipakai bermain lompat)|li|bu|mu
            Kata “bermain” terdiri dari … suku kata|3|2|4
            """)),
    ]),
    Unit("Awas Kuman!", "memahami pesan kebersihan dan kata peringatan", "Kuman sangat kecil dan bisa membuat sakit. Kata “awas”, “jangan”, dan “hati-hati” mengingatkan kita supaya sehat dan selamat.", "Cuci tangan bersama sambil menyebut kapan saja tangan harus dicuci.", [
        Skill("Menjaga diri dari kuman", bank("""
            Sebelum makan, kita harus …|mencuci tangan|bermain tanah|tidur
            Makhluk sangat kecil yang bisa membuat sakit adalah …|kuman|kucing|kupu-kupu
            Saat bersin, kita menutup mulut dan …|hidung|mata|telinga
            Makanan yang dihinggapi lalat itu …|kotor|bersih|sehat
            Suku kata awal kata “kuman” adalah …|ku|ka|ki
            Suku kata awal kata “kotor” adalah …|ko|ke|ku
            Untuk mencuci tangan, kita memakai air dan …|sabun|pasir|minyak
            """)),
        Skill("Kata peringatan", bank("""
            Kata untuk memperingatkan bahaya adalah …|Awas!|Hore!|Terima kasih!
            “Hati-hati, lantai licin!” artinya kita harus …|berjalan pelan|berlari|melompat
            “Jangan sentuh, panas!” artinya benda itu …|tidak boleh dipegang|boleh dimakan|boleh dimainkan
            “Awas, ada lubang!” artinya kita harus …|menghindari lubang|masuk ke lubang|menutup mata
            “Dilarang masuk” artinya kita …|tidak boleh masuk|harus masuk|boleh berlari masuk
            “Awas, anjing galak!” artinya kita harus …|menjauh|mengganggu anjing|menarik ekornya
            """)),
        Skill("Sikap aman", bank("""
            Sebelum menyeberang jalan, kita harus …|melihat kanan dan kiri|langsung berlari|menutup telinga
            Lampu lalu lintas merah berarti …|berhenti|jalan|berlari
            Lampu lalu lintas hijau berarti …|jalan|berhenti|duduk
            Benda tajam yang berbahaya adalah …|pisau|bantal|bola
            Kalau melihat kabel putus, kita harus …|memberi tahu orang dewasa|memegangnya|menariknya
            Saat naik sepeda motor, kita memakai …|helm|topi kertas|payung
            """)),
    ]),
    Unit("Aku Bisa!", "menceritakan kemampuan diri", "Ceritakan yang kamu bisa dengan kata “aku bisa”. Contoh: Aku bisa memakai sepatu sendiri.", "Minta anak menceritakan satu hal baru yang ia bisa hari ini.", [
        Skill("Kalimat kemampuan", bank("""
            Kalimat yang menceritakan kemampuan adalah …|Aku bisa mengikat tali sepatu.|Sepatu itu merah.|Ini rumah Budi.
            “Aku bisa … gigi sendiri.”|menyikat|memakan|menendang
            “Aku bisa … sepeda.”|menaiki|meminum|membaca
            “Aku bisa … gambar rumah.”|membuat|memakan|memakai
            Lawan kata “bisa” adalah …|tidak bisa|sangat bisa|selalu bisa
            “Aku bisa … tempat tidur.”|merapikan|meminum|menyanyi
            """)),
        Skill("Memahami cerita diri", bank("""
            Siapa yang bisa berenang?|Lala|Tio|Ibu
            Apa yang bisa dilakukan Tio?|bernyanyi|berenang|memasak
            Siapa yang mengajari Lala?|Ayah|Tio|Bu Guru
            Di mana Tio bernyanyi?|di sekolah|di pasar|di kolam
            Bagaimana perasaan Lala?|senang|marah|takut
            Siapa teman Lala?|Tio|Ayah|Ibu
            """, "Lala bisa berenang. Ayah yang mengajari Lala. Lala senang. Tio, teman Lala, bisa bernyanyi. Ia bernyanyi di sekolah.")),
    ]),
    Unit("Teman Baru", "memperkenalkan diri dan teman", "Saat berkenalan, sebutkan namamu dan tanyakan nama temanmu dengan ramah.", "Latihan berkenalan dengan boneka.", [
        Skill("Memperkenalkan diri", bank("""
            Kalimat untuk memperkenalkan diri adalah …|Halo, namaku Sinta.|Selamat tidur.|Pergi sana!
            Untuk menanyakan nama, kita berkata …|Siapa namamu?|Berapa harganya?|Di mana pasar?
            Untuk menanyakan tempat tinggal, kita berkata …|Di mana rumahmu?|Siapa namamu?|Kapan makan?
            Saat bertemu di pagi hari kita mengucapkan …|Selamat pagi|Selamat malam|Selamat tidur
            Setelah berkenalan kita berkata …|Senang bertemu denganmu|Aku tidak mau|Jangan bicara
            “Umurku enam tahun” menceritakan …|umur|nama|alamat
            """)),
        Skill("Mengenal teman dari cerita", bank("""
            Siapa nama anak baru itu?|Made|Sari|Bima
            Made berasal dari …|Bali|Jakarta|Papua
            Apa kesukaan Made?|menggambar|berenang|memasak
            Siapa yang menyapa Made?|Sari|Ibu|Kakak
            Mereka bermain apa?|petak umpet|sepak bola|layang-layang
            Sikap Sari kepada Made adalah …|ramah|galak|malas
            """, "Ada anak baru di kelas. Namanya Made. Ia berasal dari Bali dan suka menggambar. Sari tersenyum dan menyapa Made. Mereka bermain petak umpet.")),
    ]),
    Unit("Temanku Berbeda", "menyebut persamaan dan perbedaan", "Persamaan berarti hal yang sama. Perbedaan berarti hal yang tidak sama.", "Bandingkan dua mainan: apa yang sama, apa yang berbeda?", [
        Skill("Persamaan dan perbedaan", bank("""
            Persamaan kucing dan anjing adalah …|sama-sama berkaki empat|sama-sama bisa terbang|sama-sama hidup di air
            Perbedaan ikan dan burung adalah …|ikan berenang, burung terbang|keduanya terbang|keduanya berenang
            Persamaan apel dan jeruk adalah …|sama-sama buah|sama-sama sayur|sama-sama minuman
            Persamaan buku dan majalah adalah …|sama-sama dibaca|sama-sama dimakan|sama-sama diminum
            Perbedaan siang dan malam adalah …|siang terang, malam gelap|keduanya gelap|keduanya terang
            Persamaan sepeda dan mobil adalah …|sama-sama beroda|sama-sama bersayap|sama-sama berkaki
            """)),
        Skill("Lawan kata dan sikap", bank("""
            Lawan kata “tinggi” adalah …|pendek|besar|panjang
            Lawan kata “lurus” untuk rambut adalah …|keriting|hitam|tebal
            Lawan kata “besar” adalah …|kecil|luas|berat
            Kalau teman berbeda dengan kita, sebaiknya kita …|menghargainya|mengejeknya|menjauhinya
            Teman kita berbicara dengan logat lain. Kita sebaiknya …|mendengarkan dengan sopan|menertawakan|menirukan untuk mengejek
            Lawan kata “sama” adalah …|berbeda|serupa|mirip
            """)),
    ]),
    Unit("Aku Ingin", "menyampaikan keinginan", "Sampaikan keinginan dengan sopan. Gunakan kata “tolong”, “bolehkah”, dan “terima kasih”.", "Biasakan anak memakai kata “tolong” dan “terima kasih”.", [
        Skill("Meminta dengan sopan", bank("""
            Kalimat meminta yang sopan adalah …|Tolong ambilkan buku itu.|Ambil buku itu sekarang!|Cepat, buku!
            Kata ajaib saat meminta bantuan adalah …|tolong|awas|hore
            Setelah dibantu, kita mengucapkan …|terima kasih|selamat pagi|sampai jumpa
            “… aku meminjam pensilmu?”|Bolehkah|Awas|Mengapa
            Kalau permintaan ditolak, sebaiknya kita …|menerima dengan baik|menangis keras|memukul
            Saat berbuat salah kita mengucapkan …|maaf|hore|selamat
            """)),
        Skill("Mengungkapkan keinginan", bank("""
            Kalimat yang menyatakan keinginan adalah …|Aku ingin minum susu.|Susu itu putih.|Gelas ada di meja.
            “Aku haus. Aku ingin …”|minum|tidur|mandi
            “Aku mengantuk. Aku ingin …”|tidur|berlari|makan
            “Aku lapar. Aku ingin …”|makan|membaca|menyapu
            “Aku kedinginan. Aku ingin memakai …”|jaket|topi kertas|kacamata
            “Aku ingin menjadi dokter” menceritakan …|cita-cita|makanan|permainan
            """)),
    ]),
    Unit("Di Sekitar Rumah", "menulis kalimat sederhana", "Kalimat dimulai dengan huruf besar dan diakhiri tanda titik. Contoh: Ibu menyapu halaman.", "Minta anak menulis satu kalimat tentang rumah setiap hari.", [
        Skill("Menyusun kalimat", bank("""
            Susun: menyapu – Ibu – halaman|Ibu menyapu halaman.|Halaman menyapu Ibu.|Menyapu halaman Ibu.
            Susun: makan – Adik – roti|Adik makan roti.|Roti makan Adik.|Makan roti Adik.
            Susun: bunga – Ayah – menyiram|Ayah menyiram bunga.|Bunga menyiram Ayah.|Menyiram Ayah bunga.
            Susun: buku – Kakak – membaca|Kakak membaca buku.|Buku membaca Kakak.|Membaca Kakak buku.
            Susun: ikan – Kucing – makan|Kucing makan ikan.|Ikan makan kucing.|Makan kucing ikan.
            Susun: mencuci – Nenek – piring|Nenek mencuci piring.|Piring mencuci Nenek.|Mencuci Nenek piring.
            """)),
        Skill("Huruf besar dan titik", bank("""
            Penulisan kalimat yang benar adalah …|Ibu pergi ke pasar.|ibu pergi ke pasar|ibu pergi ke Pasar.
            Huruf pertama dalam kalimat harus …|huruf besar|huruf kecil|angka
            Kalimat berita diakhiri tanda …|titik|tanya|koma
            Kalimat tanya diakhiri tanda …|tanya|titik|koma
            Penulisan nama orang yang benar adalah …|Dina|dina|diNa
            Penulisan kalimat yang benar adalah …|Rumahku bersih.|rumahku bersih.|Rumahku bersih
            """)),
    ]),
]

GRADE_2 = [
    Unit("Mengenal Perasaan", "menamai dan menceritakan perasaan", "Perasaan punya nama: senang, sedih, marah, takut, malu, dan bangga.", "Tanyakan “Bagaimana perasaanmu hari ini?” sebelum tidur.", [
        Skill("Nama perasaan", bank("""
            Saat mendapat hadiah, kita merasa …|senang|sedih|takut
            Saat mainan kesayangan hilang, kita merasa …|sedih|bangga|senang
            Saat mendengar petir keras, banyak anak merasa …|takut|bangga|lapar
            Saat berhasil juara lomba, kita merasa …|bangga|sedih|malu
            Saat mainan direbut, kita bisa merasa …|marah|senang|mengantuk
            Lawan kata “gembira” adalah …|sedih|riang|ceria
            """)),
        Skill("Memahami cerita perasaan", bank("""
            Mengapa Rani sedih?|kucingnya hilang|kehujanan|tidak punya uang
            Siapa yang membantu Rani?|Dodi|Ibu Guru|Nenek
            Di mana kucing itu ditemukan?|di bawah kursi|di atas pohon|di dapur
            Bagaimana perasaan Rani pada akhir cerita?|lega dan senang|marah|takut
            Apa yang dikatakan Rani kepada Dodi?|terima kasih|maaf|selamat tinggal
            Apa nama kucing Rani?|Putih|Manis|Belang
            """, "Rani menangis. Putih, kucingnya, hilang sejak pagi. Dodi datang membantu mencari. Mereka melihat ke kolong satu per satu. Ternyata Putih tidur di bawah kursi! Rani tersenyum lega. “Terima kasih, Dodi,” katanya.")),
    ]),
    Unit("Menjaga Kesehatan", "memahami petunjuk hidup sehat", "Petunjuk memberi tahu apa yang dilakukan secara berurutan: pertama, lalu, terakhir.", "Baca petunjuk di botol sabun bersama anak.", [
        Skill("Kebiasaan sehat", bank("""
            Sebelum makan kita harus …|mencuci tangan|tidur|berlari
            Menyikat gigi sebaiknya dilakukan …|setelah makan pagi dan sebelum tidur|seminggu sekali|saat sakit saja
            Makanan yang menyehatkan adalah …|sayur dan buah|permen|minuman bersoda
            Supaya tubuh segar, kita perlu …|berolahraga|begadang|jarang mandi
            Sampah sebaiknya dibuang …|di tempat sampah|di sungai|di jalan
            Saat batuk, kita menutup mulut dengan …|lengan bagian dalam|buku teman|makanan
            """)),
        Skill("Membaca petunjuk", bank("""
            Apa langkah pertama?|membasahi tangan|memakai sabun|mengeringkan tangan
            Apa yang dilakukan setelah memakai sabun?|menggosok tangan|makan|mematikan lampu
            Berapa lama tangan digosok?|20 detik|1 jam|2 detik
            Apa langkah terakhir?|mengeringkan tangan|memakai sabun|membasahi tangan
            Petunjuk itu menjelaskan cara …|mencuci tangan|memasak|menyikat gigi
            Tangan dibilas dengan …|air bersih|sabun lagi|handuk
            """, "Cara mencuci tangan: 1. Basahi tangan dengan air. 2. Pakai sabun. 3. Gosok tangan selama 20 detik. 4. Bilas dengan air bersih. 5. Keringkan dengan handuk.")),
    ]),
    Unit("Berhati-hati di Mana Saja", "memahami tanda dan peringatan", "Tanda memberi pesan lewat gambar atau tulisan singkat. Baca dan patuhi supaya aman.", "Foto tanda di jalan, lalu bahas artinya.", [
        Skill("Arti tanda", bank("""
            Tanda “Dilarang Parkir” artinya …|kendaraan tidak boleh diparkir di situ|harus parkir di situ|tempat bermain
            Tanda gambar rokok dicoret artinya …|dilarang merokok|tempat merokok|jual rokok
            Tulisan “Awas Listrik” mengingatkan bahaya …|tersengat|tenggelam|kelaparan
            Garis putih zebra di jalan adalah tempat …|menyeberang|bermain|berjualan
            Tulisan “Jalur Evakuasi” menunjukkan …|jalan keluar saat bahaya|arah kantin|tempat parkir
            Tulisan “Lantai Basah” berarti kita harus …|berjalan hati-hati|berlari|duduk di lantai
            """)),
        Skill("Memilih tindakan aman", bank("""
            Di kolam renang, anak sebaiknya …|ditemani orang dewasa|berenang sendiri di tempat dalam|mendorong teman
            Kalau mencium bau gas, kita harus …|memberi tahu orang dewasa|menyalakan api|menutup jendela
            Saat di dalam mobil, kita memakai …|sabuk pengaman|selimut|kacamata renang
            Saat ada orang asing mengajak pergi, kita …|menolak dan mencari orang tua|ikut saja|memberi alamat rumah
            Saat gempa di dalam kelas, kita …|berlindung di bawah meja|berdiri dekat kaca|naik ke lemari
            Saat hujan petir, sebaiknya kita …|masuk ke dalam rumah|berteduh di bawah pohon|bermain di lapangan
            """)),
    ]),
    Unit("Keluargaku Unik", "mendeskripsikan anggota keluarga", "Mendeskripsikan berarti menceritakan ciri-cirinya: bentuk tubuh, kebiasaan, dan kesukaan.", "Ajak anak menceritakan ciri kakek atau neneknya.", [
        Skill("Anggota keluarga", bank("""
            Ayah dari ayahku adalah …|kakek|paman|adik
            Ibu dari ibuku adalah …|nenek|bibi|kakak
            Adik laki-laki ibu disebut …|paman|kakek|ayah
            Saudara yang lebih tua dariku adalah …|kakak|adik|nenek
            Anak paman atau bibi disebut …|sepupu|kakak|cucu
            Aku adalah … dari kakek dan nenekku|cucu|anak|paman
            """)),
        Skill("Memahami deskripsi", bank("""
            Rambut Kakek berwarna …|putih|hitam|cokelat
            Kakek memakai …|kacamata|topi|dasi
            Apa kesukaan Kakek?|berkebun|memancing|bernyanyi
            Apa yang ditanam Kakek?|cabai dan tomat|padi|mawar
            Kapan Kakek bercerita?|malam hari|pagi hari|siang hari
            Sifat Kakek adalah …|sabar|galak|malas
            """, "Kakekku bertubuh tinggi. Rambutnya putih dan ia memakai kacamata. Kakek suka berkebun. Ia menanam cabai dan tomat. Kakek sangat sabar. Setiap malam ia bercerita kepadaku.")),
    ]),
    Unit("Berteman dalam Keragaman", "berbicara santun dengan teman", "Berbicara santun berarti memilih kata yang baik, mendengarkan, dan tidak memotong pembicaraan.", "Bermain peran: meminjam mainan dengan santun.", [
        Skill("Kalimat santun", bank("""
            Kalimat santun untuk mengajak teman adalah …|Ayo, main bersama kami!|Hei, sini cepat!|Kamu tidak boleh ikut!
            Kalimat santun untuk menolak adalah …|Maaf, aku belum bisa ikut.|Tidak mau!|Pergi sana!
            Saat teman berbicara, kita sebaiknya …|mendengarkan|memotong|berteriak
            Saat tidak sengaja menabrak teman, kita berkata …|Maaf, aku tidak sengaja.|Kamu yang salah!|Minggir!
            Saat lewat di depan orang tua, kita berkata …|Permisi|Minggir|Awas
            Saat teman menang lomba, kita berkata …|Selamat, kamu hebat!|Kamu hanya beruntung.|Aku tidak peduli.
            """)),
        Skill("Menghargai perbedaan", bank("""
            Temanmu sedang beribadah. Sikapmu adalah …|tidak mengganggu|bermain di dekatnya|mengajaknya mengobrol
            Temanmu membawa makanan dari daerahnya. Kamu sebaiknya …|menghargainya|mengejek makanannya|membuangnya
            Semboyan bangsa kita, Bhinneka Tunggal Ika, artinya …|berbeda-beda tetapi tetap satu|semua harus sama|hidup sendiri-sendiri
            Saat kerja kelompok, kita memilih teman …|siapa saja|yang satu suku saja|yang kaya saja
            Temanmu memakai kursi roda. Kamu sebaiknya …|mengajaknya bermain bersama|menjauhinya|menertawakannya
            Bahasa daerah teman berbeda dengan kita. Itu membuat kita …|kaya budaya|bermusuhan|malu
            """)),
    ]),
    Unit("Bijak Memakai Uang", "membedakan kebutuhan dan keinginan", "Kebutuhan adalah yang harus ada, seperti makanan. Keinginan boleh ditunda, seperti mainan baru.", "Beri anak celengan dan buat tujuan menabung.", [
        Skill("Kebutuhan dan keinginan", bank("""
            Yang termasuk kebutuhan adalah …|makanan|mainan baru|permen
            Yang termasuk keinginan adalah …|mobil-mobilan|air minum|seragam sekolah
            Kebutuhan sebaiknya dipenuhi …|lebih dulu|belakangan|kalau sempat
            Buku pelajaran bagi murid adalah …|kebutuhan|keinginan|hiasan
            Membeli stiker yang ketiga kalinya termasuk …|keinginan|kebutuhan|kewajiban
            Obat saat sakit termasuk …|kebutuhan|keinginan|hiburan
            """)),
        Skill("Memahami cerita menabung", bank("""
            Apa yang ingin dibeli Dimas?|bola|sepeda|buku
            Berapa harga bola itu?|Rp30.000|Rp5.000|Rp50.000
            Berapa uang yang ditabung setiap hari?|Rp2.000|Rp10.000|Rp30.000
            Di mana Dimas menyimpan uangnya?|di celengan|di bank|di saku
            Apa yang tidak dibeli Dimas selama menabung?|es krim|nasi|bola
            Pelajaran dari cerita itu adalah …|menabung untuk mencapai tujuan|jajan setiap hari|meminjam uang teman
            """, "Dimas ingin membeli bola seharga Rp30.000. Setiap hari ia menabung Rp2.000 di celengan. Ia tidak membeli es krim dulu. Setelah lima belas hari, uangnya cukup. Dimas membeli bola dengan uangnya sendiri.")),
    ]),
    Unit("Sayang Lingkungan", "menemukan informasi dalam teks", "Untuk mencari informasi, ingat kata tanya: apa, siapa, di mana, kapan, mengapa, dan bagaimana.", "Setelah membaca, tanyakan “siapa” dan “di mana”.", [
        Skill("Kata tanya", bank("""
            Untuk menanyakan orang, kita memakai kata …|siapa|di mana|kapan
            Untuk menanyakan tempat, kita memakai kata …|di mana|siapa|berapa
            Untuk menanyakan waktu, kita memakai kata …|kapan|siapa|apa
            Untuk menanyakan alasan, kita memakai kata …|mengapa|di mana|siapa
            Untuk menanyakan jumlah, kita memakai kata …|berapa|mengapa|kapan
            Untuk menanyakan cara, kita memakai kata …|bagaimana|siapa|kapan
            """)),
        Skill("Mencari informasi", bank("""
            Kapan kerja bakti dilakukan?|hari Minggu|hari Senin|malam hari
            Di mana kerja bakti dilakukan?|di tepi sungai|di sekolah|di pasar
            Siapa yang menanam pohon?|anak-anak|Pak Lurah|para ibu
            Mengapa sungai kotor?|banyak sampah plastik|airnya sedikit|banyak ikan
            Berapa pohon yang ditanam?|sepuluh|dua|seratus
            Sampah plastik dibawa ke …|bank sampah|sungai lain|hutan
            """, "Hari Minggu warga bekerja bakti di tepi sungai. Sungai itu kotor karena banyak sampah plastik. Bapak-bapak mengangkat sampah, lalu membawanya ke bank sampah. Anak-anak menanam sepuluh pohon. Sekarang tepi sungai bersih dan teduh.")),
    ]),
    Unit("Hobi yang Jadi Prestasi", "menulis beberapa kalimat tentang hobi", "Saat menulis tentang hobi, ceritakan apa hobimu, kapan melakukannya, dan mengapa kamu suka.", "Minta anak menulis tiga kalimat tentang hobinya.", [
        Skill("Melengkapi kalimat hobi", bank("""
            “Hobiku … bola di lapangan.”|bermain|meminum|memasak
            “Aku suka membaca … menambah pengetahuan.”|karena|tetapi|atau
            “Aku berlatih setiap hari … bisa juara.”|supaya|tetapi|atau
            “Aku suka menari … menyanyi.”|dan|karena|supaya
            “Aku ingin bermain, … hari hujan.”|tetapi|supaya|dan
            Orang yang hobinya melukis menghasilkan …|lukisan|nyanyian|masakan
            """)),
        Skill("Urutan dan ejaan", bank("""
            Penulisan yang benar adalah …|Aku suka berenang.|aku suka berenang.|Aku suka berenang
            Penulisan nama hari yang benar adalah …|Senin|senin|SeNin
            Penulisan nama kota yang benar adalah …|Bandung|bandung|BanDung
            Kalimat pembuka yang cocok untuk tulisan tentang hobi adalah …|Hobiku bersepeda.|Akhirnya aku pulang.|Sekian cerita dariku.
            Kalimat penutup yang cocok adalah …|Aku akan terus berlatih.|Hobiku menggambar.|Namaku Tono.
            Penulisan kata yang benar adalah …|berlatih|ber latih|berlatik
            """)),
    ]),
]

GRADE_3 = [
    Unit("Ayo, Main!", "menjelaskan aturan permainan", "Aturan permainan menjelaskan jumlah pemain, cara bermain, dan siapa yang menang.", "Minta anak menjelaskan aturan permainan kesukaannya.", [
        Skill("Memahami aturan", bank("""
            Berapa jumlah penjaga dalam petak umpet?|satu orang|lima orang|tidak ada
            Apa yang dilakukan penjaga pertama kali?|menutup mata dan berhitung|bersembunyi|berlari pulang
            Sampai berapa penjaga berhitung?|sepuluh|tiga|seratus
            Apa yang dilakukan pemain lain saat penjaga berhitung?|bersembunyi|menutup mata|tidur
            Siapa yang menjadi penjaga berikutnya?|pemain yang pertama ditemukan|pemain tertua|penjaga yang sama
            Teks itu menjelaskan …|aturan permainan|resep makanan|cerita hewan
            """, "Petak umpet dimainkan paling sedikit tiga orang. Satu orang menjadi penjaga. Ia menutup mata dan berhitung sampai sepuluh. Pemain lain bersembunyi. Setelah itu penjaga mencari mereka. Pemain yang pertama ditemukan menjadi penjaga berikutnya.")),
        Skill("Kalimat perintah dan larangan", bank("""
            Kalimat perintah adalah …|Lemparkan bolanya ke temanmu!|Bolanya berwarna merah.|Siapa yang menang?
            Kalimat larangan adalah …|Jangan mendorong teman!|Ayo bermain!|Aku sudah siap.
            Kata yang menunjukkan urutan adalah …|setelah itu|karena|tetapi
            Pemain yang mematuhi aturan disebut pemain yang …|sportif|curang|malas
            Lawan kata “menang” adalah …|kalah|juara|seri
            Kalimat perintah biasanya diakhiri tanda …|seru|tanya|koma
            """)),
    ]),
    Unit("Kawan Seiring", "menceritakan tokoh dan peristiwa", "Tokoh adalah pelaku dalam cerita. Peristiwa adalah kejadian yang dialami tokoh.", "Setelah membaca cerita, minta anak menyebut tokoh dan sifatnya.", [
        Skill("Tokoh dan peristiwa", bank("""
            Siapa tokoh dalam cerita itu?|Semut dan Merpati|Semut dan Gajah|Merpati dan Ular
            Apa yang terjadi pada Semut?|jatuh ke sungai|tersesat di hutan|terluka kakinya
            Bagaimana Merpati menolong Semut?|menjatuhkan daun|terbang menjauh|memanggil Gajah
            Siapa yang ingin menangkap Merpati?|pemburu|semut|petani
            Bagaimana Semut membalas kebaikan Merpati?|menggigit kaki pemburu|memberi daun|membuat sarang
            Sifat Merpati adalah …|suka menolong|sombong|penakut
            Pesan cerita itu adalah …|saling menolong|jangan bermain di sungai|jangan percaya teman
            """, "Semut jatuh ke sungai. Merpati menjatuhkan sehelai daun. Semut naik ke daun itu dan selamat. Esoknya seorang pemburu hendak menangkap Merpati. Semut menggigit kaki pemburu itu. Pemburu berteriak, dan Merpati terbang dengan selamat.")),
        Skill("Unsur cerita", bank("""
            Pelaku dalam cerita disebut …|tokoh|latar|judul
            Tempat dan waktu dalam cerita disebut …|latar|tokoh|pesan
            Nasihat dalam cerita disebut …|pesan|latar|tokoh
            Nama sebuah cerita disebut …|judul|tokoh|latar
            “Pada suatu pagi di hutan” menunjukkan …|latar|tokoh|pesan
            Tokoh yang rela membagi makanannya bersifat …|dermawan|pelit|pemarah
            """)),
    ]),
    Unit("Pengobar Semangat", "menemukan pesan utama bacaan", "Pesan utama adalah hal terpenting yang ingin disampaikan bacaan.", "Tanyakan “Apa pelajaran dari cerita ini?” setelah membaca.", [
        Skill("Pesan utama", bank("""
            Apa yang dialami Wati saat lomba pertama?|kalah|menang|sakit
            Apa yang dilakukan Wati setelah kalah?|berlatih setiap pagi|berhenti berlari|marah kepada teman
            Siapa yang menyemangati Wati?|Pak Guru|Kakak|Tetangga
            Apa hasil lomba berikutnya?|Wati menang|Wati kalah lagi|lomba dibatalkan
            Pesan utama bacaan itu adalah …|jangan mudah menyerah|jangan ikut lomba|lari itu melelahkan
            Kata yang cocok untuk sifat Wati adalah …|gigih|malas|sombong
            """, "Wati kalah dalam lomba lari pertamanya. Ia sedih, tetapi Pak Guru berkata, “Kalah itu biasa, yang penting terus mencoba.” Sejak itu Wati berlatih setiap pagi. Tahun berikutnya Wati menang.")),
        Skill("Makna kata semangat", bank("""
            Arti “pantang menyerah” adalah …|terus berusaha|cepat berhenti|takut mencoba
            Arti “rajin” adalah …|suka bekerja dan belajar|suka tidur|suka marah
            Persamaan kata “pintar” adalah …|pandai|malas|lambat
            Persamaan kata “berani” adalah …|tidak takut|penakut|ragu
            Lawan kata “rajin” adalah …|malas|tekun|giat
            Kalimat yang memberi semangat adalah …|Ayo, kamu pasti bisa!|Kamu pasti gagal.|Sudah, berhenti saja.
            """)),
    ]),
    Unit("Senyum di Sekitarku", "menulis pengalaman secara runtut", "Runtut berarti sesuai urutan kejadian. Pakai kata “mula-mula”, “lalu”, “kemudian”, dan “akhirnya”.", "Minta anak menceritakan harinya dari pagi sampai malam.", [
        Skill("Kata urutan", bank("""
            Kata untuk memulai urutan cerita adalah …|mula-mula|akhirnya|kemudian
            Kata untuk menutup urutan cerita adalah …|akhirnya|mula-mula|pertama
            “Aku bangun, … mandi.”|lalu|sebab|meskipun
            Urutan kegiatan pagi yang tepat adalah …|bangun, mandi, berangkat sekolah|berangkat sekolah, bangun, mandi|mandi, berangkat sekolah, bangun
            Urutan menanam yang tepat adalah …|menggali, menanam, menyiram|menyiram, menanam, menggali|menanam, menyiram, menggali
            Kata “kemudian” sama artinya dengan …|setelah itu|sebelum itu|karena itu
            """)),
        Skill("Urutan peristiwa", bank("""
            Apa yang terjadi pertama kali?|Nenek menjatuhkan belanjaan|Nenek tersenyum|Bayu mengantar Nenek
            Apa yang dilakukan Bayu?|memungut jeruk|membeli jeruk|memakan jeruk
            Apa yang terjadi setelah jeruk terkumpul?|Bayu mengantar Nenek pulang|Nenek jatuh|Bayu pulang sendiri
            Apa yang terjadi terakhir?|Nenek memberi Bayu senyuman|jeruk menggelinding|Nenek ke pasar
            Mengapa Bayu menolong Nenek?|jeruknya berserakan|disuruh guru|ingin uang
            Cerita itu disusun secara …|runtut|acak|terbalik
            """, "Mula-mula Nenek menjatuhkan belanjaannya. Jeruknya berserakan di jalan. Bayu segera memungut jeruk itu. Setelah semua terkumpul, Bayu mengantar Nenek pulang. Akhirnya Nenek tersenyum kepada Bayu. Bayu ikut senang.")),
    ]),
    Unit("Bola-Bola Cokelat", "memahami urutan langkah", "Resep berisi bahan, alat, dan langkah. Langkahnya harus diikuti berurutan.", "Masak resep sederhana sambil membaca langkahnya.", [
        Skill("Membaca resep", bank("""
            Bahan utama resep itu adalah …|biskuit|nasi|telur
            Langkah pertama adalah …|menghancurkan biskuit|membentuk bola|menyimpan di kulkas
            Apa yang dicampur dengan biskuit?|susu kental dan cokelat bubuk|garam|air jeruk
            Setelah adonan dibentuk bola, adonan …|digulingkan di meses|direbus|digoreng
            Berapa lama disimpan di kulkas?|30 menit|5 jam|satu hari
            Makanan yang dibuat adalah …|bola-bola cokelat|kue tar|puding
            """, "Bola-Bola Cokelat. Bahan: biskuit, susu kental, cokelat bubuk, meses. Langkah: 1. Hancurkan biskuit. 2. Campur dengan susu kental dan cokelat bubuk. 3. Bentuk adonan menjadi bola. 4. Gulingkan di meses. 5. Simpan di kulkas selama 30 menit.")),
        Skill("Kata kerja dan bagian resep", bank("""
            Bagian resep yang menyebut gula dan tepung adalah …|bahan|langkah|judul
            Bagian resep yang menjelaskan cara membuat adalah …|langkah|bahan|alat
            Kata kerja dalam “Aduk adonan sampai rata” adalah …|aduk|adonan|rata
            Alat untuk mengaduk adonan adalah …|sendok|piring|gelas
            Kalau langkah resep ditukar-tukar, hasilnya …|bisa gagal|selalu lebih enak|pasti sama
            Sebelum memasak, kita sebaiknya …|mencuci tangan|memakai sepatu|menyapu halaman
            """)),
    ]),
    Unit("Tersesat", "bertanya dan memberi petunjuk arah", "Petunjuk arah memakai kata lurus, belok kanan, belok kiri, di depan, dan di seberang.", "Minta anak memberi petunjuk jalan dari rumah ke warung.", [
        Skill("Petunjuk arah", bank("""
            Dari sekolah, pertama-tama kita berjalan …|lurus|ke kiri|mundur
            Di perempatan kita belok ke …|kanan|kiri|belakang
            Setelah belok, kita melewati …|masjid|pasar|kolam
            Perpustakaan ada di seberang …|taman|sekolah|masjid
            Teks itu menjelaskan jalan menuju …|perpustakaan|sekolah|taman
            Tempat awal dalam petunjuk itu adalah …|sekolah|taman|perpustakaan
            """, "Dari sekolah, berjalanlah lurus sampai perempatan. Di perempatan, belok kanan. Kamu akan melewati masjid. Jalan terus sampai ada taman. Perpustakaan ada di seberang taman.")),
        Skill("Bertanya arah", bank("""
            Kalimat sopan untuk bertanya arah adalah …|Permisi, di mana kantor pos?|Hei, kantor pos!|Cepat tunjukkan jalannya!
            Kalau tersesat di mal, sebaiknya bertanya kepada …|petugas keamanan|siapa pun yang mengajak pergi|anak kecil
            Lawan arah “kanan” adalah …|kiri|depan|atas
            Lawan arah “utara” adalah …|selatan|timur|barat
            Matahari terbit di sebelah …|timur|barat|selatan
            Setelah diberi petunjuk, kita mengucapkan …|terima kasih|selamat tidur|awas
            """)),
    ]),
    Unit("Aku dan si Merah", "mendeskripsikan dengan rinci", "Deskripsi yang rinci menyebut warna, ukuran, bentuk, dan kebiasaan, sehingga pembaca bisa membayangkan.", "Main tebak benda: anak menyebut ciri, kamu menebak.", [
        Skill("Memahami deskripsi", bank("""
            Si Merah adalah …|sepeda|kucing|mobil
            Siapa yang memberi si Merah?|Paman|Ayah|Kakak
            Apa yang ada di depan si Merah?|keranjang|lampu|bendera
            Bagaimana bunyi belnya?|kring kring|tin tin|tok tok
            Apa yang terjadi kalau si Merah kotor?|dicuci|dijual|dibuang
            Ban si Merah berwarna …|hitam|merah|putih
            """, "Si Merah adalah sepedaku. Paman memberikannya saat aku berulang tahun. Warnanya merah mengilap dan bannya hitam. Di depannya ada keranjang kecil. Belnya berbunyi kring kring. Kalau si Merah kotor, aku segera mencucinya.")),
        Skill("Kata sifat dan rincian", bank("""
            Kata sifat dalam “Kucing itu lucu” adalah …|lucu|kucing|itu
            Kalimat yang paling rinci adalah …|Tas biru itu besar dan punya dua saku.|Itu tas.|Tasnya ada.
            Kata yang menyebut warna adalah …|hijau|bulat|halus
            Kata yang menyebut bentuk adalah …|bulat|merah|manis
            Kata yang menyebut rasa adalah …|asam|kasar|tinggi
            “Bulunya selembut kapas” berarti bulunya …|sangat lembut|sangat kasar|berwarna merah
            """)),
    ]),
    Unit("Sahabat dari Seberang", "membandingkan informasi dan menulis surat pendek", "Surat pendek berisi tempat dan tanggal, salam pembuka, isi, salam penutup, dan nama pengirim.", "Tulis surat pendek untuk saudara yang tinggal jauh.", [
        Skill("Bagian surat", bank("""
            “Untuk sahabatku Lani” ditulis di bagian … surat|awal|tengah|akhir
            Nama pengirim ditulis di bagian … surat|akhir|awal|tengah
            “Salam sayang” termasuk salam …|penutup|pembuka|isi
            Orang yang menulis surat disebut …|pengirim|penerima|tukang pos
            Orang yang dikirimi surat disebut …|penerima|pengirim|penjual
            “Apa kabarmu?” biasanya ditulis di …|awal surat|alamat|nama pengirim
            """)),
        Skill("Membandingkan informasi", bank("""
            Di mana Lani tinggal?|di tepi pantai|di kaki gunung|di tengah kota
            Di mana Asep tinggal?|di kaki gunung|di tepi pantai|di tengah kota
            Pekerjaan ayah Lani adalah …|nelayan|petani|guru
            Persamaan Lani dan Asep adalah …|sama-sama suka membaca|sama-sama tinggal di pantai|sama-sama anak petani
            Udara di rumah Asep …|sejuk|panas|berdebu
            Perbedaan Lani dan Asep adalah …|tempat tinggalnya|kesukaannya|kelasnya
            """, "Lani dan Asep bersahabat lewat surat. Keduanya kelas tiga dan suka membaca. Lani tinggal di tepi pantai yang panas. Ayahnya nelayan. Asep tinggal di kaki gunung yang sejuk. Ayahnya petani sayur.")),
    ]),
]
