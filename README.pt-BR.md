# Remap para a Hotone Ampero Mini

[English](README.md)

O Remap é um firmware gratuito e não oficial para a **Hotone Ampero Mini**. Cada footswitch liga os efeitos que você
escolher, e a tela mostra o que cada um controla. Há duas edições, com as mesmas funções e visual diferente:
**Remap OG** (tela preta) e **Remap Machine** (painel claro com teclas e faders).

> [!CAUTION]
> Instalar apaga os seus presets. A instalação é por sua conta e risco.

O autor instalou e testou o Remap OG V5 e o Remap Machine V8 numa pedaleira de verdade. O Remap OG V6 e o Remap Machine V9 corrigem falhas encontradas neles: veja o [histórico](CHANGELOG.md).

Um exemplo do que muda: ao abrir um efeito para ajustar ou trocar o modelo, a cadeia inteira continua no alto da tela.
Toque em outro bloco ali e passe direto para ele, sem voltar para a EDIT.

## Telas

O Remap Machine V8: tocar, controles rápidos, EDIT, efeito, bateria e looper.

![Seis telas do Remap Machine: painel claro com teclas e faders](images/remap-machine-v8.png)

E as outras telas: EXP, global, afinador, salvar, volume, mover um bloco, calibrar, restaurar e travar.

![Doze telas do Remap Machine com o mesmo painel claro](images/remap-machine-v8-screens.png)

As telas que o Remap OG V5 redesenha, mais a EDIT: global, EXP, bateria, looper, afinador, salvar, calibrar, restaurar, travar, mover um bloco, aviso de sobrecarga e volume do knob.

![Vinte e sete telas do Remap OG: fundo preto, linhas finas e dourado só no que um footswitch ligou](images/remap-og-v5-screens.png)

*Imagens desenhadas pelo firmware num emulador, não são fotos.*

## Instalar

1. Baixe o **Ampero Mini Firmware V2.2** na [página de suporte da Hotone](https://www.hotone.com/support/12?expand=2).
2. Baixe um montador na [página de Releases](../../releases): `RemapOGV6-builder.html` ou `RemapMachineV9-builder.html`.
3. Abra no navegador e escolha o arquivo da Hotone. Salve o `.bin` que ele cria. O seu arquivo não é enviado a ninguém.
4. No Ampero Editor, use **Export All Patches** e anote os ajustes de GLOBAL. Feche o editor e desligue a fonte e o USB.
5. Segure o **footswitch 1** enquanto liga a fonte e depois conecte o USB.
6. Abra o Ampero Editor, clique em **Update** e escolha o `.bin`. No fim, desligue e ligue a pedaleira e importe o backup.

Para voltar atrás, instale o V2.2 da Hotone do mesmo jeito.

## Montar a partir do código

Você precisa de Python 3, Pillow, clang com suporte a ARM e do arquivo oficial da Hotone.

```
pip install pillow
python3 build.py "Ampero Mini_firmware_V2.2.zip"
```

O código escrito entre a v0.1 e a v0.9.6 se perdeu. Essa parte existe só como diferença binária, em
`patches/base-v0.9.6.remap`, e as duas edições partem dela.

## Participar

Relatos de teste na pedaleira, problemas e contribuições são bem-vindos: veja [CONTRIBUTING.md](CONTRIBUTING.md).

## Licença e créditos

O código é aberto para leitura, mudança e distribuição **sem fins comerciais**, sob a [licença da Hotone](LICENSE). Pela
definição da OSI, isso não é "open source". O Remap é feito em cima do
[HSM Studio](https://github.com/hsmariotti/HSM_AMPERO_MINI_FIRMWARE), de hsmariotti. Veja [NOTICE.md](NOTICE.md).
