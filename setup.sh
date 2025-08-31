#!/bin/bash

# Setup script for Project Management System

echo "Setting up Project Management System..."

# Make scripts executable
chmod +x *.py

# Create aliases file
cat > ~/.project_aliases << 'EOF'
# Project Management Aliases
alias work="python3 ~/Development/project-tracker/session_start.py"
alias checkin="python3 ~/Development/project-tracker/session_start.py"
alias endwork="python3 ~/Development/project-tracker/session_end.py"
alias projects="python3 ~/Development/project-tracker/project_manager.py list"
alias project-search="python3 ~/Development/project-tracker/project_manager.py search --query"
alias project-add="python3 ~/Development/project-tracker/project_manager.py add --name"
alias project-status="python3 ~/Development/project-tracker/project_manager.py check"
EOF

# Add to shell config
if [ -f ~/.zshrc ]; then
    echo "Adding to ~/.zshrc..."
    echo "" >> ~/.zshrc
    echo "# Project Management System" >> ~/.zshrc
    echo "source ~/.project_aliases" >> ~/.zshrc
elif [ -f ~/.bashrc ]; then
    echo "Adding to ~/.bashrc..."
    echo "" >> ~/.bashrc
    echo "# Project Management System" >> ~/.bashrc
    echo "source ~/.project_aliases" >> ~/.bashrc
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "Available commands:"
echo "  work/checkin  - Start your work session with interactive check-in"
echo "  projects      - List all active projects"
echo "  project-status - Quick status check"
echo "  endwork       - End current work session"
echo ""
echo "Restart your terminal or run: source ~/.project_aliases"
echo ""