FROM python:3.11-slim

WORKDIR /app

# Bağımlılıkları kopyala ve yükle
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Tüm proje dosyalarını kopyala
COPY . .

# Web paneli portu
EXPOSE 5000

ENV PORT=5000

# Varsayılan olarak Web API/UI çalıştır
CMD ["python", "main.py", "--web"]
