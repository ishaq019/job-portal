#!/usr/bin/env python3
"""
Installation script for ML dependencies
Run this after installing the basic requirements.txt
"""

import subprocess
import sys
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_command(command):
    """Run a command and handle errors."""
    try:
        logger.info(f"Running: {command}")
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        logger.info(f"Success: {result.stdout}")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Error running {command}: {e.stderr}")
        return False

def install_spacy_model():
    """Install spaCy English model."""
    logger.info("Installing spaCy English model...")
    return run_command("python -m spacy download en_core_web_sm")

def download_nltk_data():
    """Download required NLTK data."""
    logger.info("Downloading NLTK data...")
    import nltk
    try:
        nltk.download('punkt')
        nltk.download('stopwords')
        nltk.download('wordnet')
        nltk.download('averaged_perceptron_tagger')
        return True
    except Exception as e:
        logger.error(f"Failed to download NLTK data: {e}")
        return False

def create_directories():
    """Create required directories."""
    directories = [
        'ml_models',
        'chroma_db',
        'uploads/resumes',
        'uploads/company_logos',
        'logs'
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        logger.info(f"Created directory: {directory}")

def test_imports():
    """Test if all ML libraries can be imported."""
    logger.info("Testing ML library imports...")
    
    test_imports = [
        'torch',
        'transformers',
        'sentence_transformers',
        'nltk',
        'spacy',
        'chromadb',
        'langchain',
        'sklearn',
        'numpy',
        'pandas'
    ]
    
    failed_imports = []
    
    for module in test_imports:
        try:
            __import__(module)
            logger.info(f"✓ {module} imported successfully")
        except ImportError as e:
            logger.error(f"✗ Failed to import {module}: {e}")
            failed_imports.append(module)
    
    if failed_imports:
        logger.error(f"Failed to import: {', '.join(failed_imports)}")
        return False
    
    logger.info("All ML libraries imported successfully!")
    return True

def main():
    """Main installation function."""
    logger.info("Starting ML dependencies installation...")
    
    # Create directories
    create_directories()
    
    # Install spaCy model
    if not install_spacy_model():
        logger.warning("spaCy model installation failed - will use basic tokenization")
    
    # Download NLTK data
    if not download_nltk_data():
        logger.warning("NLTK data download failed - some features may not work")
    
    # Test imports
    if test_imports():
        logger.info("✅ ML dependencies installation completed successfully!")
        logger.info("You can now start the FastAPI server with: uvicorn main:app --reload")
    else:
        logger.error("❌ Some ML dependencies failed to install properly")
        logger.error("Check the error messages above and install missing packages manually")
        sys.exit(1)

if __name__ == "__main__":
    main()
