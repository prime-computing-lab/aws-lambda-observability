#!/bin/bash
set -e

# Directory for the layer content
LAYER_DIR="lambda/layers/powertools"

# Clean previous build
rm -rf "$LAYER_DIR/python"

# Create python directory (Lambda requires libraries to be in a 'python' subdirectory)
mkdir -p "$LAYER_DIR/python"

# Install dependencies
echo "Installing dependencies from $LAYER_DIR/requirements.txt..."
# Using ARM64 architecture and Python 3.12 to match the Lambda runtime in our stacks
pip install -r "$LAYER_DIR/requirements.txt" -t "$LAYER_DIR/python" --platform manylinux2014_aarch64 --implementation cp --python-version 3.12 --only-binary=:all: --upgrade

echo "Layer dependencies installed in $LAYER_DIR/python"
echo "You can now deploy with CDK."
