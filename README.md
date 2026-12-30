# Bando One

Página de lançamento de um celular fictício, com a linguagem da cultura hip-hop dos Estados Unidos. O roteiro e as decisões estão em `ROTEIRO.md`.

No ar: https://xpedrol.github.io/bando-one/

## Rodar

```
node servidor.mjs
```

Abre em http://localhost:5198. Não tem build: é HTML, CSS e módulos JavaScript. Precisa de servidor porque o navegador bloqueia módulos em `file://`.

- `?teste` liga os atalhos de verificação: `await __vai('chuva', .7)` leva a um ponto exato e `await __teste()` percorre a página e devolve erros.
- `?sem3d` mostra a versão para quem não tem WebGL.

## Pastas

- `js/principal.js`: a rolagem e as nove cenas. `js/palco.js`: o canvas 3D e o trem. `js/aparelho.js`: materiais, desmontagem e acabamentos. `js/cores.js`: os quatro acabamentos.
- `cenas/`: quadros recortados, fundos e filmes.
- `3d/aparelho.py`: o aparelho modelado por código. Refazer: `blender -b --factory-startup -P 3d/aparelho.py -- modelos/aparelho.glb`.
- `ferramentas/`: scripts que recortaram as pessoas, montaram o vagão, renderizaram a chuva (`chuva3d.py`) e deram a cor de filme antigo (`filme.py`). Registram o processo; dependem dos filmes originais, que não estão aqui.

## Créditos

Filmes do [Mixkit](https://mixkit.co), todos com a Mixkit Stock Video Free License: 4431 (metrô), 449 (dança), 1370 (skate), 453 (rádio), 4331 (chuva), 40622 (barbearia), 40370 (garagem), 51304 (quadra), 4332 (Times Square), 326 (muro).

Letras Libre Franklin, Besley e Sedgwick Ave Display, licença OFL (em `fontes/`). three.js e Lenis, licença MIT.

A marca, o aparelho, os números e os preços são inventados. A página não envia nada.

