#!/usr/bin/env python3
"""Adiciona um aviso de novidade no app (aparece ao abrir o app).
Uso: python3 .sync/novidade.py "Título curto" "item 1" "item 2" ...
Escreva em português simples, para quem usa o app (não para programador)."""
import json, sys, os, datetime
raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
arq = os.path.join(raiz, "novidades.json")
lista = json.load(open(arq, encoding="utf-8")) if os.path.exists(arq) else []
hoje = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3)))
base = hoje.strftime("%Y-%m-%d"); n = 1
while any(x["id"] == f"{base}-{n}" for x in lista): n += 1
lista.insert(0, {"id": f"{base}-{n}", "data": hoje.strftime("%d/%m/%Y"), "titulo": sys.argv[1], "itens": sys.argv[2:]})
json.dump(lista[:30], open(arq, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("NOVIDADE", lista[0]["id"])
