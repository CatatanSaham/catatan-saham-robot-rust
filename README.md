# catatan-saham-robot-rust (PUBLIK)

Robot GitHub Actions untuk versi Rust Catatan Saham. Repo publik supaya menit Actions gratis.
**Jangan simpan data atau kunci di sini, dan jangan cetak data mentah ke log.**

- `cek.yml`: format, clippy, tes, dan build WASM.
- `apk.yml`: build APK dan rilis ke `catatan-saham-rust` (tautan unduhan tetap).

Perlu secret `PRIVAT_TOKEN` (fine-grained, repo `catatan-saham-rust`, `-inti-rust`, `-broker-rust`,
`catatan-saham-mtf`; izin Contents dan Actions read/write).
