FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
COPY spacy_models/ /tmp/spacy_models/
RUN pip install /tmp/spacy_models/*.whl && rm -rf /tmp/spacy_models
    
COPY . .

CMD ["gunicorn", "-w", "1", "-b", "0.0.0.0:5000", "--timeout", "300", "wsgi:app"]
