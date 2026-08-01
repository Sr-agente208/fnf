# Mods instaláveis

A pasta `Mid-Fight-Masses/` é criada automaticamente ao executar:

```bash
python3 tools/migrate_mfm_legacy.py
```

Ela já é a pasta do mod. Para instalar, **não copie os arquivos internos separadamente**: copie ou extraia a pasta inteira `Mid-Fight-Masses` para a pasta `mods` da instalação do FNF.

Estrutura esperada:

```text
Funkin/
└── mods/
    └── Mid-Fight-Masses/
        ├── _polymod_meta.json
        ├── data/
        └── songs/
```

Para montar um ZIP distribuível após gerar o mod:

```bash
cd mods
zip -r Mid-Fight-Masses.zip Mid-Fight-Masses
```

No Android, inicie o app uma vez e extraia a pasta `Mid-Fight-Masses` em:

```text
/sdcard/Android/obb/com.sragente208.mfmmobile/mods/
```

Os arquivos gerados de áudio/charts não entram no Git; apenas este guia fica versionado.
