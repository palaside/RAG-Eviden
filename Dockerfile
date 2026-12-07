FROM node:20-bookworm-slim

ENV DEBIAN_FRONTEND=noninteractive \
    NODE_ENV=production \
    HOST=0.0.0.0 \
    PORT=3333 \
    PYTHON_BIN=python3 \
    CHROME_BIN=/usr/bin/chromium \
    PYTHONUNBUFFERED=1

# Install Python 3, Chromium (headless PDF), Tesseract Thai OCR fallback, and Thai fonts
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3 \
    python3-pip \
    chromium \
    tesseract-ocr \
    tesseract-ocr-tha \
    fonts-tlwg \
    fonts-noto-core \
    fontconfig \
    ca-certificates \
    && ln -sf /usr/bin/python3 /usr/bin/python \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install minimal Python forensic runtime packages
COPY requirements.docker.txt ./
RUN pip3 install --no-cache-dir --break-system-packages -r requirements.docker.txt

# Copy bundled Thai Sarabun fonts to system font cache so Chromium renders zero Type3/tofu
COPY fonts/ /usr/share/fonts/truetype/sarabun/
COPY fonts/ ./fonts/
RUN fc-cache -f

# Copy core Node + Python runtime & court styles
COPY package.json package-lock.json* ./
COPY server.js index.html LOGO.png ./
COPY flow12_pipeline_engine.py build_knowledge_chat1_dicut.py place_chat1_on_a4_canvas.py ./
COPY Knowledge/V1_Set1_1-100/binder.css ./Knowledge/V1_Set1_1-100/binder.css
COPY EDOK_NUI/digital_evidence_logo.svg ./EDOK_NUI/digital_evidence_logo.svg

RUN mkdir -p /app/Knowledge/LIVE_CASES

EXPOSE 3333
CMD ["node", "server.js"]
