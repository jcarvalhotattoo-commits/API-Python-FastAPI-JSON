import json
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# ── Configuração do arquivo JSON ──────────────────────────────
DB_FILE = "itens.json"

def carregar_dados() -> list:
    """Lê o JSON do disco. Se não existir, retorna lista vazia."""
    if not os.path.exists(DB_FILE):
        return []
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def salvar_dados(dados: list) -> None:
    """Salva a lista no JSON do disco."""
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

# ── Modelo ────────────────────────────────────────────────────
class Item(BaseModel):
    nome: str  # ID é gerado automaticamente, não precisa vir do cliente

# ── App ───────────────────────────────────────────────────────
app = FastAPI()

# ── GET - listar todos ────────────────────────────────────────
@app.get("/itens")
def listar_itens():
    return carregar_dados()
# ── GET por ID ────────────────────────────────────────────────
@app.get("/itens/{item_id}")
def buscar_item(item_id: int):
    itens = carregar_dados()
    # Busca pelo campo "id", não pelo índice da lista ✅
    item = next((i for i in itens if i["id"] == item_id), None)
    if item is None:
        raise HTTPException(status_code=404, detail="Item não encontrado")
    return item

# ── POST - criar ──────────────────────────────────────────────
@app.post("/itens", status_code=201)
def criar_item(item: Item):
    itens = carregar_dados()
    # Gera ID a partir do maior existente (evita repetir IDs deletados)
    novo_id = max((i["id"] for i in itens), default=-1) + 1
    novo_item = {"id": novo_id, "nome": item.nome}
    itens.append(novo_item)
    salvar_dados(itens)
    return novo_item

# ── PUT - atualizar ───────────────────────────────────────────
@app.put("/itens/{item_id}")
def atualizar_item(item_id: int, item: Item):
    itens = carregar_dados()
    for i in itens:
        if i["id"] == item_id:
            i["nome"] = item.nome
            salvar_dados(itens)
            return i
    raise HTTPException(status_code=404, detail="Item não encontrado")

# ── DELETE - remover ──────────────────────────────────────────
@app.delete("/itens/{item_id}")
def deletar_item(item_id: int):
    itens = carregar_dados()
    item = next((i for i in itens if i["id"] == item_id), None)
    if item is None:
        raise HTTPException(status_code=404, detail="Item não encontrado")
    itens.remove(item)
    salvar_dados(itens)
    return {"mensagem": "Item removido", "item": item}