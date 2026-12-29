> Notas de trabalho sobre a tela de ajuste e os endereços do firmware.

# Tela de ajuste (v0.9.6): notas da investigação, 2026-12-28

Tudo medido no emulador com Ampero_Mini_custom_v0.9.6.bin. Nada testado na pedaleira.

- Diálogo: handle em 0x20005480. Tabela de posição dos controles: 0x80000b1c, 28 bytes por item, x/y/w/h em +10.
- Barras: SLIDER emWin 0x821 a 0x823, callback 0x1fe61. Valor em +0x34, mínimo +0x44, máximo +0x48, texto (handle) +0x38.
- Lista: LISTBOX 0x831, callback 0x2553d. Botão ON/OFF 0x803 (callback 0x419d). Textos dos parâmetros 0x813 a 0x815. Páginas 0x806 e 0x807.
- 0x804 e 0x805 (<< e >>) trocam de BLOCO, não de modelo. Troca de modelo: 0x26ad0(bloco, modelo, 1).
- Bloco em edição: byte 0x20005447. Callback de uma janela: registro (0xefcc) + 0x10.
- Para desenhar: trocar o callback, tratar WM_PAINT (0x0f) e repassar o resto ao original. Invalidar a barra inteira quando o valor muda, senão sobra rastro.
- O arrasto da Hotone é relativo e só começa depois de uns 40 px.
- Memória livre: 26.944 bytes em 0x800b16c0, 13.268 em 0x8009c42c. Desvios longos: 31 de 32 usados.
- Fontes emWin proporcionais: cabeçalho de 36 bytes, glifo de 8 bytes. As da Hotone são de 1 bit; 0x80222bd8 usa 2 bits (suavizada, funções 0xe4f9/0xe599/0xe5d1/0xe5d7).
- Jost suavizada, 5 tamanhos, só ASCII: 233.816 bytes. Coube no lugar dos glifos da fonte de 100 px (0x80191adc a 0x801d8fe0), que o código ainda usa em 5 pontos (0x1bd90, 0x1be24, 0x1bee0, 0x1f14c, 0x486ac).
- Sem kerning no firmware.

A pasta prova/ roda com o pacote de código da v0.1 (emulador), OBJDUMP=llvm-objdump: ck2.py, depois proof.py ou jost.py. Caminhos fixos em work/test.

## Lugar melhor para a Jost (achado da conversa da Remap Machine, não refeito aqui)
- Área zerada de 0x8022f050 em diante, uns 352 KB (glifos vazios de uma fonte de 144 px). Assim a fonte de 100 px fica intacta.
- Antes de gravar, apontar os glifos de K em diante para um canto que continue zerado (0x80285000 a 0x80286590). Código: monta() em (pasta de trabalho original)
- Vigiada em todas as telas que o emulador abre; as telas 4 e 11 não abrem e ficaram sem conferir. Nada testado na pedaleira.
- Usar o uc.py atualizado de (pasta de trabalho original)
