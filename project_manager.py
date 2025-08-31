#!/usr/bin/env python3
"""
Personal Project Management System
Tracks all ongoing projects and helps prioritize work sessions
"""

import json
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import hashlib
import difflib

class ProjectManager:
    def __init__(self, db_path: str = "~/Development/project-tracker/projects.db"):
        """Initialize the project manager with a SQLite database."""
        self.db_path = Path(db_path).expanduser()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.setup_database()
    
    def setup_database(self):
        """Create the necessary database tables."""
        cursor = self.conn.cursor()
        
        # Projects table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                status TEXT DEFAULT 'active',
                priority INTEGER DEFAULT 3,
                category TEXT,
                location TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_worked TIMESTAMP,
                completion_percentage INTEGER DEFAULT 0,
                estimated_hours REAL,
                actual_hours REAL DEFAULT 0,
                tags TEXT,
                dependencies TEXT,
                next_steps TEXT,
                blockers TEXT,
                notes TEXT
            )
        ''')
        
        # Sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER,
                start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                end_time TIMESTAMP,
                duration_minutes INTEGER,
                work_done TEXT,
                files_created TEXT,
                files_modified TEXT,
                session_type TEXT,
                productivity_rating INTEGER,
                FOREIGN KEY (project_id) REFERENCES projects (id)
            )
        ''')
        
        # Ideas table (for quick capture)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ideas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                captured_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                priority INTEGER DEFAULT 3,
                status TEXT DEFAULT 'new',
                related_project_id INTEGER,
                tags TEXT,
                FOREIGN KEY (related_project_id) REFERENCES projects (id)
            )
        ''')
        
        self.conn.commit()
    
    def find_similar_projects(self, query: str, threshold: float = 0.6) -> List[Dict]:
        """Find projects similar to the query string."""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT id, name, description, status, last_worked, completion_percentage, location
            FROM projects
            WHERE status != 'archived'
            ORDER BY last_worked DESC
        ''')
        
        similar_projects = []
        for row in cursor.fetchall():
            # Check name similarity
            name_ratio = difflib.SequenceMatcher(None, query.lower(), row['name'].lower()).ratio()
            
            # Check description similarity if available
            desc_ratio = 0
            if row['description']:
                desc_ratio = difflib.SequenceMatcher(None, query.lower(), row['description'].lower()).ratio()
            
            # Use the higher similarity score
            similarity = max(name_ratio, desc_ratio)
            
            if similarity >= threshold:
                project = dict(row)
                project['similarity'] = round(similarity * 100, 1)
                similar_projects.append(project)
        
        return sorted(similar_projects, key=lambda x: x['similarity'], reverse=True)
    
    def add_project(self, name: str, **kwargs) -> int:
        """Add a new project to the tracker."""
        cursor = self.conn.cursor()
        
        # Check for similar existing projects
        similar = self.find_similar_projects(name, threshold=0.7)
        if similar:
            print(f"\n⚠️  Found similar existing projects:")
            for proj in similar[:3]:
                print(f"  - {proj['name']} ({proj['similarity']}% match)")
                if proj['description']:
                    print(f"    {proj['description'][:100]}")
            
            response = input("\nContinue adding new project? (y/n): ")
            if response.lower() != 'y':
                return None
        
        # Insert the new project
        fields = ['name', 'description', 'status', 'priority', 'category', 
                 'location', 'tags', 'next_steps', 'estimated_hours']
        values = [name]
        placeholders = ['?']
        
        for field in fields[1:]:
            if field in kwargs:
                placeholders.append('?')
                values.append(kwargs[field])
        
        query = f"INSERT INTO projects ({', '.join(fields[:len(values)])}) VALUES ({', '.join(placeholders)})"
        cursor.execute(query, values)
        self.conn.commit()
        
        return cursor.lastrowid
    
    def get_active_projects(self, limit: int = 10) -> List[Dict]:
        """Get active projects sorted by priority and last worked date."""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT * FROM projects
            WHERE status IN ('active', 'in_progress')
            ORDER BY priority DESC, last_worked DESC
            LIMIT ?
        ''', (limit,))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def get_stale_projects(self, days: int = 14) -> List[Dict]:
        """Find projects that haven't been worked on recently."""
        cursor = self.conn.cursor()
        cutoff_date = datetime.now() - timedelta(days=days)
        
        cursor.execute('''
            SELECT * FROM projects
            WHERE status IN ('active', 'in_progress')
            AND (last_worked IS NULL OR last_worked < ?)
            ORDER BY last_worked ASC
        ''', (cutoff_date,))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def start_session(self, project_id: int) -> int:
        """Start a new work session for a project."""
        cursor = self.conn.cursor()
        
        # Update project last_worked
        cursor.execute('''
            UPDATE projects 
            SET last_worked = CURRENT_TIMESTAMP 
            WHERE id = ?
        ''', (project_id,))
        
        # Create new session
        cursor.execute('''
            INSERT INTO sessions (project_id, start_time)
            VALUES (?, CURRENT_TIMESTAMP)
        ''', (project_id,))
        
        self.conn.commit()
        return cursor.lastrowid
    
    def end_session(self, session_id: int, work_done: str, **kwargs):
        """End a work session and record what was accomplished."""
        cursor = self.conn.cursor()
        
        # Calculate duration
        cursor.execute('SELECT start_time FROM sessions WHERE id = ?', (session_id,))
        start = cursor.fetchone()
        if start:
            start_time = datetime.fromisoformat(start['start_time'])
            duration = int((datetime.now() - start_time).total_seconds() / 60)
            
            # Update session
            cursor.execute('''
                UPDATE sessions
                SET end_time = CURRENT_TIMESTAMP,
                    duration_minutes = ?,
                    work_done = ?,
                    files_created = ?,
                    files_modified = ?,
                    productivity_rating = ?
                WHERE id = ?
            ''', (duration, work_done, 
                  kwargs.get('files_created', ''),
                  kwargs.get('files_modified', ''),
                  kwargs.get('productivity_rating', 3),
                  session_id))
            
            # Update project hours
            cursor.execute('''
                UPDATE projects
                SET actual_hours = actual_hours + ?
                WHERE id = (SELECT project_id FROM sessions WHERE id = ?)
            ''', (duration / 60.0, session_id))
            
            self.conn.commit()
    
    def quick_check_in(self) -> Dict:
        """Quick check-in to see what needs attention."""
        report = {
            'active_projects': self.get_active_projects(5),
            'stale_projects': self.get_stale_projects(14),
            'recent_sessions': self.get_recent_sessions(5),
            'unfinished_sessions': self.get_unfinished_sessions()
        }
        
        # Calculate statistics
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT 
                COUNT(*) as total,
                SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END) as active,
                SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed,
                SUM(CASE WHEN status = 'on_hold' THEN 1 ELSE 0 END) as on_hold
            FROM projects
        ''')
        report['stats'] = dict(cursor.fetchone())
        
        return report
    
    def get_recent_sessions(self, limit: int = 5) -> List[Dict]:
        """Get recent work sessions."""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT s.*, p.name as project_name
            FROM sessions s
            JOIN projects p ON s.project_id = p.id
            WHERE s.end_time IS NOT NULL
            ORDER BY s.start_time DESC
            LIMIT ?
        ''', (limit,))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def get_unfinished_sessions(self) -> List[Dict]:
        """Find sessions that were started but never ended."""
        cursor = self.conn.cursor()
        cursor.execute('''
            SELECT s.*, p.name as project_name
            FROM sessions s
            JOIN projects p ON s.project_id = p.id
            WHERE s.end_time IS NULL
            ORDER BY s.start_time DESC
        ''')
        
        return [dict(row) for row in cursor.fetchall()]
    
    def search_projects(self, query: str) -> List[Dict]:
        """Search projects by name, description, or tags."""
        cursor = self.conn.cursor()
        search_term = f'%{query}%'
        
        cursor.execute('''
            SELECT * FROM projects
            WHERE name LIKE ? 
               OR description LIKE ?
               OR tags LIKE ?
               OR location LIKE ?
            ORDER BY last_worked DESC
        ''', (search_term, search_term, search_term, search_term))
        
        return [dict(row) for row in cursor.fetchall()]
    
    def update_project(self, project_id: int, **kwargs):
        """Update project details."""
        if not kwargs:
            return
        
        cursor = self.conn.cursor()
        fields = []
        values = []
        
        for key, value in kwargs.items():
            fields.append(f"{key} = ?")
            values.append(value)
        
        values.append(project_id)
        query = f"UPDATE projects SET {', '.join(fields)} WHERE id = ?"
        cursor.execute(query, values)
        self.conn.commit()
    
    def get_project_details(self, project_id: int) -> Dict:
        """Get full details of a project including session history."""
        cursor = self.conn.cursor()
        
        # Get project
        cursor.execute('SELECT * FROM projects WHERE id = ?', (project_id,))
        project = dict(cursor.fetchone())
        
        # Get sessions
        cursor.execute('''
            SELECT * FROM sessions
            WHERE project_id = ?
            ORDER BY start_time DESC
        ''', (project_id,))
        project['sessions'] = [dict(row) for row in cursor.fetchall()]
        
        # Calculate total time spent
        cursor.execute('''
            SELECT SUM(duration_minutes) as total_minutes
            FROM sessions
            WHERE project_id = ? AND duration_minutes IS NOT NULL
        ''', (project_id,))
        result = cursor.fetchone()
        project['total_hours'] = (result['total_minutes'] or 0) / 60.0
        
        return project


def main():
    """CLI interface for project management."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Personal Project Manager")
    parser.add_argument('command', choices=['check', 'add', 'search', 'start', 'end', 'list', 'stale'])
    parser.add_argument('--name', help="Project name")
    parser.add_argument('--desc', help="Project description")
    parser.add_argument('--location', help="Project file location")
    parser.add_argument('--priority', type=int, default=3, help="Priority (1-5)")
    parser.add_argument('--query', help="Search query")
    parser.add_argument('--id', type=int, help="Project or session ID")
    parser.add_argument('--work', help="Work done in session")
    
    args = parser.parse_args()
    pm = ProjectManager()
    
    if args.command == 'check':
        report = pm.quick_check_in()
        print("\n📊 PROJECT STATUS REPORT")
        print("=" * 50)
        print(f"Total Projects: {report['stats']['total']}")
        print(f"Active: {report['stats']['active']} | Completed: {report['stats']['completed']} | On Hold: {report['stats']['on_hold']}")
        
        if report['unfinished_sessions']:
            print("\n⚠️  UNFINISHED SESSIONS:")
            for session in report['unfinished_sessions']:
                print(f"  - {session['project_name']} (started {session['start_time']})")
        
        print("\n🎯 ACTIVE PROJECTS:")
        for proj in report['active_projects']:
            status = f"{proj['completion_percentage']}%" if proj['completion_percentage'] else "Not started"
            print(f"  {proj['name']} - {status}")
            if proj['next_steps']:
                print(f"    Next: {proj['next_steps'][:80]}")
        
        if report['stale_projects']:
            print("\n⏰ NEEDS ATTENTION (>14 days):")
            for proj in report['stale_projects']:
                last = proj['last_worked'] or "Never"
                print(f"  - {proj['name']} (last: {last})")
    
    elif args.command == 'add':
        if not args.name:
            print("Error: --name required")
            return
        
        project_id = pm.add_project(
            args.name,
            description=args.desc,
            location=args.location,
            priority=args.priority
        )
        if project_id:
            print(f"✅ Added project #{project_id}: {args.name}")
    
    elif args.command == 'search':
        if not args.query:
            print("Error: --query required")
            return
        
        results = pm.search_projects(args.query)
        if results:
            print(f"\n🔍 Found {len(results)} projects:")
            for proj in results:
                print(f"  #{proj['id']}: {proj['name']}")
                if proj['location']:
                    print(f"    📁 {proj['location']}")
        else:
            # Check for similar projects
            similar = pm.find_similar_projects(args.query)
            if similar:
                print(f"\n🔍 No exact matches, but found similar:")
                for proj in similar[:5]:
                    print(f"  #{proj['id']}: {proj['name']} ({proj['similarity']}% match)")
    
    elif args.command == 'list':
        projects = pm.get_active_projects()
        print("\n📋 ACTIVE PROJECTS:")
        for proj in projects:
            print(f"  #{proj['id']}: {proj['name']} (Priority: {proj['priority']})")
    
    elif args.command == 'stale':
        projects = pm.get_stale_projects()
        if projects:
            print("\n⏰ STALE PROJECTS:")
            for proj in projects:
                last = proj['last_worked'] or "Never worked on"
                print(f"  #{proj['id']}: {proj['name']} - Last: {last}")


if __name__ == "__main__":
    main()