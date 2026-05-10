#!/bin/bash
# Setup environment script

echo "Setting up GraphScholar environment..."

# Create virtual environment
python -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create necessary directories
mkdir -p data/raw/openalex
mkdir -p data/raw/arxiv
mkdir -p data/processed
mkdir -p data/embeddings
mkdir -p data/evaluation

echo "Environment setup complete!"
