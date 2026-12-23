# The app only. Ollama runs on the host, where it can use the GPU.
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
# CPU build of torch first: the default Linux build adds several GB of CUDA libraries
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu \
 && pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8501
# Build the index on first start if it was not built before
CMD ["sh", "-c", "test -f Data/vector_store/chunks.json || python rag.py; exec streamlit run app.py --server.address=0.0.0.0 --server.port=8501"]
