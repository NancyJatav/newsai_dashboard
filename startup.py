"""
startup.py — Run once on Railway to download NLTK data
Railway calls this before starting the main app via nixpacks
"""
import nltk
import os

print("Downloading NLTK data...")
nltk.download('vader_lexicon', quiet=False)
nltk.download('stopwords',    quiet=False)
nltk.download('punkt',        quiet=False)
print("NLTK data ready.")