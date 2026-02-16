from flask import Flask, request, jsonify
from flask_cors import CORS
import traceback

from openai_evaluator import OpenAIEvaluator
from bert_evaluator import BERTEvaluator
from project_manager import ProjectManager
from config import HOST, PORT, DEBUG, OPENAI_API_KEY

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Initialize components
project_manager = ProjectManager()
bert_evaluator = None
openai_evaluator = None

# Initialize evaluators
try:
    bert_evaluator = BERTEvaluator()
    print("✓ BERT Evaluator initialized")
except Exception as e:
    print(f"✗ BERT Evaluator failed to initialize: {e}")

try:
    if OPENAI_API_KEY and OPENAI_API_KEY != 'your_openai_api_key_here':
        openai_evaluator = OpenAIEvaluator()
        print("✓ OpenAI Evaluator initialized")
    else:
        print("⚠ OpenAI API key not configured. Running in BERT-only mode (free).")
        openai_evaluator = None
except Exception as e:
    print(f"⚠ OpenAI Evaluator disabled due to: {str(e)}")
    print("  Continuing with BERT-only evaluation (free).")
    openai_evaluator = None


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'bert_available': bert_evaluator is not None,
        'openai_available': openai_evaluator is not None
    })


@app.route('/api/projects', methods=['GET'])
def get_projects():
    """Get all projects."""
    try:
        projects = project_manager.get_all_projects()
        return jsonify({
            'success': True,
            'projects': projects,
            'count': len(projects)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/projects/<int:project_id>', methods=['GET'])
def get_project(project_id):
    """Get a specific project."""
    try:
        project = project_manager.get_project(project_id)
        if project:
            return jsonify({
                'success': True,
                'project': project
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Project not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/projects', methods=['POST'])
def add_project():
    """Add a new project."""
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['team_name', 'project_title', 'problem_statement', 'solution']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        project = project_manager.add_project(data)
        
        return jsonify({
            'success': True,
            'project': project,
            'message': 'Project added successfully'
        }), 201
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/projects/<int:project_id>', methods=['DELETE'])
def delete_project(project_id):
    """Delete a project."""
    try:
        project_manager.delete_project(project_id)
        return jsonify({
            'success': True,
            'message': 'Project deleted successfully'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/projects/<int:project_id>/evaluate', methods=['POST'])
def evaluate_project(project_id):
    """Evaluate a project using both AI models."""
    try:
        # Get project
        project = project_manager.get_project(project_id)
        if not project:
            return jsonify({
                'success': False,
                'error': 'Project not found'
            }), 404
        
        problem_statement = project['problem_statement']
        solution = project['solution']
        team_name = project['team_name']
        
        evaluation_results = {
            'bert_evaluation': None,
            'openai_evaluation': None,
            'plagiarism_check': None,
            'final_score': 0,
            'combined_scores': {}
        }
        
        # BERT Evaluation
        if bert_evaluator:
            print(f"Running BERT evaluation for project {project_id}...")
            bert_result = bert_evaluator.evaluate_project(
                problem_statement, solution, team_name
            )
            evaluation_results['bert_evaluation'] = bert_result
            
            # Check for similar projects
            all_projects = project_manager.get_all_project_descriptions()
            similar_projects = bert_evaluator.detect_similar_projects(
                f"{problem_statement} {solution}",
                [p for i, p in enumerate(all_projects) if i != project_id - 1]
            )
            evaluation_results['similar_projects'] = similar_projects
        
        # OpenAI Evaluation (optional)
        if openai_evaluator:
            try:
                print(f"Running OpenAI evaluation for project {project_id}...")
                openai_result = openai_evaluator.evaluate_project(
                    problem_statement, solution, team_name
                )
                evaluation_results['openai_evaluation'] = openai_result
                
                # Plagiarism check
                plagiarism_result = openai_evaluator.check_plagiarism(
                    problem_statement, solution
                )
                evaluation_results['plagiarism_check'] = plagiarism_result
            except Exception as e:
                print(f"OpenAI evaluation failed: {str(e)}")
                print("Continuing with BERT-only evaluation...")
                evaluation_results['openai_evaluation'] = None
                evaluation_results['plagiarism_check'] = None
        else:
            print(f"Using BERT-only evaluation for project {project_id}...")
            evaluation_results['openai_evaluation'] = None
            evaluation_results['plagiarism_check'] = None
        
        # Combine scores
        evaluation_results['combined_scores'] = _combine_scores(evaluation_results)
        evaluation_results['final_score'] = evaluation_results['combined_scores'].get('overall', 0)
        
        # Save evaluation
        project_manager.save_evaluation(project_id, evaluation_results)
        
        return jsonify({
            'success': True,
            'evaluation': evaluation_results,
            'message': 'Project evaluated successfully'
        })
    
    except Exception as e:
        print(f"Error evaluating project: {traceback.format_exc()}")
        return jsonify({
            'success': False,
            'error': str(e),
            'traceback': traceback.format_exc()
        }), 500


@app.route('/api/rankings', methods=['GET'])
def get_rankings():
    """Get ranked projects."""
    try:
        rankings = project_manager.get_rankings()
        return jsonify({
            'success': True,
            'rankings': rankings,
            'count': len(rankings)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def _combine_scores(evaluation_results):
    """Combines scores from different evaluators."""
    combined = {}
    
    categories = ['uniqueness', 'clarity', 'relevancy', 'feasibility', 'potential']
    
    for category in categories:
        scores = []
        
        # Get BERT score
        if evaluation_results['bert_evaluation']:
            bert_scores = evaluation_results['bert_evaluation'].get('scores', {})
            if category in bert_scores:
                scores.append(bert_scores[category])
        
        # Get OpenAI score (if available)
        if evaluation_results['openai_evaluation']:
            openai_scores = evaluation_results['openai_evaluation'].get('scores', {})
            if category in openai_scores:
                scores.append(openai_scores[category])
        
        # Average the scores (or use BERT-only if OpenAI unavailable)
        if scores:
            combined[category] = round(sum(scores) / len(scores), 2)
        else:
            combined[category] = 0
    
    # Calculate overall score
    overall_scores = []
    if evaluation_results['bert_evaluation']:
        overall_scores.append(evaluation_results['bert_evaluation'].get('overall_score', 0))
    if evaluation_results['openai_evaluation']:
        overall_scores.append(evaluation_results['openai_evaluation'].get('overall_score', 0))
    
    if overall_scores:
        combined['overall'] = round(sum(overall_scores) / len(overall_scores), 2)
    else:
        combined['overall'] = 0
    
    # Apply plagiarism penalty if detected (only if OpenAI is available)
    if evaluation_results.get('plagiarism_check'):
        plagiarism_risk = evaluation_results['plagiarism_check'].get('plagiarism_risk', 0)
        if plagiarism_risk > 0.5:  # High risk
            combined['overall'] *= (1 - plagiarism_risk * 0.3)  # Up to 30% penalty
            combined['overall'] = round(combined['overall'], 2)
    
    return combined


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 Hackathon Project Evaluator API")
    print("="*60)
    print(f"Server running on http://{HOST}:{PORT}")
    print(f"Health check: http://{HOST}:{PORT}/api/health")
    print("="*60 + "\n")
    
    app.run(host=HOST, port=PORT, debug=DEBUG)
