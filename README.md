# BelajarMembacaBE

    py run.py          siapkan paket, migrasi database, lalu jalankan server di http://localhost:8010

## Komunikasi dengan FE: gRPC

FE memanggil backend lewat **gRPC-Web** di `/rpc`, dengan pesan biner Protobuf.

- Skema: `app/rpc/belajar.proto`, satu RPC untuk setiap kebutuhan FE.
- Isi tiap RPC: `app/rpc/service.py`. Fungsinya memanggil fungsi endpoint di `app/main.py` dan `app/*_api.py`,
  jadi aturan dan query hanya ada di satu tempat.
- Konversi pesan ke dict Python: `app/rpc/convert.py`. Pasangannya di FE: `src/rpc.js`.

Menambah atau mengubah RPC:

1. Ubah `app/rpc/belajar.proto`, lalu isi `HANDLERS` di `app/rpc/service.py`.
2. `py run.py proto` di sini, lalu `npm run proto` di folder BelajarMembacaFE.
3. Di FE panggil dengan `rpc("namaRpc", {...})` atau `useRpc("namaRpc", {...})`.

Endpoint REST `/api` hanya dibuka untuk tes (`REST_API=true`, diatur di `tests/conftest.py`).

## Tes

    .venv\Scripts\python -m pytest
