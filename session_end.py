#!/usr/bin/env python3
"""
End a work session and record what was accomplished
"""

import argparse
from project_manager import ProjectManager
from datetime import datetime

def main():
    parser = argparse.ArgumentParser(description="End work session")
    parser.add_argument('--id', type=int, required=True, help="Session ID")
    parser.add_argument('--work', required=True, help="What you accomplished")
    parser.add_argument('--rating', type=int, default=3, help="Productivity rating 1-5")
    parser.add_argument('--completion', type=int, help="Project completion percentage")
    parser.add_argument('--next', help="Next steps for the project")
    parser.add_argument('--blocker', help="Any blockers encountered")
    
    args = parser.parse_args()
    
    pm = ProjectManager()
    
    # End the session
    pm.end_session(
        args.id,
        args.work,
        productivity_rating=args.rating
    )
    
    # Update project if needed
    if args.completion or args.next or args.blocker:
        # Get project ID from session
        cursor = pm.conn.cursor()
        cursor.execute('SELECT project_id FROM sessions WHERE id = ?', (args.id,))
        result = cursor.fetchone()
        
        if result:
            updates = {}
            if args.completion:
                updates['completion_percentage'] = args.completion
            if args.next:
                updates['next_steps'] = args.next
            if args.blocker:
                updates['blockers'] = args.blocker
            
            pm.update_project(result['project_id'], **updates)
    
    print(f"✅ Session #{args.id} ended successfully!")
    print(f"   Work done: {args.work}")
    
    # Show session stats
    cursor = pm.conn.cursor()
    cursor.execute('''
        SELECT s.duration_minutes, p.name, p.actual_hours
        FROM sessions s
        JOIN projects p ON s.project_id = p.id
        WHERE s.id = ?
    ''', (args.id,))
    
    result = cursor.fetchone()
    if result:
        print(f"\n📊 Session Stats:")
        print(f"   Project: {result['name']}")
        print(f"   Duration: {result['duration_minutes']} minutes")
        print(f"   Total project time: {result['actual_hours']:.1f} hours")

if __name__ == "__main__":
    main()