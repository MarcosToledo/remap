> Notas de trabalho, como foram escritas durante o desenvolvimento. Alguns caminhos citados são da pasta de trabalho original.

# Remap Machine

- `RemapMachineV5.bin`: V4 mais a tela PRESET LEVEL e TEMPO, aberta pelo VOL da EDIT. Conferido so no emulador. Fonte em fonte/.
- `RemapMachineV4.bin`: V3 mais o ajuste do efeito e a lista de modelos. Conferido so no emulador. Fonte em fonte/v4 (a do V3 em fonte/v3).
- `RemapMachineV3.bin`: V2 mais a tela EDIT, com a ordem do som. Conferido so no emulador.
- `RemapMachineV2.bin`: V1 mais MENU e PRESETS (inclusive mover e tirar) em visual de console. Conferido so no emulador.
- `RemapMachineV1.bin`: v0.9.6 com a tela de tocar em visual de console. Instalado na pedaleira em 2026-12-28 ("ficou bom sim"). Fonte em fonte/v1 (a do V2 em fonte/v2).
- As telas que faltam continuam as da v0.9.6; desenhos aprovados em proposta-telas/.

- Montar: `cd fonte && python3 build.py SAIDA.bin` (precisa de clang, Chrome, Pillow; usa ../../firmware/montador, ../../console/fonte e ../../fontes/jost).
- `machine.c` desenha a tela (entra em 0x800ae0a0 e volta em 0x800ae920). `pieces.py` gera figuras e letras. `build.py` grava tudo e muda o nome no About.
- Figuras e letras ficam em 0x8022f050 a 0x80285000, espaco de glifos vazios (K em diante) da fonte de 144 px. Os ponteiros desses glifos foram para 0x80285000, que continua zerado. Na V2 sobram uns 33 KB.
- Figuras: so trechos (quantidade u8, cor BGR565). Rotina propria `machine_draw`, com volta para a original se o caminho ate a tela for outro.
- Cor do painel: #DED7C5, a mais proxima da vanilla que a tela de 16 bits mostra sem puxar para rosa.
- Brilho do toque: borda branca e peca afundada. Ambar e so "ligado".
- Conferencias (emulador/, caminhos de work/test): `play.py CAMADA PARTE` (mesmos toques nas duas versoes), `clip.py`, `screen_shot.py`, `scenes.py` (cenas).
- Jost: licenca SIL OFL, em OFL-fonte-Jost.txt; mande junto com o .bin.
- V2: uma tecla so por altura (54, 77 na ficha, 102; e a placa) serve para qualquer largura. `machine_draw_wide` le nos 2 primeiros bytes a largura desenhada e estica o trecho da coluna do meio. Quem chama e `wide()`.
- V2: menu e presets entram em 0x800ae05a (`machine_menu`) e voltam em 0x800ae920. As areas de toque sao as originais.
- Conferencias da V2: `menu.py PARTE DE [NOME]` (toques em menu e presets, inclusive o que vai para a memoria), `clip_random.py`, `other_screens.py`, `menu_cost.py` (instrucoes: tocar 11,4 M, menu 9,0 M, presets 12,1 M; na v0.9.6 eram 7,4, 4,2 e 5,1).
- V3, tela EDIT (dialogo em *0x2000547c, estado 2, byte 0x20005442 = 0): o fundo desenha tudo (`machine_edit`, chamada em 0x800a0378). Botoes e textos filhos nao se pintam: os 8 primeiros bytes das rotinas de BUTTON (0x419c) e TEXT (0x2b1ac) desviam para `machine_button` e `machine_text`, que so agem nos filhos desse dialogo. Serve de receita para as proximas telas de janelas. So a peca arrastada (0x80f) se desenha.
- V3: o cartao FS1/FS2 e uma janela propria (`machine_fs_card` embrulha 0x800afbe0). `machine_edit_tick` roda fora da pintura.
- CUIDADO: nunca invalidar janela durante a pintura (mensagens 0x0f, 0x2e, 0x2f). O emWin entra num laco sem fim e a pedaleira travaria. So em toque (0x240, 0x11) ou no tick.
- Janela menor que a tela: `whole_screen(1)` zera a origem para desenhar com coordenadas da tela; `put` devolve a origem so para o texto.
- Conferencias da V3: `edit.py PARTE DE` (toques e pintura por partes = pintura inteira), `edit_sync_random.py SEMENTE` (toques ao acaso), `edit_variants2.py`, `volume_meter.py`, `edit_cost.py` (tela inteira 16,3 M; dedo num bloco 3,3 M; passo do arrasto 2,4 M; na v0.9.6 eram 5,5, 1,0 e 0,7).
- V4, ajuste (dialogo em *0x20005480, byte 0x20005442 = 1; 2 e a POSITION SELECT da Ampero, ainda preta): `machine_adjust` entra no lugar de 0x4779d (ponteiro em 0x43484), desenha tudo e repassa o resto a original. Textos e lista ficam fora da tela (x 900) e servem so de fonte de dados. As areas de toque mudam na tabela de janelas 0x80000b1c.
- V4: tres botoes originais cobrem varias teclas (0x804 cadeia, 0x805 modelo e lista, 0x807 pagina); `spot_of` diz qual. Trocar modelo passa pelo caminho original (linha da lista + aviso 0x26), com a trava de "System overload".
- V4: os valores vem de gestos por tabela (0x80000f20 e 0x80000f50), mensagens 0x400 a 0x40b; limite do dedo em 0x2000549e, regravado no tick; toque parado em 0x4804c (metade esquerda -1, direita +1).
- V4: `adjust_tick` compara o que cada parte mostra e repinta so a que mudou. O gesto que abre a tela e ignorado (na v0.9.6 ele mudava em 1 o valor embaixo do dedo).
- V4: pecas largas agora tambem mudam de altura (`sized`; 4 bytes antes dos dados: largura e altura desenhadas). Ponteiro, escala e setas sao riscados por codigo (`stroke`).
- Espaco (V5): 44 KB livres para figuras e letras; so uns 3,8 KB para codigo. Antes das proximas telas, achar lugar para mais codigo.
- Conferencias da V4: `effect.py PARTE DE` e `effect.py acaso SEMENTE` (mesmas acoes nas duas versoes: estado, valores, gravacao), `effect_random.py SEMENTE` (toques crus), `fallback_v4.py` (caminho de reserva), `effect_cost.py` (tela inteira 12,6 M de instrucoes, mudar um valor 1,9 M; tela inteira da v0.9.6: 5,0 M).
- V5, espaco: em `pieces.make_font` as linhas vazias do fim de uma letra servem de comeco da outra (38 KB a menos, mesmos pontos na tela; `same_pixels.py A B` compara).
- V5, volume e tempo: `volume_screen` cobre a EDIT. O botao 0x80c (a v0.9.6 o deixava fora da tela) fica sobre o VOL e, com a tela aberta, ocupa os 800x480. `machine_edit_dialog` entra no lugar de 0x42be9 (ponteiro em 0x7b10).
- V5: volume do preset em 0x200089f4 (0 a 255), gravado por 0x28984; tempo em ms em 0x20008bf2, por 0x28ab8; TAP chama 0x1f04c, a mesma rotina do TAP TEMPO do menu. As mudancas sao aplicadas no tick, no maximo uma por volta.
- V5: com um botao cobrindo a tela (volume e lista de modelos), `cover_touch` cuida do dedo e repinta so a tecla tocada (0,3 M de instrucoes, antes 12 M).
- Conferencias da V5: `level_random.py SEMENTE` (toques crus na tela nova), `save_record.py` (o SAVE grava o volume no byte 20 e o tempo nos 530 e 531, registro igual ao da v0.9.6), `level_screen.py`.

