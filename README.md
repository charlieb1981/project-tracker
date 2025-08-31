# 📊 Project Tracker - Personal Project Management System

A command-line project management system that helps developers stay focused, avoid duplicate work, and track progress across multiple coding projects.

## 🚀 Features

- **Smart Duplicate Detection**: Automatically detects similar projects before you create duplicates
- **Session Tracking**: Track time spent on each project with work sessions
- **Interactive Check-in**: Start each coding session with a guided check-in
- **Stale Project Alerts**: Get reminded about projects that need attention
- **Progress Tracking**: Monitor completion percentage and next steps
- **SQLite Database**: All data stored locally in a lightweight database

## 📸 Screenshot

```
╔══════════════════════════════════════════════════════════╗
║           🚀 WORK SESSION CHECK-IN SYSTEM                ║
╚══════════════════════════════════════════════════════════╝

📊 CURRENT STATUS:
  • Active Projects: 5
  • Completed: 1
  • Total Sessions: 12

🎯 WHAT WOULD YOU LIKE TO WORK ON?
----------------------------------------
  1. Personal Project Management System [90%] ⭐⭐⭐⭐⭐
     → Create aliases and test the workflow
  2. Electrical Estimator File Automation [80%] ⭐⭐⭐⭐
     → Set up Google Drive credentials
```

## 🛠️ Installation

### Prerequisites
- Python 3.7+
- SQLite3 (included with Python)

### Quick Setup

1. Clone the repository:
```bash
git clone https://github.com/charlieb1981/project-tracker.git
cd project-tracker
```

2. Run the setup script:
```bash
chmod +x setup.sh
./setup.sh
```

3. Restart your terminal or run:
```bash
source ~/.project_aliases
```

## 📖 Usage

### Start a work session
```bash
work
# or
checkin
```

### Quick status check
```bash
project-status
```

### Add a new project
```bash
project-add --name "My New Project" --desc "Description" --location "~/path/to/project"
```

### Search for projects
```bash
project-search --query "web scraper"
```

### End a work session
```bash
endwork --id [session_id] --work "what you accomplished"
```

## 🎯 Core Commands

| Command | Description |
|---------|-------------|
| `work` | Interactive session starter with project selection |
| `project-status` | Quick overview of all projects |
| `projects` | List all active projects |
| `project-search` | Search projects by name or description |
| `endwork` | End current work session with notes |

## 💡 Key Features Explained

### Duplicate Detection
When creating a new project, the system automatically searches for similar existing projects and shows percentage matches:
```
⚠️  Found similar existing projects:
  - Web Scraper for News Sites (75% match)
  - Python Web Scraper (60% match)
Continue adding new project? (y/n):
```

### Session Tracking
Every work session is tracked with:
- Start/end times
- Duration in minutes
- Work accomplished
- Files created/modified
- Productivity rating

### Stale Project Management
Projects not touched in 14+ days are flagged:
- Review during check-in
- Archive old projects
- Resume forgotten work

## 🗂️ Database Schema

The system uses SQLite with three main tables:
- **projects**: Project details, status, completion
- **sessions**: Work session history
- **ideas**: Quick idea capture (coming soon)

## 🤝 Contributing

This is a personal project, but suggestions are welcome! Feel free to:
- Report bugs
- Suggest features
- Share your modifications

## 📄 License

MIT License - feel free to use and modify for your own needs.

## 🙏 Acknowledgments

Built with assistance from Claude (Anthropic) to solve the common problem of starting too many projects and forgetting about existing ones.

## 📞 Contact

**Charlie Burnette**
- GitHub: [@charlieb1981](https://github.com/charlieb1981)
- Project: [github.com/charlieb1981/project-tracker](https://github.com/charlieb1981/project-tracker)

---

*"The goal is to finish projects, not start new ones!"*