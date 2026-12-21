# Atualização automática do app

A página "Caminho do Lutador" é editada no Claude (artifact `e78b63e2-eecb-4507-bbc0-6b93e3609a9a`).
Toda semana uma tarefa agendada:
1. confere a versão atual do artifact e compara com `base-version.txt`;
2. se mudou, baixa a página nova e roda `python3 .sync/aplicar.py NOVO.html VERSAO`
   (aplica só a diferença no `index.html`, mantendo login, sincronização, Guilda e instalação);
3. roda `python3 .sync/testar.py` e só envia para o GitHub se imprimir OK.
O Netlify publica o app sozinho a cada envio.

## Aviso de novidades
Depois de enviar uma atualização, registre o que mudou para o usuário ver ao abrir o app:
`python3 .sync/novidade.py "Título curto" "item 1" "item 2"` (português simples, com emoji no começo de cada item). Fale do que mudou no app (exercícios, missões, bosses, golpes, abas); não cite vídeos nem números de vídeo (V49 etc.).
O arquivo `novidades.json` guarda os avisos; o app mostra os que a pessoa ainda não viu.
