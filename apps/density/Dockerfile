# 2026-12-12	ralcraft	FATHOM image; copies only its own app
# 2026-12-12	ralcraft	Python 3.13, matching the tested environment
# 2026-12-12	ralcraft	Build date written for the header stamp
# Build from the plumb folder: docker build -f apps/density/Dockerfile -t fathom .
FROM python:3.13-slim

WORKDIR /app

COPY pyproject.toml LICENSE README.md ./
COPY src ./src
RUN pip install --no-cache-dir ".[app]"

COPY apps/density ./apps/density

RUN date -u '+%Y-%m-%d %H:%M UTC' > /app/BUILD_DATE
RUN useradd --create-home fathom && chown -R fathom /app
USER fathom
ENV PLUMB_DATA_DIR=/home/fathom/.plumb/data
# Streamlit reads the theme from .streamlit in the folder it runs from
WORKDIR /app/apps/density

EXPOSE 8501
# Hosts such as Render set PORT; locally it is 8501
HEALTHCHECK CMD python -c "import os, urllib.request; urllib.request.urlopen('http://localhost:' + os.environ.get('PORT', '8501') + '/_stcore/health')"
CMD python -m streamlit run app.py --server.port=${PORT:-8501} --server.address=0.0.0.0
