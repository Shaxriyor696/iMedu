Bu papka saytga yuklanmaydi. 3D tana modelini qayta yigʻish skriptlari.
Manba: BodyParts3D 4.0 (CC BY 4.0), github.com/ashemag/human-atlas konvertatsiyasi.
Tartib: build1.mjs (soddalashtirish) → lung.py (oʻpka) → heart.py (yurakning katta tomirlari) → yuz_maps.py (bosh suyagi va teri chuqurlik xaritasi) → yuz.py + yuz_m.py (yuz va bosh muskullari: BodyParts3D da yoʻq, oʻzimiz chizganmiz) → bake.py (soya, tola, pay) → fib.py (tola yoʻllari) → build2.mjs (assets/tana ga qadoqlash) → mat2.py (mat.json dagi ranglar).
Oxirida lite.mjs: telefon uchun yengil model (*.l.bin). Saytga chiqarish: yukla.sh (main va gh-pages). Model oʻzgarsa, index.html va tana.js dagi ?v= raqamini oshiring.
Telefon sahnalari: assets/sahna/*.webp — kadr.mjs bilan toʻliq modeldan oldindan chizilgan (1500×2000). Model yoki sahna kamerasi oʻzgarsa, ularni ham qayta chizish kerak.
kadr.html: sahnalarni chizadigan sahifa. Vaqtincha loyiha ildiziga koʻchiring, kadr.mjs ga manzilini bering; chiqqan yozuv joylari index.html dagi LP ga qoʻyiladi. sahna rasmi oʻzgarsa, undagi ?v= ni ham oshiring.
