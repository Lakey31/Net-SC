#!/data/data/com.termux/files/usr/bin/bash
#
# Network Scanner Mobile Edition - Installation Script
# Automated setup for Android Termux
#
# Usage: bash install.sh
#

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${CYAN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║  Network Scanner Mobile Edition - Installation Script     ║${NC}"
echo -e "${CYAN}║  Optimized for Android Termux                              ║${NC}"
echo -e "${CYAN}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""

# Check if running in Termux
if [[ ! "$PREFIX" == *"com.termux"* ]]; then
    echo -e "${YELLOW}⚠ Warning: This script is designed for Termux${NC}"
    echo -e "${YELLOW}  It may not work correctly on other systems${NC}"
    echo ""
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Step 1: Update package lists
echo -e "${CYAN}[1/6] Updating Termux packages...${NC}"
if pkg update -y; then
    echo -e "${GREEN}✓ Package lists updated${NC}"
else
    echo -e "${RED}✗ Failed to update packages${NC}"
    exit 1
fi
echo ""

# Step 2: Install Python if not present
echo -e "${CYAN}[2/6] Checking Python installation...${NC}"
if command -v python &> /dev/null; then
    PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
    echo -e "${GREEN}✓ Python ${PYTHON_VERSION} already installed${NC}"
else
    echo "Installing Python..."
    if pkg install python -y; then
        echo -e "${GREEN}✓ Python installed successfully${NC}"
    else
        echo -e "${RED}✗ Failed to install Python${NC}"
        exit 1
    fi
fi
echo ""

# Step 3: Upgrade pip
echo -e "${CYAN}[3/6] Upgrading pip...${NC}"
if python -m pip install --upgrade pip; then
    echo -e "${GREEN}✓ pip upgraded${NC}"
else
    echo -e "${YELLOW}⚠ pip upgrade failed (may not be critical)${NC}"
fi
echo ""

# Step 4: Install Python dependencies
echo -e "${CYAN}[4/6] Installing Python dependencies...${NC}"
echo "This may take a few minutes on mobile..."

if [ -f "requirements.txt" ]; then
    if python -m pip install -r requirements.txt; then
        echo -e "${GREEN}✓ Dependencies installed successfully${NC}"
    else
        echo -e "${RED}✗ Failed to install some dependencies${NC}"
        echo -e "${YELLOW}Trying individual installation...${NC}"
        
        # Try installing individually
        python -m pip install httpx || echo -e "${RED}✗ httpx installation failed${NC}"
        python -m pip install psutil || echo -e "${RED}✗ psutil installation failed${NC}"
    fi
else
    echo -e "${YELLOW}⚠ requirements.txt not found, installing manually${NC}"
    python -m pip install httpx psutil
fi
echo ""

# Step 5: Create results directory
echo -e "${CYAN}[5/6] Setting up directories...${NC}"
mkdir -p scan_results
mkdir -p ~/.config/network_scanner
echo -e "${GREEN}✓ Directories created${NC}"
echo ""

# Step 6: Check for Termux:API
echo -e "${CYAN}[6/6] Checking for Termux:API...${NC}"
if command -v termux-battery-status &> /dev/null; then
    echo -e "${GREEN}✓ Termux:API is installed${NC}"
else
    echo -e "${YELLOW}⚠ Termux:API not found${NC}"
    echo -e "${YELLOW}  Battery monitoring will not be available${NC}"
    echo -e "${YELLOW}  To install: pkg install termux-api${NC}"
    echo -e "${YELLOW}  Also install Termux:API app from F-Droid${NC}"
fi
echo ""

# Verify installation
echo -e "${CYAN}Verifying installation...${NC}"
if python -c "import httpx, psutil" 2>/dev/null; then
    echo -e "${GREEN}✓ All required modules are importable${NC}"
else
    echo -e "${RED}✗ Some modules failed to import${NC}"
    echo -e "${YELLOW}The scanner may not work correctly${NC}"
fi
echo ""

# Check if main.py exists
if [ -f "main.py" ]; then
    echo -e "${GREEN}✓ main.py found${NC}"
else
    echo -e "${RED}✗ main.py not found in current directory${NC}"
    echo -e "${YELLOW}Make sure you're in the scanner directory${NC}"
fi
echo ""

# Final message
echo -e "${GREEN}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║              Installation Complete!                        ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${CYAN}To start the scanner, run:${NC}"
echo -e "${YELLOW}  python main.py${NC}"
echo ""
echo -e "${CYAN}For help and documentation, see:${NC}"
echo -e "${YELLOW}  README.md${NC}"
echo ""
echo -e "${CYAN}Quick tips:${NC}"
echo -e "  • Start with HTTP checks (option 1) to test the scanner"
echo -e "  • Use Light profile on cellular data"
echo -e "  • Asyncio engine is recommended for most tasks"
echo -e "  • Check battery level before long scans"
echo ""
echo -e "${GREEN}Happy scanning! 🚀${NC}"
echo ""