# img_6021-va-img_6022-montaji

IMG_6021 va IMG_6022 videolaridan Instagram Reels uchun tayyorlangan sokin "turk choyi" montaji.

## Tayyor videolar (`output/`)
- `turk_choy_reel.mp4` — 1080×1920, 18.8 s, sintez qilingan turkcha uslubdagi (Hicaz maqomi) original musiqa bilan.
- `turk_choy_reel_musiqasiz.mp4` — o'sha montaj, ovozda faqat yengil yomg'ir. Ustiga boshqa musiqa qo'yish uchun.

## Montajda
- 0.8x sekinlashtirish, yumshoq o'tish, sekin zoom (Ken Burns)
- iliq rang, vinyetka, plyonka donachalari, suzuvchi oltin zarrachalar
- turkcha + o'zbekcha animatsiyali subtitrlar va "Afiyet olsun" yakuniy kadri

## Qayta yig'ish
```bash
scripts/build.sh   # ffmpeg, python3, numpy, Pillow kerak
```
- `input/` — asl videolar
- `scripts/compose.py` — video montaj va subtitrlar
- `scripts/music.py` — fon musiqasi, `scripts/rain.py` — yomg'ir ovozi
- `scripts/get_fonts.sh` — Google Fonts (SIL OFL) shriftlarini yuklab oladi
