# George 2.0 — NetoNerd Assistant

Copiloto pessoal de vendas e assistente da NetoNerd.
Roda 100% local, sem pagar API.

## Instalação rápida

### 1. Pré-requisitos
- Python 3.10+ → https://python.org
- Ollama instalado e com o modelo baixado:
  ```
  ollama pull llama3.1:8b
  ```

### 2. Instalar dependências Python
```bash
pip install -r requirements.txt
```

### 3. Rodar o George
Dê duplo clique em `iniciar_george.bat`

Ou manualmente:
```bash
# Terminal 1 — backend
python backend/george.py

# Depois abre frontend/index.html no navegador
```

## Subir com o Windows automaticamente

1. Pressione `Win + R` → digite `shell:startup` → Enter
2. Crie um atalho do `iniciar_george.bat` nessa pasta
3. Pronto — George sobe junto com o Windows

## Estrutura

```
george/
├── backend/
│   └── george.py          # API Flask + integração Ollama
├── frontend/
│   └── index.html         # Interface desktop
├── data/
│   └── george.db          # Histórico e clientes (criado automaticamente)
├── prompts/
│   └── george_system.txt  # Personalidade e instruções do George
├── training/              # Cole aqui conversas exportadas do WhatsApp
├── iniciar_george.bat     # Inicializador Windows
└── requirements.txt
```

## Customizar o George

Edite `prompts/george_system.txt` para:
- Ajustar a personalidade
- Adicionar seus serviços e preços
- Incluir exemplos de conversas que fecharam venda

## Trocar de modelo

Edite `backend/george.py`, linha:
```python
MODEL = "llama3.1:8b"
```

Outros modelos disponíveis (veja `ollama list`):
- `mistral:7b` — ótimo para português
- `llama3.2:3b` — mais leve e rápido
- `phi3.5` — equilibrado

## Quando tiver budget para API paga

Substitua a função `chamar_ollama()` em `backend/george.py`
por uma chamada à API da Anthropic/OpenAI.
Uma linha de mudança, o resto fica igual.
