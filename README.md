# iMedu landing

iMedu — o‘zbek tilidagi tibbiyot platformasining tanishtiruv sahifasi: foto hero, scroll bilan ochiladigan realistik 3D inson tanasi, qatlamlar, kesim, a’zolarni ajratish va “Meni sina” o‘yini.

Yig‘ish (build) bosqichi yo‘q: oddiy HTML, CSS va WebGL2.

## Lokalda ishga tushirish

```sh
python3 -m http.server 4178
```

Keyin `http://127.0.0.1:4178/` manzilini oching. `index.html` faylini to‘g‘ridan-to‘g‘ri ochsangiz, 3D model yuklanmaydi.

## Tuzilishi

- `index.html` — sahifa, uslublar va sahnalar mantig‘i. Ilova manzili `APP` o‘zgarmasida.
- `assets/tana/tana.js` — 3D ko‘rsatkich (o‘zimizniki, kutubxonasiz).
- `assets/tana/*.bin`, `tana.json` — siqilgan 3D model va o‘zbekcha nomlar.
- `_manba/` — modelni qayta tayyorlash skriptlari. Sayt ishlashi uchun kerak emas.

## Manbalar

- 3D model: [BodyParts3D](https://dbarchive.biosciencedbc.jp/en/bodyparts3d/lic.html), © The Database Center for Life Science licensed under [CC Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). Model soddalashtirilgan, qayta ranglangan va bir qismi olib tashlangan; muskul tolalari hisoblab chizilgan, o‘pka qayta tiklangan, yuz muskullarini iMedu chizgan. Bu ma’lumot `litsenziya.html` sahifasida ham turadi, uning havolasini olib tashlamang.
- Miya modeli: [studyforrest](https://www.studyforrest.org) MRT maʼlumotidan (sub-16), [PDDL](https://opendatacommons.org/licenses/pddl/).
- Modelning dastlabki konvertatsiyasi: [ashemag/human-atlas](https://github.com/ashemag/human-atlas) (kod — MIT).
- `meshopt_decoder.module.js`: [meshoptimizer](https://github.com/zeux/meshoptimizer), MIT.

iMedu o‘quv materiali, tibbiy maslahat emas.
