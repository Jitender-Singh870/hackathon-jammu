import openai
from config import OPENAI_API_KEY, EVALUATION_CATEGORIES

openai.api_key = OPENAI_API_KEY


class OpenAIEvaluator:
    """Evaluates project submissions using OpenAI's GPT models."""
    
    def __init__(self, model="gpt-3.5-turbo"):
        self.model = model
        self.categories = EVALUATION_CATEGORIES
    
    def evaluate_project(self, problem_statement, solution, team_name):
        """
        Evaluates a project using OpenAI.
        
        Args:
            problem_statement: The problem description
            solution: The proposed solution
            team_name: Name of the team
            
        Returns:
            Dictionary with scores and feedback for each category
        """
        prompt = self._create_evaluation_prompt(problem_statement, solution, team_name)
        
        try:
            response = openai.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert hackathon judge evaluating project submissions. Provide objective, constructive feedback."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1000
            )
            
            evaluation_text = response.choices[0].message.content
            scores = self._parse_evaluation(evaluation_text)
            
            return {
                'scores': scores,
                'feedback': evaluation_text,
                'overall_score': self._calculate_overall_score(scores)
            }
        except Exception as e:
            print(f"Error in OpenAI evaluation: {e}")
            return {
                'scores': {cat: 0 for cat in self.categories},
                'feedback': f"Error during evaluation: {str(e)}",
                'overall_score': 0
            }
    
    def _create_evaluation_prompt(self, problem_statement, solution, team_name):
        """Creates the evaluation prompt for OpenAI."""
        categories_text = "\n".join([
            f"- {cat.title()}: {info['description']}"
            for cat, info in self.categories.items()
        ])
        
        prompt = f"""Evaluate this hackathon project submission on the following criteria (score each from 0-10):

{categories_text}

Team: {team_name}

PROBLEM STATEMENT:
{problem_statement}

PROPOSED SOLUTION:
{solution}

Please provide:
1. A score (0-10) for each criterion
2. Brief reasoning for each score
3. Overall feedback

Format your response as:
UNIQUENESS: [score]/10 - [reasoning]
CLARITY: [score]/10 - [reasoning]
RELEVANCY: [score]/10 - [reasoning]
FEASIBILITY: [score]/10 - [reasoning]
POTENTIAL: [score]/10 - [reasoning]

OVERALL FEEDBACK:
[Your comprehensive feedback here]
"""
        return prompt
    
    def _parse_evaluation(self, evaluation_text):
        """Parses the evaluation text to extract scores."""
        scores = {}
        lines = evaluation_text.split('\n')
        
        for category in self.categories.keys():
            for line in lines:
                if category.upper() in line.upper():
                    try:
                        # Extract score from format "CATEGORY: X/10"
                        score_part = line.split(':')[1].strip().split('/')[0].strip()
                        scores[category] = float(score_part)
                        break
                    except:
                        scores[category] = 5.0  # Default score if parsing fails
            
            if category not in scores:
                scores[category] = 5.0  # Default if not found
        
        return scores
    
    def _calculate_overall_score(self, scores):
        """Calculates weighted overall score."""
        total = 0
        for category, score in scores.items():
            weight = self.categories[category]['weight']
            total += score * weight
        return round(total, 2)
    
    def check_plagiarism(self, problem_statement, solution):
        """
        Uses OpenAI to check for potential plagiarism or existing similar projects.
        
        Returns:
            Dictionary with plagiarism risk score and analysis
        """
        prompt = f"""Analyze this hackathon project for originality. Check if this idea or similar solutions already exist publicly. Consider existing products, open-source projects, and common solutions.

PROBLEM: {problem_statement}

SOLUTION: {solution}

Provide:
1. Originality Score (0-10, where 10 is completely original)
2. Known similar projects or products (if any)
3. Assessment of uniqueness

Format:
ORIGINALITY SCORE: [score]/10
SIMILAR PROJECTS: [list or "None found"]
ASSESSMENT: [your analysis]
"""
        
        try:
            response = openai.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert at identifying similar projects and assessing originality."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=500
            )
            
            analysis = response.choices[0].message.content
            
            # Extract originality score
            originality_score = 7.0  # Default
            for line in analysis.split('\n'):
                if 'ORIGINALITY SCORE' in line.upper():
                    try:
                        originality_score = float(line.split(':')[1].strip().split('/')[0].strip())
                    except:
                        pass
            
            return {
                'originality_score': originality_score,
                'plagiarism_risk': round((10 - originality_score) / 10, 2),
                'analysis': analysis
            }
        except Exception as e:
            print(f"Error in plagiarism check: {e}")
            return {
                'originality_score': 5.0,
                'plagiarism_risk': 0.5,
                'analysis': f"Error during analysis: {str(e)}"
            }
