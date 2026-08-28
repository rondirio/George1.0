"""
George - Assistente Pessoal NetoNerd
Backend: Flask + Ollama (modelo local)
"""

import os
import json
import sqlite3
import requests
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from pathlib import Path

app = Flask(__name__)
CORS(app)

# ── Configuração ──────────────────────────────────────────────
BASE_DIR     = Path(__file__).parent.parent
DB_PATH      = BASE_DIR / "data" / "george.db"
PROMPT_PATH  = BASE_DIR / "prompts" / "george_system.txt"
OLLAMA_URL   = "http://localhost:11434/api/chat"
MODEL        = "llama3.1:8b"          # troque aqui se mudar de modelo

# ── Banco de dados ────────────────────────────────────────────
def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    # Histórico de conversas com George
    c.execute("""
        CREATE TABLE IF NOT EXISTS historico (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            role      TEXT NOT NULL,
            content   TEXT NOT NULL,
            criado_em TEXT NOT NULL
        )
    """)

    # Clientes / leads
    c.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            nome         TEXT NOT NULL,
            telefone     TEXT,
            status       TEXT DEFAULT 'lead',
            ultima_msg   TEXT,
            atualizado_em TEXT
        )
    """)

    conn.commit()
    conn.close()

def get_historico(limite=20):
    """Retorna as últimas N mensagens do histórico para manter contexto."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT role, content FROM historico ORDER BY id DESC LIMIT ?",
        (limite,)
    )
    rows = c.fetchall()
    conn.close()
    # Inverte para ordem cronológica
    return [{"role": r[0], "content": r[1]} for r in reversed(rows)]

def salvar_mensagem(role, content):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "INSERT INTO historico (role, content, criado_em) VALUES (?, ?, ?)",
        (role, content, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()

def carregar_system_prompt():
    if PROMPT_PATH.exists():
        return PROMPT_PATH.read_text(encoding="utf-8")
    return "Você é George, assistente pessoal de Rondineli da NetoNerd."

# ── Ollama ────────────────────────────────────────────────────
def chamar_ollama(mensagens):
    """Chama a API local do Ollama e retorna a resposta."""
    payload = {
        "model": MODEL,
        "messages": mensagens,
        "stream": False
    }
    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=120)
        resp.raise_for_status()
        data = resp.json()
        return data["message"]["content"]
    except requests.exceptions.ConnectionError:
        return "❌ Ollama não está rodando. Abra o terminal e execute: ollama serve"
    except requests.exceptions.Timeout:
        return "⏳ O modelo demorou demais pra responder. Tente uma mensagem mais curta."
    except Exception as e:
        return f"❌ Erro inesperado: {str(e)}"

# ── Rotas ─────────────────────────────────────────────────────
@app.route("/ping", methods=["GET"])
def ping():
    """Health check — frontend usa pra saber se o backend tá vivo."""
    return jsonify({"status": "ok", "modelo": MODEL})

@app.route("/chat", methods=["POST"])
def chat():
    """Endpoint principal de chat."""
    data    = request.json or {}
    usuario = data.get("mensagem", "").strip()

    if not usuario:
        return jsonify({"erro": "Mensagem vazia"}), 400

    # Monta o histórico com system prompt
    system  = carregar_system_prompt()
    history = get_historico(limite=20)

    mensagens = [{"role": "system", "content": system}] + history
    mensagens.append({"role": "user", "content": usuario})

    # Chama o modelo
    resposta = chamar_ollama(mensagens)

    # Salva no histórico
    salvar_mensagem("user", usuario)
    salvar_mensagem("assistant", resposta)

    return jsonify({"resposta": resposta})

@app.route("/historico", methods=["GET"])
def ver_historico():
    """Retorna o histórico completo para exibir na interface."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT role, content, criado_em FROM historico ORDER BY id ASC")
    rows = c.fetchall()
    conn.close()
    return jsonify([
        {"role": r[0], "content": r[1], "criado_em": r[2]} for r in rows
    ])

@app.route("/historico", methods=["DELETE"])
def limpar_historico():
    """Limpa o histórico (nova conversa)."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute("DELETE FROM historico")
    conn.commit()
    conn.close()
    return jsonify({"status": "limpo"})

@app.route("/status-ollama", methods=["GET"])
def status_ollama():
    """Verifica se o Ollama está respondendo."""
    try:
        resp = requests.get("http://localhost:11434/api/tags", timeout=5)
        modelos = [m["name"] for m in resp.json().get("models", [])]
        return jsonify({"online": True, "modelos": modelos})
    except Exception:
        return jsonify({"online": False, "modelos": []})

# ── Inicialização ─────────────────────────────────────────────
if __name__ == "__main__":
    init_db()
    print("╔══════════════════════════════════╗")
    print("║   George - NetoNerd  v2.0        ║")
    print("║   Backend rodando em :5000       ║")
    print("╚══════════════════════════════════╝")
    app.run(host="127.0.0.1", port=5000, debug=False)
