> Notas de trabalho, como foram escritas durante o desenvolvimento. Alguns caminhos citados são da pasta de trabalho original.

# Remap OG

- `RemapOGV5.bin`: V4 mais todas as telas que ainda eram da Hotone. Fonte nesta pasta.
- `RemapOGV4.bin`: V3 mais os tres controles rapidos ao segurar o nome do preset.
- `RemapOGV3.bin`: V2 mais tocar no BPM = tempo e dourado so no que um footswitch ligou. Fonte em `v3/`.
- `RemapOGV2.bin`: V1 mais o que a Remap Machine tinha (volume do preset e tempo, IN ao OUT na EDIT, cadeia no ajuste, lista em paginas). Fonte em `v2/`.
- `RemapOGV1.bin`: v0.9.6 mais Jost e tela de ajuste. Fonte em `v1/`.

Parte do .bin da v0.9.6 (``). Montar: `python3 build.py RemapOGV5.bin`.
Usa (pasta de trabalho original) e a Jost em (pasta de trabalho original). Precisa de clang, llvm e Pillow.

- `remap.c`: tela de ajuste nova e troca de letra na hora de desenhar. `letters.h` é gerado.
- `build.py`: gera a Jost suavizada nos tamanhos da Hotone, posiciona os controles e grava os remendos.
- `testes/`: emulador (Unicorn). Copiar para `work/test/og`, com `work/test/tools` e o emulador da v0.1 (ver `../tela-de-ajuste/LEIAME.md`).

O que convém saber:
- A Hotone não usa a posição das réguas para ler o dedo: usa tabelas em 0x80000F20 (onde vale), 0x80000F50 (0 a 100%), o limite em 0x43240 e o meio do toque parado em 0x4804C. Mudou a régua, mude as quatro.
- Toque parado na régua: metade esquerda -1, direita +1 (função original, mantida).
- Só os caracteres 32 a 126 viram Jost; acentos e chinês continuam na fonte original. O número grande de contorno (P03-3) no SAVE e na trava é outra fonte e ficou como era.
- A fonte do nome no SAVE ocupa o desenho das letras de 100 px que saíram de uso (0x80191ADC).
- Correção: na v0.9.6, abrir o ajuste tocando nos valores mudava em 1 o valor embaixo do dedo.
- Nada foi testado na pedaleira, só no emulador.

V2:
- Tela do volume: a janela 0x80C da EDIT (10o lugar, que a v0.9.6 tirava da tela). Fechada fica transparente sobre o VOL; aberta perde a transparencia e cobre os 800x480 (`level_window`).
- O modelo e escolhido pelo caminho original (linha da lista escondida 0x831 + aviso 0x26), com as travas da Hotone.
- `edit_background` desenha por cima do fundo original; `fs_card` por cima dos cartoes FS1 e FS2.
- Testes: `edit_random_v2.py SEMENTE` (EDIT igual a V1 nos mesmos toques), `level_random_v2.py SEMENTE`, `effect_v2.py`, `monkey.py SEMENTE`, `play_v2.py`, `other_screens.py`.

V3:
- Cores (`colors` em build.py): dourado = ligado E respondendo a um footswitch (TARGETS e FS_LAYER); claro = ligado; cinza = desligado; branco = dedo em cima. Botao = letra clara, risco 5A5D52.
- As contas RGB para BGR da v0.9.6 tinham mascaras 0xBE00 e 0x7B que so serviam para as cores antigas; viraram 0xFF00 e 0xFF.
- BPM: a zona 10 da tela de tocar ja chamava o TAP TEMPO (0x1F04C) no menu; `bpm_zone` a devolve para x >= 620, y 86 a 129. Antes esse toque caia em NEXT ou no nome.
- Na EDIT o bloco na moldura e 0x800AF788(), nao EDIT(6), que so vale no ajuste.
- O marrom que resta nas telas da Hotone nao vem da tabela de cores em 0x8009939C (trocar la nao mudou nada).
- Testes: `tap_tempo.py` (BPM), `lock.py`, `edit_colors.py` (botao de ligar), `edit_random_v3.py`, `level_random_v3.py`, `effect_v3.py`, `play_v3.py`.

V4:
- `play_paint`, `play_touch` e `play_tick` envolvem as rotinas da tela de tocar da v0.9.6 (chamadas em 0x800A39DC, 0x800A39E4 e 0x800A3936).
- Configuracao (gravada no preset): bloco 0x20008BF6+2i, modelo 0x20008BFC+2i, parametro 0x20008C02+2i. Bloco 0xC = volume do preset, 0xD = tempo, 0xFF = vazio.
- Parametro: 0x14110 le, 0x141D0 minimo, 0x14300 maximo, 0x2871C grava (a mesma da tela de ajuste da Hotone).
- CHOOSE usa o caminho do EXP PEDAL do menu (0x800AED8C) e `exp_tick` escolhe a linha 1 da lista 0x830 (selecao em +0x90) e avisa 0x45024.
- Os footswitches fisicos nao passam por essas rotinas: seguem o caminho original (0x800A0291).
- Testes: `quick.py`, `quick_choose.py` (CHOOSE igual ao caminho original), `quick_cases.py` (casos), `quick_random.py SEMENTE A|B` (ao acaso), `quick_cost.py` (custo).

V5 (`panel.c` = base, `screens.c` = telas, `remap.c` = V1 a V4, `build.py` = remendos):
- Cada dialogo da Hotone continua vivo com os controles fora da tela (x 820) e faz todo o trabalho. `take_over` troca a rotina da janela; o toque vira a mensagem que o controle original mandaria (`notify`, `knob_tap`, `knob_slide`).
- Uma so funcao `draw` por tela serve para desenhar, achar o que esta sob o dedo e descobrir o que mudou (a cada 40 ms).
- BACK do afinador e do looper apaga a janela na hora: por isso `panel` zera `win` no WM_DELETE. Sem isso a memoria corrompia e caia na tela de erro.
- A Hotone desenhava direto no vidro as molduras do EXP (0x8124), a agulha do afinador (0x2BCC0), a moldura do reset (0xD506) e a do POSITION SELECT (0xC03C, 0xC05C): desligadas.
- Mover bloco = tocar duas vezes no mesmo bloco na EDIT (dialogo 0x48828, janela em 0x20005484). Aviso de sobrecarga: 0x429E4. Faixa do knob: janela criada em 0x800AF1FC.
- O codigo das telas fica no fim da area das letras (sobram 5,3 KB); `panel.c` e `remap.c` ficam na area antiga (sobra 1,1 KB).
- COLOR (Global > DISPLAY) continua gravando a cor, mas nenhuma tela usa mais a cor da Hotone. LANGUAGE so aparece nos nomes da Global e no aviso; o resto e em ingles.
- Testes: `screens_v5.py` (o que cada toque muda, toques ao acaso, salvar, mover bloco, aviso e knob).
