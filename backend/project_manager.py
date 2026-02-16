import json
import os
from datetime import datetime
from config import PROJECTS_DB


class ProjectManager:
    """Manages project data storage and retrieval."""
    
    def __init__(self):
        self.db_path = PROJECTS_DB
        self._ensure_db_exists()
    
    def _ensure_db_exists(self):
        """Ensures the database directory and file exist."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        if not os.path.exists(self.db_path):
            self._save_data({'projects': []})
    
    def _load_data(self):
        """Loads data from JSON file."""
        try:
            with open(self.db_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {'projects': []}
    
    def _save_data(self, data):
        """Saves data to JSON file."""
        with open(self.db_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def add_project(self, project_data):
        """
        Adds a new project.
        
        Args:
            project_data: Dictionary containing project information
            
        Returns:
            The created project with generated ID
        """
        data = self._load_data()
        
        # Generate ID
        project_id = len(data['projects']) + 1
        
        # Create project entry
        project = {
            'id': project_id,
            'team_name': project_data.get('team_name', 'Unknown Team'),
            'project_title': project_data.get('project_title', 'Untitled Project'),
            'problem_statement': project_data.get('problem_statement', ''),
            'solution': project_data.get('solution', ''),
            'category': project_data.get('category', 'General'),
            'created_at': datetime.now().isoformat(),
            'evaluated': False,
            'evaluation': None
        }
        
        data['projects'].append(project)
        self._save_data(data)
        
        return project
    
    def get_project(self, project_id):
        """Gets a project by ID."""
        data = self._load_data()
        for project in data['projects']:
            if project['id'] == project_id:
                return project
        return None
    
    def get_all_projects(self):
        """Gets all projects."""
        data = self._load_data()
        return data['projects']
    
    def update_project(self, project_id, updates):
        """Updates a project."""
        data = self._load_data()
        for project in data['projects']:
            if project['id'] == project_id:
                project.update(updates)
                self._save_data(data)
                return project
        return None
    
    def delete_project(self, project_id):
        """Deletes a project."""
        data = self._load_data()
        data['projects'] = [p for p in data['projects'] if p['id'] != project_id]
        self._save_data(data)
        return True
    
    def save_evaluation(self, project_id, evaluation_results):
        """Saves evaluation results for a project."""
        data = self._load_data()
        for project in data['projects']:
            if project['id'] == project_id:
                project['evaluation'] = evaluation_results
                project['evaluated'] = True
                project['evaluated_at'] = datetime.now().isoformat()
                self._save_data(data)
                return project
        return None
    
    def get_rankings(self):
        """Gets all evaluated projects ranked by score."""
        data = self._load_data()
        evaluated_projects = [p for p in data['projects'] if p.get('evaluated', False)]
        
        # Sort by overall score
        ranked = sorted(
            evaluated_projects,
            key=lambda x: x['evaluation'].get('final_score', 0),
            reverse=True
        )
        
        # Add rank
        for idx, project in enumerate(ranked, 1):
            project['rank'] = idx
        
        return ranked
    
    def get_all_project_descriptions(self):
        """Gets all project descriptions for similarity checking."""
        data = self._load_data()
        descriptions = []
        for project in data['projects']:
            desc = f"{project.get('problem_statement', '')} {project.get('solution', '')}"
            descriptions.append(desc)
        return descriptions
