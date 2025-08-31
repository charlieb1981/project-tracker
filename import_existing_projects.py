#!/usr/bin/env python3
"""
Import and categorize existing projects
"""

import os
from pathlib import Path
from datetime import datetime
from project_manager import ProjectManager
import git

def analyze_project_status(project_path):
    """Determine if a project is active, completed, or abandoned."""
    path = Path(project_path)
    
    # Check for git repo
    last_modified = None
    try:
        repo = git.Repo(path)
        # Get last commit date
        if repo.head.is_valid():
            last_commit = repo.head.commit
            last_modified = datetime.fromtimestamp(last_commit.committed_date)
    except:
        # Not a git repo, check file modification times
        files = list(path.glob('**/*'))
        if files:
            latest = max(files, key=lambda f: f.stat().st_mtime if f.is_file() else 0)
            last_modified = datetime.fromtimestamp(latest.stat().st_mtime)
    
    # Determine status based on last activity
    if last_modified:
        days_old = (datetime.now() - last_modified).days
        if days_old < 30:
            return 'active', last_modified
        elif days_old < 90:
            return 'on_hold', last_modified
        else:
            return 'stale', last_modified
    
    return 'unknown', None

def detect_project_type(project_path):
    """Detect the type of project based on files present."""
    path = Path(project_path)
    
    # Check for common project indicators
    if (path / 'package.json').exists():
        return 'javascript'
    elif (path / 'requirements.txt').exists() or (path / 'setup.py').exists():
        return 'python'
    elif (path / 'Cargo.toml').exists():
        return 'rust'
    elif (path / 'go.mod').exists():
        return 'go'
    elif (path / 'index.html').exists():
        return 'web'
    elif (path / '.env').exists():
        return 'api'
    else:
        return 'general'

def estimate_completion(project_path):
    """Estimate project completion based on various factors."""
    path = Path(project_path)
    score = 0
    
    # Check for various indicators of completion
    if (path / 'README.md').exists():
        score += 20
    if (path / '.git').exists():
        score += 10
    if any(path.glob('test*')) or any(path.glob('*test*')):
        score += 15
    if (path / 'docs').exists() or any(path.glob('*.md')):
        score += 10
    if (path / '.env.example').exists():
        score += 10
    if (path / 'LICENSE').exists():
        score += 5
    
    # Check for build/dist folders (indicates it's been built)
    if (path / 'dist').exists() or (path / 'build').exists():
        score += 20
    
    # Cap at 90% (100% should be manually set)
    return min(score, 90)

def import_projects():
    """Scan and import all existing projects."""
    pm = ProjectManager()
    
    # Directories to scan
    scan_dirs = [
        '~/Development',
        '~/Projects',
        '~/scribble-env',
        '~/Development/Sandbox/claude-test',
        '~/charlie/projects'
    ]
    
    projects_found = []
    
    for scan_dir in scan_dirs:
        dir_path = Path(scan_dir).expanduser()
        if not dir_path.exists():
            continue
        
        print(f"\nScanning {dir_path}...")
        
        # Look for project indicators
        for item in dir_path.iterdir():
            if item.is_dir() and not item.name.startswith('.'):
                # Check if it looks like a project
                is_project = False
                project_info = {
                    'path': str(item),
                    'name': item.name,
                    'type': detect_project_type(item)
                }
                
                # Various project indicators
                if any([
                    (item / '.git').exists(),
                    (item / 'package.json').exists(),
                    (item / 'requirements.txt').exists(),
                    (item / 'README.md').exists(),
                    (item / 'Cargo.toml').exists(),
                    (item / 'go.mod').exists(),
                    (item / 'index.html').exists()
                ]):
                    is_project = True
                
                if is_project:
                    status, last_modified = analyze_project_status(item)
                    project_info['status'] = status
                    project_info['last_modified'] = last_modified
                    project_info['completion'] = estimate_completion(item)
                    projects_found.append(project_info)
    
    # Display findings
    print("\n" + "="*60)
    print("DISCOVERED PROJECTS")
    print("="*60)
    
    # Group by status
    active = [p for p in projects_found if p['status'] == 'active']
    on_hold = [p for p in projects_found if p['status'] == 'on_hold']
    stale = [p for p in projects_found if p['status'] == 'stale']
    
    print(f"\n✅ ACTIVE (modified <30 days): {len(active)}")
    for proj in active:
        print(f"  • {proj['name']} ({proj['type']}) - {proj['completion']}% complete")
        print(f"    Path: {proj['path']}")
    
    print(f"\n⏸️  ON HOLD (30-90 days): {len(on_hold)}")
    for proj in on_hold:
        print(f"  • {proj['name']} ({proj['type']}) - {proj['completion']}% complete")
    
    print(f"\n📦 STALE (>90 days): {len(stale)}")
    for proj in stale:
        days = (datetime.now() - proj['last_modified']).days if proj['last_modified'] else 'Unknown'
        print(f"  • {proj['name']} - {days} days old")
    
    # Ask to import
    print("\n" + "-"*60)
    response = input("\nImport these projects to the tracker? (y/n/select): ").lower()
    
    if response == 'y':
        import_all(projects_found, pm)
    elif response == 'select':
        import_selective(projects_found, pm)
    else:
        print("Import cancelled.")

def import_all(projects, pm):
    """Import all discovered projects."""
    imported = 0
    skipped = 0
    
    for proj in projects:
        # Check if already exists
        existing = pm.find_similar_projects(proj['name'], threshold=0.9)
        if existing:
            print(f"⏭️  Skipping {proj['name']} (already exists)")
            skipped += 1
            continue
        
        # Determine priority based on status
        priority = 3
        if proj['status'] == 'active':
            priority = 4
        elif proj['status'] == 'stale':
            priority = 1
        
        # Create description
        desc = f"{proj['type'].title()} project"
        if proj['last_modified']:
            desc += f", last modified {(datetime.now() - proj['last_modified']).days} days ago"
        
        # Import project
        project_id = pm.add_project(
            proj['name'],
            description=desc,
            location=proj['path'],
            status=proj['status'] if proj['status'] != 'stale' else 'on_hold',
            priority=priority,
            category=proj['type'],
            completion_percentage=proj['completion'],
            last_worked=proj['last_modified']
        )
        
        if project_id:
            print(f"✅ Imported: {proj['name']} (ID: {project_id})")
            imported += 1
    
    print(f"\n📊 Summary: {imported} imported, {skipped} skipped")

def import_selective(projects, pm):
    """Selectively import projects."""
    for i, proj in enumerate(projects, 1):
        print(f"\n[{i}/{len(projects)}] {proj['name']}")
        print(f"  Type: {proj['type']}")
        print(f"  Status: {proj['status']}")
        print(f"  Path: {proj['path']}")
        
        action = input("Import? (y/n/q to quit): ").lower()
        
        if action == 'q':
            break
        elif action == 'y':
            priority = input("Priority (1-5, default 3): ").strip()
            priority = int(priority) if priority.isdigit() else 3
            
            project_id = pm.add_project(
                proj['name'],
                description=f"{proj['type'].title()} project",
                location=proj['path'],
                status='active' if proj['status'] == 'active' else 'on_hold',
                priority=priority,
                category=proj['type'],
                completion_percentage=proj['completion']
            )
            
            if project_id:
                print(f"✅ Imported with ID: {project_id}")

if __name__ == "__main__":
    try:
        # Try with gitpython
        import_projects()
    except ImportError:
        print("Note: Install gitpython for better project analysis:")
        print("  pip3 install gitpython")
        print("\nContinuing with basic analysis...")
        
        # Run without git analysis
        import_projects()