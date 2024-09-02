# folder-watch — notas do dev

**Author: Guilherme Crepaldi**

## Ideias futuras

- [ ] Regra por tamanho de arquivo (ex: > 100MB → /bulky)
- [ ] Regra por data de modificação (ex: arquivos com mais de 30 dias → /archive)
- [ ] Suporte a regex no nome do arquivo
- [ ] Modo interativo: perguntar antes de mover cada arquivo
- [ ] GUI simples com tkinter (ou web com Flask)
- [ ] Notificação nativa do Windows (toast)
- [ ] Log rotativo — não deixar undo_history.json crescer infinitamente
- [ ] Testes unitários com pytest

## Problemas conhecidos

- watchdog as vezes da erro no Windows com pastas de rede SMB
- Se o arquivo ainda está sendo baixado (.part, .crdownload), o watchdog
  dispara evento antes do download terminar. O debounce ajuda mas não resolve 100%
- No Windows, shutil.move entre drives diferentes faz copy+delete,
  não move de verdade. Pode ser lento com arquivos grandes.

## Comandos que usei pra testar

```bash
python organizer.py --dry-run
python organizer.py --tipo images docs
python organizer.py --watch
python organizer.py --undo
```

## Dependências

- watchdog (https://github.com/gorakhargosh/watchdog)
- Só Python stdlib além disso (shutil, json, pathlib, argparse, mimetypes)
