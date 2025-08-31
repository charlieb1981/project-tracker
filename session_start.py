#!/usr/bin/env python3
"""
Interactive Session Starter
Helps you check in and choose what to work on
"""

import os
import sys
from pathlib import Path
from datetime import datetime
from project_manager import ProjectManager
import subprocess

class SessionStarter:
    def __init__(self):
        self.pm = ProjectManager()
        self.session_id = None
        self.current_project = None
    
    def clear_screen(self):
        """Clear the terminal screen."""
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def print_header(self, text: str):
        """Print a formatted header."""
        print("\n" + "=" * 60)
        print(f"  {text}")
        print("=" * 60)
    
    def check_in(self):
        """Main check-in workflow."""
        self.clear_screen()
        print("""
╔══════════════════════════════════════════════════════════╗
║           🚀 WORK SESSION CHECK-IN SYSTEM                ║
╚══════════════════════════════════════════════════════════╝
        """)
        
        # Get status report
        report = self.pm.quick_check_in()
        
        # Show unfinished sessions
        if report['unfinished_sessions']:
            print("\n⚠️  UNFINISHED SESSIONS DETECTED:")
            for i, session in enumerate(report['unfinished_sessions'], 1):
                start = datetime.fromisoformat(session['start_time'])
                duration = datetime.now() - start
                hours = int(duration.total_seconds() / 3600)
                print(f"  {i}. {session['project_name']} (started {hours}h ago)")
            
            choice = input("\nResume unfinished session? (number/n): ")
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(report['unfinished_sessions']):
                    session = report['unfinished_sessions'][idx]
                    self.resume_session(session)
                    return
        
        # Show main menu
        self.show_main_menu(report)
    
    def show_main_menu(self, report):
        """Display the main menu with project options."""
        print("\n📊 CURRENT STATUS:")
        print(f"  • Active Projects: {report['stats']['active']}")
        print(f"  • Completed: {report['stats']['completed']}")
        print(f"  • Total Sessions: {len(report['recent_sessions'])}")
        
        print("\n🎯 WHAT WOULD YOU LIKE TO WORK ON?")
        print("-" * 40)
        
        # Show active projects
        projects = report['active_projects'][:5]
        for i, proj in enumerate(projects, 1):
            completion = f"{proj['completion_percentage']}%" if proj['completion_percentage'] else "New"
            priority = "⭐" * proj['priority'] if proj['priority'] else ""
            print(f"  {i}. {proj['name']} [{completion}] {priority}")
            if proj['next_steps']:
                print(f"     → {proj['next_steps'][:60]}")
        
        # Show stale projects warning
        if report['stale_projects']:
            print(f"\n  ⏰ {len(report['stale_projects'])} projects need attention (>14 days)")
        
        print("\n" + "-" * 40)
        print("  N. Start NEW project")
        print("  S. SEARCH for a project")
        print("  L. LIST all projects")
        print("  I. Capture quick IDEA")
        print("  R. REVIEW stale projects")
        print("  Q. QUIT")
        
        choice = input("\nYour choice: ").strip().upper()
        
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(projects):
                self.start_project_session(projects[idx])
        elif choice == 'N':
            self.create_new_project()
        elif choice == 'S':
            self.search_projects()
        elif choice == 'L':
            self.list_all_projects()
        elif choice == 'I':
            self.capture_idea()
        elif choice == 'R':
            self.review_stale_projects()
        elif choice == 'Q':
            print("\n👋 See you next time!\n")
            sys.exit(0)
        else:
            print("\n❌ Invalid choice. Try again.")
            input("Press Enter to continue...")
            self.check_in()
    
    def start_project_session(self, project):
        """Start a work session for a project."""
        self.clear_screen()
        self.print_header(f"Starting: {project['name']}")
        
        # Show project details
        details = self.pm.get_project_details(project['id'])
        
        print(f"\n📁 Location: {details['location'] or 'Not specified'}")
        print(f"⏱️  Total time: {details['total_hours']:.1f} hours")
        print(f"📊 Completion: {details['completion_percentage'] or 0}%")
        
        if details['next_steps']:
            print(f"\n📝 Next Steps:\n   {details['next_steps']}")
        
        if details['blockers']:
            print(f"\n🚧 Blockers:\n   {details['blockers']}")
        
        # Recent sessions
        if details['sessions']:
            print("\n📅 Recent Sessions:")
            for session in details['sessions'][:3]:
                if session['work_done']:
                    print(f"  • {session['start_time'][:10]}: {session['work_done'][:60]}")
        
        print("\n" + "-" * 40)
        print("Actions:")
        print("  1. START working (opens project folder)")
        print("  2. UPDATE project details")
        print("  3. VIEW full history")
        print("  4. BACK to menu")
        
        choice = input("\nYour choice: ").strip()
        
        if choice == '1':
            self.begin_work(project)
        elif choice == '2':
            self.update_project_details(project['id'])
        elif choice == '3':
            self.view_project_history(project['id'])
        else:
            self.check_in()
    
    def begin_work(self, project):
        """Actually start working on the project."""
        # Start session
        self.session_id = self.pm.start_session(project['id'])
        self.current_project = project
        
        print(f"\n✅ Session started for: {project['name']}")
        print(f"   Session ID: #{self.session_id}")
        
        # Open project folder if it exists
        if project['location']:
            location = Path(project['location']).expanduser()
            if location.exists():
                print(f"\n📂 Opening project folder...")
                if sys.platform == 'darwin':  # macOS
                    subprocess.run(['open', str(location)])
                elif sys.platform.startswith('linux'):
                    subprocess.run(['xdg-open', str(location)])
                elif sys.platform == 'win32':
                    subprocess.run(['explorer', str(location)])
        
        print("\n" + "=" * 60)
        print("  🎯 YOU'RE NOW WORKING ON: " + project['name'])
        print("=" * 60)
        print("\nWhen you're done, run:")
        print(f"  python session_end.py --id {self.session_id}")
        print("\nGood luck! 💪\n")
    
    def create_new_project(self):
        """Create a new project interactively."""
        self.clear_screen()
        self.print_header("CREATE NEW PROJECT")
        
        print("\n📝 Enter project details:")
        name = input("  Project name: ").strip()
        if not name:
            print("❌ Name is required!")
            return
        
        # Check for similar projects first
        similar = self.pm.find_similar_projects(name, threshold=0.6)
        if similar:
            print(f"\n⚠️  Found similar projects:")
            for proj in similar[:3]:
                print(f"  • {proj['name']} ({proj['similarity']}% similar)")
            
            proceed = input("\nStill create new project? (y/n): ")
            if proceed.lower() != 'y':
                self.check_in()
                return
        
        desc = input("  Description: ").strip()
        location = input("  Project folder path: ").strip()
        priority = input("  Priority (1-5, default 3): ").strip()
        category = input("  Category (web/cli/data/etc): ").strip()
        
        # Create the project
        project_id = self.pm.add_project(
            name,
            description=desc,
            location=location,
            priority=int(priority) if priority.isdigit() else 3,
            category=category,
            status='active'
        )
        
        if project_id:
            print(f"\n✅ Created project #{project_id}: {name}")
            
            # Ask if they want to start working
            start = input("\nStart working on it now? (y/n): ")
            if start.lower() == 'y':
                project = self.pm.get_project_details(project_id)
                self.begin_work(project)
            else:
                self.check_in()
    
    def search_projects(self):
        """Search for projects."""
        self.clear_screen()
        self.print_header("SEARCH PROJECTS")
        
        query = input("\n🔍 Search for: ").strip()
        if not query:
            self.check_in()
            return
        
        # First try exact search
        results = self.pm.search_projects(query)
        
        # If no exact matches, try similarity search
        if not results:
            results = self.pm.find_similar_projects(query, threshold=0.4)
            if results:
                print(f"\n📋 Found {len(results)} similar projects:")
                for i, proj in enumerate(results[:10], 1):
                    sim = f"({proj['similarity']}% match)" if 'similarity' in proj else ""
                    print(f"  {i}. {proj['name']} {sim}")
                    if proj['description']:
                        print(f"     {proj['description'][:60]}")
        else:
            print(f"\n📋 Found {len(results)} projects:")
            for i, proj in enumerate(results[:10], 1):
                print(f"  {i}. {proj['name']}")
                if proj['description']:
                    print(f"     {proj['description'][:60]}")
        
        if results:
            choice = input("\nSelect project number (or Enter to go back): ").strip()
            if choice.isdigit():
                idx = int(choice) - 1
                if 0 <= idx < len(results):
                    self.start_project_session(results[idx])
                    return
        
        self.check_in()
    
    def review_stale_projects(self):
        """Review projects that haven't been worked on recently."""
        self.clear_screen()
        self.print_header("STALE PROJECTS REVIEW")
        
        stale = self.pm.get_stale_projects(14)
        if not stale:
            print("\n✅ No stale projects! Everything is up to date.")
            input("\nPress Enter to continue...")
            self.check_in()
            return
        
        print(f"\n⏰ {len(stale)} projects haven't been touched in 14+ days:")
        for i, proj in enumerate(stale, 1):
            last = proj['last_worked'] or "Never"
            print(f"\n  {i}. {proj['name']}")
            print(f"     Last worked: {last}")
            if proj['description']:
                print(f"     {proj['description'][:60]}")
        
        print("\n" + "-" * 40)
        print("Options:")
        print("  • Enter number to resume project")
        print("  • 'A' to archive a project")
        print("  • Enter to go back")
        
        choice = input("\nYour choice: ").strip().upper()
        
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(stale):
                self.start_project_session(stale[idx])
        elif choice == 'A':
            self.archive_project(stale)
        else:
            self.check_in()
    
    def archive_project(self, projects):
        """Archive a project."""
        num = input("Which project number to archive? ").strip()
        if num.isdigit():
            idx = int(num) - 1
            if 0 <= idx < len(projects):
                proj = projects[idx]
                confirm = input(f"Archive '{proj['name']}'? (y/n): ")
                if confirm.lower() == 'y':
                    self.pm.update_project(proj['id'], status='archived')
                    print(f"✅ Archived: {proj['name']}")
        
        input("\nPress Enter to continue...")
        self.review_stale_projects()
    
    def capture_idea(self):
        """Quick capture for new ideas."""
        self.clear_screen()
        self.print_header("QUICK IDEA CAPTURE")
        
        print("\n💡 Got a new idea? Let's capture it quickly!\n")
        
        title = input("  Idea title: ").strip()
        if not title:
            self.check_in()
            return
        
        desc = input("  Description (optional): ").strip()
        priority = input("  Priority 1-5 (default 3): ").strip()
        
        # Store in ideas table (would need to add this to ProjectManager)
        print(f"\n✅ Captured idea: {title}")
        print("   (Ideas feature coming soon!)")
        
        input("\nPress Enter to continue...")
        self.check_in()
    
    def list_all_projects(self):
        """List all active projects."""
        self.clear_screen()
        self.print_header("ALL ACTIVE PROJECTS")
        
        projects = self.pm.get_active_projects(50)
        
        for i, proj in enumerate(projects, 1):
            priority = "⭐" * proj['priority'] if proj['priority'] else ""
            completion = f"{proj['completion_percentage']}%" if proj['completion_percentage'] else "0%"
            print(f"\n  {i}. {proj['name']} [{completion}] {priority}")
            if proj['description']:
                print(f"     {proj['description'][:70]}")
            if proj['location']:
                print(f"     📁 {proj['location']}")
        
        choice = input("\nSelect project number (or Enter to go back): ").strip()
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(projects):
                self.start_project_session(projects[idx])
                return
        
        self.check_in()


def main():
    starter = SessionStarter()
    try:
        starter.check_in()
    except KeyboardInterrupt:
        print("\n\n👋 Session cancelled. See you next time!\n")
        sys.exit(0)


if __name__ == "__main__":
    main()