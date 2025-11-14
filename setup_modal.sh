#!/bin/bash
# Setup script for Modal.com configuration

echo "=========================================="
echo "Modal.com Setup for Indian Recipe LLM"
echo "=========================================="
echo ""

# Check if modal is installed
if ! command -v modal &> /dev/null
then
    echo "Modal CLI not found. Installing..."
    pip install modal
else
    echo "✓ Modal CLI is already installed"
fi

echo ""
echo "Step 1: Authenticate with Modal"
echo "---------------------------------------"
echo "This will open a browser window to authenticate."
read -p "Press Enter to continue..."
modal token new

echo ""
echo "✓ Setup complete!"
echo ""
echo "Note: Using NousResearch/Llama-3.2-1B (no token required)"
echo ""
echo "Next steps:"
echo "1. Run: python prepare_data.py"
echo "2. Run: modal run train_modal.py"
echo "3. Run: modal deploy deploy_modal.py"
echo ""
echo "=========================================="

