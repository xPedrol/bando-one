# Bando: roteiro

**Conceito em uma frase:** na rua tudo passa, o trem, o passo, a manobra, o muro que amanhece cinza. O que fica é o que alguém gravou.

**O nome:** "bando" é a casa abandonada das letras de trap de Atlanta e, em português, é a sua turma. Marca fictícia, dito no rodapé.

**Objetivo e CTA:** reservar o Bando One ("Garantir o meu"). Na abertura, no menu fixo e no fim. Nada é enviado.

**O mundo do tema:** cultura hip-hop dos EUA: metrô de Nova York, breaking, pista de skate, boombox, táxi na chuva, barbearia, quadra de noite, muro pichado e o rolo de tinta cinza da prefeitura (o *buff*).

**Fio condutor:** o amarelo. A faixa da beira da plataforma, a camisa do dançarino, a blusa da moça do rádio, o táxi, a linha do mapa, o botão. E o aparelho, que guarda a cena depois que ela acaba.

**Referência:** `E:\jornal-abutre`, só a linguagem: a rolagem como câmera, cena filmada de verdade, frase dentro da cena e atrás de quem passa. Layout, letra, cor e cenas são próprios.

## Identidade

| Nome | Hex | Papel |
|---|---|---|
| Faixa | `#E5A01C` | ação e fio condutor |
| Papel | `#F1E5CB` | texto sobre cena escura, notas |
| Preto | `#16110D` | túnel, transições |
| Tinta | `#1F1812` | texto sobre claro |
| Rolo | `#B4AB97` | o cinza que apaga o muro |

- **Títulos:** Libre Franklin. A Franklin Gothic é a letra do logotipo do Run-DMC e das manchetes americanas. Peso 900 e entreletra fechada.
- **Texto:** Besley, uma Clarendon, letra comum em anúncio de revista dos anos 70 e 80.
- **Mão:** Sedgwick Ave Display, desenhada a partir de pichações reais e batizada com a rua do Bronx onde o hip-hop nasceu. Só para o que alguém escreveu à mão: a marca e o que aparece no muro.
- **Vintage:** sem margem em volta; grão e cor de filme diapositivo em todas as cenas (`ferramentas/filme.py`).
- **Voz:** propaganda séria. O título diz o benefício e o texto traz o dado. Sem metáfora, gíria ou exclamação.
- **Trocado na revisão contra o genérico:** saíram preto com neon verde, letra que escorre, fonte condensada alta (já usada em dois projetos), adesivo e respingo como enfeite, rótulo em caixa alta. O spray só aparece onde há muro.

## Linguagem de movimento
Peso de corpo: demora a sair, para de uma vez. `cubic-bezier(.65,0,.1,1)`, 0,7 a 1,1 s.
1. Quadro a quadro pela rolagem (trem, dança, rádio).
2. Frase atrás de quem passa (recorte de pessoa por quadro).
3. Sequência: a mesma pessoa congelada em várias poses, como em revista de skate.
4. Porta de metrô, lente e folha de relógio como transições.
5. Relógio de palhetas em tela cheia (encerramento).
Nunca se movem: texto de leitura e botões.

**Tecnologia:** filmes livres recortados quadro a quadro, com a frase entre fundo e pessoa. O aparelho é 3D em tempo real (three.js), modelado por código no Blender. Um canvas só, usado em cinco seções.

**Momentos-assinatura:** o trem vai embora e continua passando na tela do celular; a sequência do skate.

**Som:** nenhum.

## Seções
1. **Trem.** Metrô de Nova York passando colado na câmera. O aparelho, grande e cortado pela borda de baixo, grava. Rolando, o último vagão sai e sobra o túnel; na tela do aparelho o trem ainda passa.
   ```
   +------------------------------+    +------------------------------+
   | Bando          [Garantir]    |    |                    ______    |
   |  Tudo na rua        ______   | -> |  Fica              |trem|    |
   |  passa.            |trem |   |    |  no Bando.         |____|    |
   |  frase  [Garantir] |     |   |    |      (túnel vazio)           |
   +------------------------------+    +------------------------------+
   ```
   Transição: portas de vagão se abrem sobre o branco.
2. **Dança.** Dançarino de cabelo solto e camisa amarela num galpão branco. "O foco acompanha / cada movimento." atrás dele. A câmera recua, o galpão vira um retângulo de luz no preto, e em volta do retângulo aparece o aparelho deitado, gravando.
   ```
   +------------------------------+    +------------------------------+
   | O foco acompanha (ele)       | -> |        .----------.          |
   | cada movimento.              |    |        | (ele) o  |          |
   +------------------------------+    +------------------------------+
   ```
3. **O aparelho.** Fundo na cor do acabamento. Arrastar gira; a rolagem desmonta, passa por cada peça e remonta; o botão leva direto a cada estado; quatro acabamentos: Lixa, Cromo, Táxi, Tijolo.
   ```
   +------------------------------+
   | Conheça por dentro.          |
   |        [ aparelho 3D ]   peça|
   |  o o o o Lixa     [Desmontar]|
   +------------------------------+
   ```
   Transição: a lente cresce e o círculo dela abre a pista.
4. **Skate.** Pista vazia ao sol. A rolagem anda com o skatista e deixa ele congelado em cada pose: a foto de sequência das revistas. "A manobra inteira em uma só foto." pintado no concreto, atrás dele.
5. **Rádio.** Parede azul, blusa amarela, boombox no ombro. "Som alto, sem caixa de som." atrás dela. A câmera entra no alto-falante até ficar preto.
6. **Chuva.** O aparelho parado no asfalto molhado, em close. A câmera sobe devagar, os pingos caem em câmera lenta e a tela acende sob as gotas. "Resiste a queda e chuva." Cena renderizada no Blender (`ferramentas/chuva3d.py`), 48 quadros por formato de tela.
7. **Encerramento.** Palhetas de relógio antigo em tela cheia. A cena da chuva dobra ao meio e cai; atrás dela vêm "Feito para a noite.", "a chuva." e "a rua.", cada folha com um filme e um dado. A última retoma a abertura e abre no muro.
   ```
   +------------+-----------------+
   | Feito para |                 |
   |  a noite.  |    [quadra]     |
   |============|=================|  <- dobra
   |  onze horas|                 |
   +------------+-----------------+
   ```
8. **Muro.** Muro coberto de letra. A moça passa de skate e, atrás dela, o rolo cobre tudo de cinza. "Guarde tudo em até 1 TB." No cinza, a mão escreve "Bando".
9. **Garantir.** O muro cinza vira a loja: acabamento, memória, preço, botão, e o aparelho com o muro inteiro na tela.

## Interface fixa
Marca, link para o aparelho e "Garantir o meu". Nada de barra de progresso.

## Restrições
Filmes do Mixkit só com a licença livre (os de licença restrita ficaram de fora). Marca, preços e números inventados, com aviso. Sem som, sem envio de dados.
