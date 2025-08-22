#!/bin/bash

# Colors for terminal output
GREEN="\033[0;32m"
YELLOW="\033[1;33m"
BLUE="\033[0;34m"
RED="\033[0;31m"
NC="\033[0m" # No Color

echo -e "${BLUE}===== Samsung EnnovateX AI Platform =====${NC}"

# Function to check if a command exists
command_exists() {
  command -v "$1" >/dev/null 2>&1
}

# Check for required tools
echo -e "${YELLOW}Checking dependencies...${NC}"

if ! command_exists python3; then
  echo -e "${RED}Error: Python 3 is not installed. Please install Python 3 and try again.${NC}"
  exit 1
fi

if ! command_exists pip; then
  echo -e "${RED}Error: pip is not installed. Please install pip and try again.${NC}"
  exit 1
fi

if ! command_exists npm; then
  echo -e "${YELLOW}Warning: npm is not installed. Frontend will not be available.${NC}"
  FRONTEND_AVAILABLE=false
else
  FRONTEND_AVAILABLE=true
fi

if ! command_exists docker; then
  echo -e "${YELLOW}Warning: Docker is not installed. Docker deployment will not be available.${NC}"
  DOCKER_AVAILABLE=false
else
  DOCKER_AVAILABLE=true
fi

# Initialize project structure
echo -e "${YELLOW}Initializing project structure...${NC}"
python3 init_project.py

# Setup backend
echo -e "${YELLOW}Setting up backend...${NC}"
cd backend

# Check if requirements.txt exists, if not create a basic one
if [ ! -f "requirements.txt" ]; then
  echo -e "${YELLOW}Creating requirements.txt...${NC}"
  cat > requirements.txt << 'EOF'
fastapi==0.95.0
uvicorn==0.21.1
python-dotenv==1.0.0
pydantic==1.10.7
torch==2.0.0
transformers==4.28.1
pillow==9.5.0
python-multipart==0.0.6
numpy==1.24.2
pandas==2.0.0
matplotlib==3.7.1
seaborn==0.12.2
requests==2.28.2
tqdm==4.65.0
EOF
fi

# Install backend dependencies
echo -e "${YELLOW}Installing backend dependencies...${NC}"
pip install -r requirements.txt

# Return to project root
cd ..

# Setup frontend if available
if [ "$FRONTEND_AVAILABLE" = true ]; then
  echo -e "${YELLOW}Setting up frontend...${NC}"
  cd frontend
  
  # Check if package.json exists, if not create a basic one
  if [ ! -f "package.json" ]; then
    echo -e "${YELLOW}Creating package.json...${NC}"
    cat > package.json << 'EOF'
{
  "name": "samsung-ennovatex-ai-frontend",
  "version": "0.1.0",
  "private": true,
  "dependencies": {
    "@testing-library/jest-dom": "^5.16.5",
    "@testing-library/react": "^13.4.0",
    "@testing-library/user-event": "^13.5.0",
    "axios": "^1.3.5",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-router-dom": "^6.10.0",
    "react-scripts": "5.0.1",
    "web-vitals": "^2.1.4"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test",
    "eject": "react-scripts eject"
  },
  "eslintConfig": {
    "extends": [
      "react-app",
      "react-app/jest"
    ]
  },
  "browserslist": {
    "production": [
      ">0.2%",
      "not dead",
      "not op_mini all"
    ],
    "development": [
      "last 1 chrome version",
      "last 1 firefox version",
      "last 1 safari version"
    ]
  },
  "devDependencies": {
    "tailwindcss": "^3.3.1",
    "postcss": "^8.4.21",
    "autoprefixer": "^10.4.14"
  }
}
EOF
  fi
  
  # Check if tailwind.config.js exists, if not create it
  if [ ! -f "tailwind.config.js" ]; then
    echo -e "${YELLOW}Creating tailwind.config.js...${NC}"
    cat > tailwind.config.js << 'EOF'
module.exports = {
  content: [
    "./src/**/*.{js,jsx,ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        samsung: {
          blue: '#1428a0',
          lightBlue: '#75b6e7',
          darkBlue: '#0c1a5f',
          black: '#000000',
          gray: '#f5f5f7',
          darkGray: '#4d4d4d',
        },
      },
      fontFamily: {
        samsung: ['SamsungOne', 'sans-serif'],
        samsungSharp: ['SamsungSharp', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
EOF
  fi
  
  # Check if postcss.config.js exists, if not create it
  if [ ! -f "postcss.config.js" ]; then
    echo -e "${YELLOW}Creating postcss.config.js...${NC}"
    cat > postcss.config.js << 'EOF'
module.exports = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
EOF
  fi
  
  # Install frontend dependencies
  echo -e "${YELLOW}Installing frontend dependencies...${NC}"
  npm install
  
  # Return to project root
  cd ..
fi

# Start services based on user choice
echo -e "${GREEN}Setup complete!${NC}"
echo -e "${BLUE}What would you like to do?${NC}"
echo "1. Start backend server"
if [ "$FRONTEND_AVAILABLE" = true ]; then
  echo "2. Start frontend development server"
fi
if [ "$DOCKER_AVAILABLE" = true ]; then
  echo "3. Start with Docker Compose (both backend and frontend)"
fi
echo "4. Run backend tests"
echo "5. Exit"

read -p "Enter your choice (1-5): " choice

case $choice in
  1)
    echo -e "${YELLOW}Starting backend server...${NC}"
    cd backend
    python3 run.py
    ;;
  2)
    if [ "$FRONTEND_AVAILABLE" = true ]; then
      echo -e "${YELLOW}Starting frontend development server...${NC}"
      cd frontend
      npm start
    else
      echo -e "${RED}Frontend is not available. Please install npm and try again.${NC}"
    fi
    ;;
  3)
    if [ "$DOCKER_AVAILABLE" = true ]; then
      echo -e "${YELLOW}Starting services with Docker Compose...${NC}"
      docker-compose up --build
    else
      echo -e "${RED}Docker is not available. Please install Docker and try again.${NC}"
    fi
    ;;
  4)
    echo -e "${YELLOW}Running backend tests...${NC}"
    cd backend
    python3 test_api.py
    ;;
  5)
    echo -e "${GREEN}Exiting. Have a nice day!${NC}"
    exit 0
    ;;
  *)
    echo -e "${RED}Invalid choice. Exiting.${NC}"
    exit 1
    ;;
esac

echo -e "${GREEN}Done!${NC}"
