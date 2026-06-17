FROM python:3.11-slim

WORKDIR /app

# Instalar dependências do sistema necessárias para compilação
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copiar e instalar dependências Python antes do código-fonte
# (aproveita o cache de layers do Docker)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar o código-fonte
COPY . .

# Expor a porta da API
EXPOSE 8000

# PYTHONPATH aponta para /app, onde main.py está na raiz
ENV PYTHONPATH=/app

# Entrypoint: main.py na raiz do projeto
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
