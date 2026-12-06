FROM python:3.12-slim

WORKDIR /app

# Compiler only while installing: biopython 1.81 has no Python 3.12 wheel for ARM (e.g. Apple Silicon)
COPY pyproject.toml requirements.txt LICENSE README.md ./
COPY src ./src
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && pip install --no-cache-dir -r requirements.txt \
    && apt-get purge -y build-essential \
    && apt-get autoremove -y \
    && rm -rf /var/lib/apt/lists/*

COPY .streamlit ./.streamlit
COPY apps ./apps

RUN mkdir -p apps/structures/data && useradd --create-home plumb && chown -R plumb /app
USER plumb
ENV PLUMB_DATA_DIR=/home/plumb/.plumb/data

EXPOSE 8501
# Hosts such as Render set PORT; locally it is 8501
HEALTHCHECK CMD python -c "import os, urllib.request; urllib.request.urlopen('http://localhost:' + os.environ.get('PORT', '8501') + '/_stcore/health')"
CMD python -m streamlit run apps/structures/app.py --server.port=${PORT:-8501} --server.address=0.0.0.0
