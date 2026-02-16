import torch
import numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification, AutoModel
from sentence_transformers import SentenceTransformer, util
from sklearn.metrics.pairwise import cosine_similarity
from config import MODEL_NAME, EVALUATION_CATEGORIES
import warnings
import logging
warnings.filterwarnings('ignore')
# Suppress transformers warnings about unexpected keys
logging.getLogger("transformers").setLevel(logging.ERROR)


class BERTEvaluator:
    """Evaluates project submissions using DistilBERT or RoBERTa from HuggingFace."""
    
    def __init__(self, model_name=MODEL_NAME):
        """
        Initialize the BERT evaluator.
        
        Args:
            model_name: Name of the HuggingFace model to use
        """
        self.model_name = model_name
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Load pre-trained model for semantic similarity
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name).to(self.device)
        
        # Load sentence transformer for similarity tasks
        self.sentence_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        print(f"Loaded BERT model: {model_name} on {self.device}")
    
    def evaluate_project(self, problem_statement, solution, team_name):
        """
        Evaluates a project using BERT-based analysis.
        
        Returns:
            Dictionary with scores for each evaluation category
        """
        scores = {}
        
        # Evaluate clarity
        scores['clarity'] = self._evaluate_clarity(problem_statement, solution)
        
        # Evaluate relevancy
        scores['relevancy'] = self._evaluate_relevancy(problem_statement, solution)
        
        # Evaluate uniqueness (basic version, would improve with fine-tuning)
        scores['uniqueness'] = self._evaluate_uniqueness(problem_statement, solution)
        
        # Evaluate feasibility
        scores['feasibility'] = self._evaluate_feasibility(solution)
        
        # Evaluate potential
        scores['potential'] = self._evaluate_potential(problem_statement, solution)
        
        overall_score = self._calculate_overall_score(scores)
        
        return {
            'scores': scores,
            'overall_score': overall_score,
            'detailed_analysis': self._generate_analysis(scores)
        }
    
    def _evaluate_clarity(self, problem_statement, solution):
        """
        Evaluates clarity of problem statement and solution.
        Uses text complexity and coherence metrics.
        """
        # Combine text
        full_text = f"{problem_statement} {solution}"
        
        # Tokenize
        tokens = self.tokenizer.encode(full_text, add_special_tokens=True)
        
        # Metrics for clarity
        # 1. Length appropriateness (not too short, not too long)
        length_score = self._score_length(len(tokens), optimal_min=50, optimal_max=300)
        
        # 2. Coherence between problem and solution
        coherence_score = self._calculate_semantic_similarity(problem_statement, solution)
        
        # 3. Completeness (check for key elements)
        completeness_score = self._check_completeness(problem_statement, solution)
        
        # Combine scores
        clarity_score = (length_score * 0.3 + coherence_score * 0.4 + completeness_score * 0.3)
        
        return round(clarity_score * 10, 2)
    
    def _evaluate_relevancy(self, problem_statement, solution):
        """
        Evaluates how relevant the solution is to the problem.
        Uses semantic similarity.
        """
        similarity = self._calculate_semantic_similarity(problem_statement, solution)
        
        # Check for key problem concepts in solution
        problem_embedding = self.sentence_model.encode(problem_statement, convert_to_tensor=True)
        solution_embedding = self.sentence_model.encode(solution, convert_to_tensor=True)
        
        cos_sim = util.pytorch_cos_sim(problem_embedding, solution_embedding).item()
        
        # Higher similarity indicates better relevancy
        relevancy_score = (similarity * 0.5 + cos_sim * 0.5) * 10
        
        return round(max(min(relevancy_score, 10), 0), 2)
    
    def _evaluate_uniqueness(self, problem_statement, solution):
        """
        Evaluates uniqueness of the approach.
        This is a basic implementation - would improve with fine-tuning on hackathon data.
        """
        # Check for common/generic terms
        generic_terms = [
            'app', 'website', 'platform', 'system', 'tool', 'application',
            'machine learning', 'ai', 'blockchain', 'iot', 'cloud'
        ]
        
        combined_text = f"{problem_statement} {solution}".lower()
        
        # Count generic terms
        generic_count = sum(1 for term in generic_terms if term in combined_text)
        
        # More generic terms = less unique (inversely proportional)
        uniqueness_base = max(0, 10 - (generic_count * 0.5))
        
        # Check for specific technical details (indicates more thought)
        word_count = len(combined_text.split())
        specificity_bonus = min(2, word_count / 100)
        
        uniqueness_score = min(10, uniqueness_base + specificity_bonus)
        
        return round(uniqueness_score, 2)
    
    def _evaluate_feasibility(self, solution):
        """
        Evaluates feasibility of the solution.
        Looks for concrete implementation details and realistic scope.
        """
        feasibility_keywords = [
            'using', 'implement', 'develop', 'api', 'database', 'framework',
            'library', 'algorithm', 'feature', 'integrate', 'deploy'
        ]
        
        overly_ambitious_keywords = [
            'revolutionize', 'completely', 'entirely automated', 'all problems',
            'everything', 'perfect', 'ultimate', '100%'
        ]
        
        solution_lower = solution.lower()
        
        # Count feasibility indicators
        feasibility_count = sum(1 for keyword in feasibility_keywords if keyword in solution_lower)
        ambitious_count = sum(1 for keyword in overly_ambitious_keywords if keyword in solution_lower)
        
        # Base score from feasibility indicators
        base_score = min(10, feasibility_count * 1.5)
        
        # Penalty for overly ambitious claims
        penalty = ambitious_count * 1.0
        
        feasibility_score = max(0, base_score - penalty)
        
        # Ensure minimum score if solution has reasonable length
        if len(solution.split()) > 30 and feasibility_score < 4:
            feasibility_score = 5
        
        return round(feasibility_score, 2)
    
    def _evaluate_potential(self, problem_statement, solution):
        """
        Evaluates the potential impact and scalability.
        """
        impact_keywords = [
            'users', 'people', 'community', 'society', 'industry', 'market',
            'scale', 'grow', 'expand', 'reach', 'impact', 'improve', 'benefit'
        ]
        
        combined_text = f"{problem_statement} {solution}".lower()
        
        # Count impact indicators
        impact_count = sum(1 for keyword in impact_keywords if keyword in combined_text)
        
        # Base score from impact indicators
        base_score = min(10, impact_count * 0.8 + 3)
        
        # Bonus for addressing real-world problems
        real_world_keywords = ['problem', 'challenge', 'issue', 'need', 'gap']
        real_world_count = sum(1 for keyword in real_world_keywords if keyword in combined_text)
        
        bonus = min(2, real_world_count * 0.5)
        
        potential_score = min(10, base_score + bonus)
        
        return round(potential_score, 2)
    
    def _calculate_semantic_similarity(self, text1, text2):
        """Calculates semantic similarity between two texts using sentence transformers."""
        embeddings = self.sentence_model.encode([text1, text2])
        similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
        return float(similarity)
    
    def _score_length(self, length, optimal_min, optimal_max):
        """Scores text length based on optimal range."""
        if length < optimal_min:
            return length / optimal_min
        elif length > optimal_max:
            return max(0.5, 1 - ((length - optimal_max) / optimal_max))
        else:
            return 1.0
    
    def _check_completeness(self, problem_statement, solution):
        """Checks if both problem and solution have sufficient detail."""
        problem_words = len(problem_statement.split())
        solution_words = len(solution.split())
        
        # Both should have reasonable length
        problem_score = min(1.0, problem_words / 30)
        solution_score = min(1.0, solution_words / 50)
        
        return (problem_score + solution_score) / 2
    
    def _calculate_overall_score(self, scores):
        """Calculates weighted overall score."""
        total = 0
        categories = EVALUATION_CATEGORIES
        
        for category, score in scores.items():
            weight = categories[category]['weight']
            total += score * weight
        
        return round(total, 2)
    
    def _generate_analysis(self, scores):
        """Generates textual analysis from scores."""
        analysis = []
        
        for category, score in scores.items():
            if score >= 8:
                level = "Excellent"
            elif score >= 6:
                level = "Good"
            elif score >= 4:
                level = "Moderate"
            else:
                level = "Needs Improvement"
            
            analysis.append(f"{category.title()}: {level} ({score}/10)")
        
        return " | ".join(analysis)
    
    def detect_similar_projects(self, project_text, known_projects_db):
        """
        Detects similar projects using semantic similarity.
        
        Args:
            project_text: Text describing the current project
            known_projects_db: List of known project descriptions
            
        Returns:
            List of similar projects with similarity scores
        """
        if not known_projects_db:
            return []
        
        # Encode current project
        current_embedding = self.sentence_model.encode(project_text, convert_to_tensor=True)
        
        # Encode all known projects
        known_embeddings = self.sentence_model.encode(known_projects_db, convert_to_tensor=True)
        
        # Calculate similarities
        similarities = util.pytorch_cos_sim(current_embedding, known_embeddings)[0]
        
        # Get top similar projects (threshold > 0.7 indicates high similarity)
        similar_projects = []
        for idx, sim_score in enumerate(similarities):
            if sim_score > 0.7:  # High similarity threshold
                similar_projects.append({
                    'project_index': idx,
                    'similarity': round(float(sim_score), 3),
                    'description': known_projects_db[idx][:100] + "..."
                })
        
        return sorted(similar_projects, key=lambda x: x['similarity'], reverse=True)
