#!/usr/bin/env python3
"""Passa as mudanças da página "Caminho do Lutador" (artifact do Claude) para o app.

Uso: python3 .sync/aplicar.py CAMINHO_DO_NOVO_ARTIFACT.html NOVA_VERSAO
- Compara .sync/base-artifact.html (última versão já aplicada) com a nova.
- Aplica só essa diferença no index.html do app (mantém login, sincronização, Guilda e instalação).
- Se der certo, troca a base pela nova versão. Se algum trecho não encaixar, para sem mexer em nada.
"""
import subprocess, sys, shutil, os, re, tempfile
raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
base = os.path.join(raiz, ".sync", "base-artifact.html")
app = os.path.join(raiz, "index.html")
novo, versao = sys.argv[1], sys.argv[2]

def normal(caminho):  # o app usa 💪 no lugar de 🫀; compara as duas versões já com essa troca
    t = tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8")
    t.write(open(caminho, encoding="utf-8").read().replace("🫀", "💪")); t.close(); return t.name
diff = subprocess.run(["diff", "-u", normal(base), normal(novo)], capture_output=True, text=True).stdout
if not diff.strip():
    print("SEM_MUDANCAS"); sys.exit(0)
with tempfile.NamedTemporaryFile("w", suffix=".patch", delete=False, encoding="utf-8") as f:
    f.write(diff); patch = f.name
teste = subprocess.run(["patch", "--dry-run", "-F", "3", app, patch], capture_output=True, text=True)
if teste.returncode != 0:
    print("CONFLITO\n" + teste.stdout + teste.stderr); sys.exit(2)
subprocess.run(["patch", "-F", "3", "--no-backup-if-mismatch", app, patch], check=True, capture_output=True)
s = open(app, encoding="utf-8").read().replace("🫀", "💪")  # emoji que não aparece em algumas fontes
open(app, "w", encoding="utf-8").write(s)
shutil.copy(novo, base)
open(os.path.join(raiz, ".sync", "base-version.txt"), "w").write(versao + "\n")
# resumo: fontes (vídeos) novas
print("APLICADO")
for l in diff.splitlines():
    m = re.search(r'tag v\d+">(V\d+ · [^<]*)', l)
    if l.startswith("+") and m: print("NOVO_VIDEO", m.group(1))
print("LINHAS", sum(1 for l in diff.splitlines() if l[:1] in "+-" and l[:3] not in ("+++", "---")))