## V6 (2026-12-29): visual novo
- Refeitas no visual novo: tocar, EDIT, ajuste, lista de modelos, volume e tempo, menu, presets. Fontes da V5 em `fonte/v5`.
- Pecas: `pieces.py` fotografa as teclas com o proprio `screen.css` do desenho aprovado. Uma tecla estica nas duas direcoes (30 linhas de cima e 36 de baixo sao fixas). Unica cor mudada: a face "desligada" (#EFE7CE), porque #EAE4D5 vira cinza nos 16 bits da tela.
- Ambar so em bloco ligado que obedece a um footswitch, e no footswitch aceso.
- EDIT: janelas dos botoes, areas de soltar (0x80000f68), contornos (0x80000e80), area de gesto (0x80000f08) e tamanho da peca arrastada (0xb74c..0xb758) acompanham a grade nova. O cartao da v0.9.6 (0x800affc4) ficou so com o FS2; `machine.c` cria uma segunda janela para o FS1 (`card1`) e entrega o toque no lugar que a rotina original espera. A barra do HOLD ADD enche em 0,5 s.
- Ajuste: tabela 0x80000f20 = onde o dedo pega; 0x80000f50 = curso do punho (0 a 100%).
- Espaco: 345.476 de 352.176 bytes para figuras e letras; codigo 22.640 de 26.944 bytes. A regiao das figuras tambem pode executar codigo (MPU regiao 7, XN = 0, configurada em 0x3dfe), se faltar lugar. A letra de 86 px so tem maiusculas, numeros e sinais.
- Conferido no emulador, NAO na pedaleira: mesmas acoes que na v0.9.6 na edicao (29 sequencias), ajuste (9 blocos e 6 roteiros), menu e presets (57), tela de tocar (40); toques ao acaso; pintura por partes = pintura inteira; registro gravado identico. Tres diferencas vistas e aceitas: arrastar o dedo do FS1 para cima passa por outro bloco (as pecas mudaram de lugar); num arrasto de menos de 1 mm o valor pode parar 1 ponto ao lado; num arrasto ao acaso a memoria interna do ultimo bloco tocado ficou diferente.
- Instrucoes para desenhar: tocar 12,1 M (V5 11,4), EDIT 11,7 M (16,3), ajuste 8,7 M (12,6).
- Rodar: `python3 edit_v6.py PARTE DE`, `effect_v6.py PARTE DE`, `edit_random_v6.py SEMENTE`, `edit_sync_random_v6.py SEMENTE`, `menu_v6.py PARTE DE`, `play_v6.py LAY PARTE`.
- Ainda sem visual novo: salvar, EXP, afinador, looper, bateria, Global, trava, POSITION SELECT.

## V7 (2026-12-29): BPM que marca o tempo e tres controles rapidos
- Fontes da V6 em `fonte/v6`. Telas em RemapMachineV7_telas.png.
- `machine_touch` entra na chamada 0x800a39e4 (toque da tela de tocar) e `machine_play_tick` na 0x800a3936 (cada volta do programa). Menu, presets e tela travada seguem na rotina original (0x800ae928).
- BPM: x 122 a 279, y 86 a 135; chama 0x1f04c, o mesmo TAP TEMPO do menu e do footswitch.
- Controles rapidos: segurar o nome 0,5 s (nao vale sobre a tecla EDIT). Leem o Quick Access Para do preset por 0x13ed4 (bloco, modelo, parametro; 12 = volume do preset, 13 = tempo, 255 = nenhum) e gravam por 0x2871c, 0x28984 e 0x28ab8. Menor e maior valor: 0x141d0 e 0x14300. Valor fora da faixa prende o firmware (0x418e0): `write_control` limita.
- CHOOSE abre o estado 7 (CTRL/EXP) e escolhe a linha Quick Access Para (lista 0x830, dialogo em *0x20005b68, rotina 0x45024). Na volta os controles continuam abertos. PRESETS, MENU e a trava fecham.
- Defeitos da V6 corrigidos na tela de tocar: as areas que a v0.9.6 repinta (0x800aeda0, 6 retangulos) eram as antigas. O BPM nao se atualizava, sobrava borda de tecla e bloco ou footswitch tocado nao afundava. `leftovers.py BIN` confere.
- A regua (`scale_box`) agora serve ao ajuste e aos controles rapidos; a escala e riscada por codigo.
- Espaco: 343.880 de 352.176 bytes para figuras e letras; codigo 26.452 de 26.944. Para a V8 e preciso mover codigo para a regiao das figuras.
- Conferido no emulador, NAO na pedaleira: `footswitches_v7.py` (tecla dos footswitches, funcoes 0 a 15: mesma resposta na v0.9.6, na V7 e na V7 com os controles abertos; a 5 nao roda no emulador em nenhuma), `quick_v7.py` (valores, limites, troca de preset, trava, sorteio), `touch_zones_v7.py` (so o BPM mudou de zona), e as provas da V6 repetidas (inter7, mi7, me7, ajt7, crua7, crue7, rnd7, grava7 = grava27, clip27).
- Instrucoes: tocar 12,0 M; abrir os controles 10,1 M; passo do arraste 2,0 M; encher a barra do segurar 0,9 M por passo.

## V8 (2026-12-30): todas as telas no visual novo
- Codigo em `firmware/machine/screens.c`, testes em `tests/machine/screens_v8.py`.
- Novas: DRUM, EXP (4 abas e calibracao), GLOBAL (6 abas, EQ, LEDs), LOOPER, SAVE, TUNER, RESET, LOCK, POSITION SELECT, avisos e volume do knob fisico.
- Como funciona: a tela antiga continua viva por baixo, coberta por uma janela nossa que desenha tudo e repassa os toques como as mensagens originais. O codigo mora no lugar da antiga imagem de fundo do afinador (0x80288BD0 a 0x802D54F0).
- Conferido no emulador, NAO na pedaleira: cada toque muda a variavel certa, registro salvo identico ao da V7, toques ao acaso sem restos de desenho, telas da V7 pixel a pixel iguais, janelas nao acumulam.
- O emulador nao prova: som, looper gravando de verdade, afinador com sinal real, leitura do pedal de expressao, sensacao do toque.
