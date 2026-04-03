#!/bin/bash
# Install CPU-only torch first (smaller, fits in Render free 512MB RAM)
pip install torch==2.1.0 --index-url https://download.pytorch.org/whl/cpu
# Install everything else
pip install -r requirements.txt
# Download NLTK data
python -c "import nltk; nltk.download('vader_lexicon', quiet=True); nltk.download('stopwords', quiet=True); nltk.download('punkt', quiet=True)"
echo "Build complete"