# Mid-Fight Masses — atualização para FNF 0.8.4 e Android

Este repositório agora contém o código-fonte do **Friday Night Funkin' v0.8.4**, o release oficial mais recente no momento desta migração, e sua configuração mobile oficial (Lime/OpenFL). O pacote Android usa:

- nome: **Mid-Fight Masses: Mobile**;
- identificador único: `com.sragente208.mfmmobile`;
- mínimo Android 9 / API 28;
- alvo Android API 35;
- orientação paisagem e controles por toque fornecidos pelo FNF atual.

> O conteúdo original que existia aqui era somente um executável Windows de 2021 e seus assets. Não havia código do Sarv Engine. Por isso não é possível transportar automaticamente código compilado — crossfades, cutscenes, eventos especiais, menus e a lógica dos personagens precisam de uma implementação nova. Não há APK pronto neste checkout: o ambiente não possui JDK, Android SDK/NDK, Haxe ou Lime.

## Primeiro build

1. Baixe o repositório com submódulos:

   ```bash
   git clone --recurse-submodules <url-do-repositorio>
   cd FNF
   ```

   Em um clone já existente, execute `git submodule update --init --recursive`.
2. Siga os pré-requisitos oficiais em [`docs/COMPILING.md`](docs/COMPILING.md) e [`docs/COMPILING_MOBILE.md`](docs/COMPILING_MOBILE.md): Haxe/Lime, JDK 17, Android SDK, Android NDK `29.0.13113456`, Build Tools `35.0.0`, plataformas `android-29` e `android-35`.
3. Gere o port dos charts legados e o APK:

   ```bash
   # Linux/macOS
   ./scripts/build-android-mfm.sh

   # Windows PowerShell
   ./scripts/build-android-mfm.ps1
   ```

   Os artefatos do Android ficam em `export/android/` conforme o Lime. Use `lime build android -final` para uma build de distribuição assinável, depois de configurar a sua própria chave; não versione arquivos `.keystore`.

## Port do Mid-Fight Masses

```bash
python3 tools/migrate_mfm_legacy.py
```

O comando gera `mods/Mid-Fight-Masses/`, uma pasta pronta para compactar ou extrair diretamente na pasta `mods` do FNF. Ela contém charts FNF 2.x e áudio para **Tutorial-Remix, Gospel, Parish, Worship, Zavodila e Casanova**. Ele reproduz as regras do importador oficial de charts legados: lanes, sustains, BPM e mudanças de foco de câmera.

Copie ou extraia a pasta inteira `Mid-Fight-Masses` no diretório `mods` criado pelo aplicativo. O guia rápido de estrutura e de criação do ZIP está em [`mods/README.md`](mods/README.md).

No Android, o destino é:

```text
/sdcard/Android/obb/com.sragente208.mfmmobile/mods/
```

Os vídeos/cenas, sprites customizados, estágios, diálogo, crossfades e notas especiais não são incluídos no pacote gerado. Como fallback seguro para Android, os charts usam BF/GF/Dad e o palco padrão; abra-os no Chart Editor da versão atual para completar os personagens e eventos. Os vocais do mod antigo são uma única faixa mixada e são anexados uma vez ao BF para evitar reprodução dupla — separe-os antes da publicação final.

O conversor não altera `MFM v1.4.30.21/`: esse diretório permanece como arquivo de referência. Os assets de áudio e charts copiados para `mods/Mid-Fight-Masses/` são ignorados pelo Git.

## Testes recomendados em aparelho

- Testar Android 9 (API 28) e Android 15 (API 35), em tela 16:9 e 20:9.
- Confirmar touch de quatro direções, pausa, retorno e rotação bloqueada em paisagem.
- Conferir sincronização de cada música usando fones Bluetooth **e** áudio do aparelho.
- Abrir cada dificuldade e revisar os eventos/visuais no Chart Editor antes de distribuir o APK.
- Validar a instalação do mod no armazenamento real de um aparelho; permissões e caminhos variam entre fabricantes.

## Créditos e licenças

O código do FNF mantém a licença e os créditos em [`LICENSE.md`](LICENSE.md). Os assets Mid-Fight Masses continuam sujeitos aos avisos, créditos e permissões de seus autores no [`MFM v1.4.30.21/bin/ReadMe.txt`](MFM%20v1.4.30.21/bin/ReadMe.txt). Obtenha autorização dos titulares antes de republicar assets ou distribuir em lojas.
