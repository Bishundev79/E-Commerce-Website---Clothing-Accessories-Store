#!/bin/bash

# Professional E-Commerce Platform Setup Script
echo "🚀 Setting up Professional E-Commerce Platform..."

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
    
    print_success "Docker and Docker Compose are installed"
}

# Check if Node.js is installed (for local development)
check_nodejs() {
    if command -v node &> /dev/null; then
        NODE_VERSION=$(node --version)
        print_success "Node.js is installed: $NODE_VERSION"
    else
        print_warning "Node.js is not installed. Required for local frontend development."
    fi
}

# Check if Python is installed (for local development)
check_python() {
    if command -v python3 &> /dev/null; then
        PYTHON_VERSION=$(python3 --version)
        print_success "Python is installed: $PYTHON_VERSION"
    else
        print_warning "Python 3 is not installed. Required for local backend development."
    fi
}

# Setup environment files
setup_env_files() {
    print_status "Setting up environment files..."
    
    # Backend environment
    if [ ! -f "backend/.env" ]; then
        cp backend/.env.example backend/.env
        print_success "Created backend/.env from template"
        print_warning "Please edit backend/.env with your configuration"
    else
        print_warning "backend/.env already exists"
    fi
    
    # Frontend environment
    if [ ! -f "frontend/.env" ]; then
        cat > frontend/.env << EOF
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_ENVIRONMENT=development
EOF
        print_success "Created frontend/.env"
    else
        print_warning "frontend/.env already exists"
    fi
}

# Create necessary directories
create_directories() {
    print_status "Creating necessary directories..."
    
    mkdir -p backend/static
    mkdir -p backend/media
    mkdir -p logs
    
    print_success "Directories created"
}

# Setup Docker development environment
setup_docker_dev() {
    print_status "Setting up Docker development environment..."
    
    # Build and start services
    docker-compose up -d mongodb redis
    
    print_success "Database services started"
    print_status "MongoDB: localhost:27017"
    print_status "Redis: localhost:6379"
}

# Setup local development environment
setup_local_dev() {
    print_status "Setting up local development environment..."
    
    # Backend setup
    if [ -d "backend/venv" ]; then
        print_warning "Virtual environment already exists"
    else
        print_status "Creating Python virtual environment..."
        cd backend
        python3 -m venv venv
        source venv/bin/activate
        pip install -r requirements.txt
        cd ..
        print_success "Backend virtual environment created"
    fi
    
    # Frontend setup
    if [ -d "frontend/node_modules" ]; then
        print_warning "Frontend dependencies already installed"
    else
        if command -v npm &> /dev/null; then
            print_status "Installing frontend dependencies..."
            cd frontend
            npm install
            cd ..
            print_success "Frontend dependencies installed"
        else
            print_warning "npm not found. Skipping frontend setup."
        fi
    fi
}

# Test backend setup
test_backend() {
    print_status "Testing backend setup..."
    
    cd backend
    source venv/bin/activate 2>/dev/null || true
    
    # Test Django configuration
    if python manage.py check --deploy 2>/dev/null; then
        print_success "Django configuration is valid"
    else
        print_warning "Django configuration has issues. Check your settings."
    fi
    
    cd ..
}

# Display next steps
show_next_steps() {
    echo ""
    echo "🎉 Setup completed!"
    echo ""
    echo "📋 Next Steps:"
    echo ""
    echo "1. 🔧 Configure your environment:"
    echo "   - Edit backend/.env with your database and email settings"
    echo "   - Update frontend/.env if needed"
    echo ""
    echo "2. 🚀 Start the application:"
    echo ""
    echo "   Option A - Docker (Recommended):"
    echo "   docker-compose up -d"
    echo ""
    echo "   Option B - Local Development:"
    echo "   # Terminal 1 - Backend"
    echo "   cd backend"
    echo "   source venv/bin/activate"
    echo "   python manage.py runserver"
    echo ""
    echo "   # Terminal 2 - Frontend"
    echo "   cd frontend"
    echo "   npm start"
    echo ""
    echo "3. 🌐 Access the application:"
    echo "   - Frontend: http://localhost:3000"
    echo "   - Backend API: http://localhost:8000"
    echo "   - API Docs: http://localhost:8000/api/docs/"
    echo ""
    echo "4. 👤 Create admin user:"
    echo "   cd backend"
    echo "   source venv/bin/activate"
    echo "   python manage.py createsuperuser"
    echo ""
    echo "📚 Documentation:"
    echo "   - README.md - Complete setup guide"
    echo "   - project_structure.md - Architecture overview"
    echo "   - API Documentation: http://localhost:8000/api/docs/"
    echo ""
    echo "🆘 Need help? Check the README.md or create an issue."
    echo ""
}

# Main setup process
main() {
    echo "🏪 Professional E-Commerce Platform Setup"
    echo "=========================================="
    echo ""
    
    # System checks
    print_status "Checking system requirements..."
    check_docker
    check_nodejs
    check_python
    echo ""
    
    # Setup process
    setup_env_files
    create_directories
    
    # Ask user for setup preference
    echo ""
    echo "Choose setup option:"
    echo "1) Docker development (Recommended)"
    echo "2) Local development"
    echo "3) Both"
    read -p "Enter your choice (1-3): " choice
    
    case $choice in
        1)
            setup_docker_dev
            ;;
        2)
            setup_local_dev
            test_backend
            ;;
        3)
            setup_docker_dev
            setup_local_dev
            test_backend
            ;;
        *)
            print_error "Invalid choice. Please run the script again."
            exit 1
            ;;
    esac
    
    show_next_steps
}

# Run main function
main "$@"
