# Thai Font Fix resource pack (Minecraft Java 26.3)

Makes Thai vowels and tone marks sit on their consonant instead of floating.

- Font: Thai-only subset of **Noto Sans Thai** (SIL OFL 1.1, see `src-font/OFL.txt`)
- Tone marks are remapped to their raised variants, because Minecraft does no
  OpenType shaping and would otherwise draw them on top of upper vowels (ที่, นี้).

## Build
```
python3 -m venv .venv && .venv/bin/pip install fonttools
.venv/bin/python build.py      # -> dist/thai-font-pack.zip (+ .sha1)
```

## Serve to players
`server.properties`:
```
resource-pack=<public URL of thai-font-pack.zip>
resource-pack-sha1=<contents of dist/thai-font-pack.sha1>
```
Tune `TTF_SIZE` / `TTF_SHIFT` in `build.py` if the glyphs look too big/small or off-baseline.

## License

- โค้ดและสคริปต์ในรีโปนี้: [MIT](LICENSE)
- ฟอนต์ใน `src-font/` และฟอนต์ที่อยู่ในแพ็คที่ build ออกมา: **Noto Sans Thai** (Copyright 2022 The Noto Project Authors) ใช้ [SIL Open Font License 1.1](src-font/OFL.txt) ไม่ใช่ MIT
