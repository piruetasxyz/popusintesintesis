# popusintesintesis

## About

popusintesintesis is the PhD thesis project of Aarón Montoya-Moraga. This repository is its website, <https://piruetas.xyz/popusintesintesis/>, which brings together six open source lines by [piruetas](https://piruetas.xyz): popusintes (Eurorack synthesizers), popucompus (computer and microcontroller boards), popubiblios (code libraries for microcontrollers), popufichas (boards for learning electronics), popuparlas (speaker amplifiers) and popudocus (the tools that document the rest). It has a page per board (schematic, board layers, 3D renders and turntable videos) generated with [kicad-visor](https://github.com/piruetasxyz/kicad-visor).

## Acerca de

Sitio de popusintesintesis, tesis de Aarón Montoya-Moraga en el Doctorado de Artes y Humanidades del Instituto de Estudios Avanzados de la Universidad de Santiago de Chile: <https://piruetas.xyz/popusintesintesis/>.

Reúne seis líneas:

| línea | qué es |
| --- | --- |
| popusintes | sintetizadores eurorack |
| popucompus | placas de computación y microcontroladores |
| popubiblios | bibliotecas de código para microcontroladores |
| popufichas | placas para aprender electrónica |
| popuparlas | amplificadores para parlantes |
| popudocus | herramientas para documentar lo anterior |

Este es el único sitio que se edita. Cada línea tiene además su propio repositorio, que solo redirige a su sección: por ejemplo, <https://piruetas.xyz/popufichas/> lleva a <https://piruetas.xyz/popusintesintesis/#popufichas>.

- `index.html`: la portada, con todas las líneas. Se escribe a mano.
- `estilo.css`: el estilo de la portada y de las páginas de placas.
- `armar.py`: junta la portada, el estilo y las páginas de placas.
- `placas/`: los repositorios de cada placa, como submódulos de git.
- `kicad-visor-config.py`: qué placas se publican.
- `.github/workflows/publicar.yml`: arma y publica el sitio.

## Cómo funciona

En cada push a `main`, cada lunes, o a mano desde la pestaña Actions, el workflow:

1. lleva cada submódulo de `placas/` al último commit de su rama principal,
2. exporta con kicad-visor todas las placas a `placas/` del sitio,
3. corre `armar.py` y publica todo en GitHub Pages.

Para activarlo, una vez: Settings > Pages > Build and deployment > Source: "GitHub Actions".

La primera ejecución renderiza los videos de todas las placas y puede tardar horas. Los frames quedan en caché aunque la ejecución se corte, así que si se acaba el tiempo basta con volver a correrla. Después solo se renderizan las placas que cambian.

## Agregar una placa

```bash
git submodule add https://github.com/piruetasxyz/<repo>.git placas/<repo>
```

Luego agregar su tarjeta en `index.html`, en la sección de su línea, con enlace a `placas/<proyecto>/`, donde `<proyecto>` es el nombre del `.kicad_pro`.

## Nueva revisión de una placa

Solo se publica la revisión más reciente de cada placa. Al publicar una nueva:

1. en `kicad-visor-config.py`, agregar la revisión anterior a `exclude`,
2. en `index.html`, cambiar los enlaces e imágenes de esa placa al nombre nuevo.

## Ver el sitio localmente

```bash
git clone --recurse-submodules https://github.com/piruetasxyz/popusintesintesis.git
cd popusintesintesis
kicad-visor export . --output _site/placas
python3 armar.py
open _site/index.html
```

## Acerca de piruetas

[piruetas](https://piruetas.xyz) es un estudio de arte chileno fundado en 2022 por [montoyamoraga](https://montoyamoraga.io), con base en Santiago de Chile.

- web: [piruetas.xyz](https://piruetas.xyz)
- github: [github.com/piruetasxyz](https://github.com/piruetasxyz)
- instagram: [@piruetas.xyz](https://instagram.com/piruetas.xyz)
