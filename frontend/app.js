const API_URL = 'http://localhost:5000/api';

// Fetch all projects
async function fetchProjects() {
    try {
        const response = await fetch(`${API_URL}/projects`);
        const data = await response.json();
        return data.success ? data.projects : [];
    } catch (error) {
        console.error('Error fetching projects:', error);
        return [];
    }
}

// Fetch rankings
async function fetchRankings() {
    try {
        const response = await fetch(`${API_URL}/rankings`);
        const data = await response.json();
        return data.success ? data.rankings : [];
    } catch (error) {
        console.error('Error fetching rankings:', error);
        return [];
    }
}

// Fetch single project
async function fetchProject(id) {
    try {
        const response = await fetch(`${API_URL}/projects/${id}`);
        const data = await response.json();
        return data.success ? data.project : null;
    } catch (error) {
        console.error('Error fetching project:', error);
        return null;
    }
}

// Add project
async function addProject(projectData) {
    try {
        const response = await fetch(`${API_URL}/projects`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(projectData)
        });
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Error adding project:', error);
        return { success: false, error: error.message };
    }
}

// Delete project
async function deleteProject(id) {
    try {
        const response = await fetch(`${API_URL}/projects/${id}`, {
            method: 'DELETE'
        });
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Error deleting project:', error);
        return { success: false, error: error.message };
    }
}

// Evaluate project
async function evaluateProject(id) {
    try {
        const response = await fetch(`${API_URL}/projects/${id}/evaluate`, {
            method: 'POST'
        });
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Error evaluating project:', error);
        return { success: false, error: error.message };
    }
}

// Display rankings on home page
async function displayRankings() {
    const rankingsContainer = document.getElementById('rankings-container');
    const statsContainer = document.getElementById('stats-container');
    
    if (!rankingsContainer) return;
    
    showLoading();
    
    const rankings = await fetchRankings();
    const allProjects = await fetchProjects();
    
    hideLoading();
    
    // Display stats
    if (statsContainer) {
        const evaluatedCount = allProjects.filter(p => p.evaluated).length;
        const totalProjects = allProjects.length;
        const avgScore = rankings.length > 0 
            ? (rankings.reduce((sum, p) => sum + (p.evaluation?.final_score || 0), 0) / rankings.length).toFixed(1)
            : 0;
        
        statsContainer.innerHTML = `
            <div class="card stat-card">
                <div class="stat-number">${totalProjects}</div>
                <div class="stat-label">Total Projects</div>
            </div>
            <div class="card stat-card">
                <div class="stat-number">${evaluatedCount}</div>
                <div class="stat-label">Evaluated</div>
            </div>
            <div class="card stat-card">
                <div class="stat-number">${avgScore}</div>
                <div class="stat-label">Average Score</div>
            </div>
        `;
    }
    
    if (rankings.length === 0) {
        rankingsContainer.innerHTML = `
            <div class="card text-center">
                <h2>No Evaluated Projects Yet</h2>
                <p style="color: var(--text-secondary); margin-top: 1rem;">
                    Add projects and evaluate them to see the rankings here.
                </p>
                <a href="add-project.html" class="btn btn-primary" style="margin-top: 2rem;">Add Your First Project</a>
            </div>
        `;
        return;
    }
    
    rankingsContainer.innerHTML = rankings.map(project => {
        const rank = project.rank;
        const rankClass = rank === 1 ? 'rank-1' : rank === 2 ? 'rank-2' : rank === 3 ? 'rank-3' : 'rank-other';
        const finalScore = project.evaluation?.final_score || 0;
        const scores = project.evaluation?.combined_scores || {};
        
        return `
            <div class="card ranking-card" style="animation-delay: ${rank * 0.1}s">
                <div class="rank-badge ${rankClass}">${rank}</div>
                <div class="project-info">
                    <h3>${escapeHtml(project.project_title)}</h3>
                    <div class="team-name">Team: ${escapeHtml(project.team_name)}</div>
                    <div class="score-bars">
                        ${Object.entries(scores).filter(([key]) => key !== 'overall').map(([category, score]) => `
                            <div class="score-bar">
                                <div class="score-bar-label">${capitalize(category)}</div>
                                <div class="score-bar-fill">
                                    <div class="score-bar-progress" style="width: ${score * 10}%"></div>
                                </div>
                                <div class="score-bar-value">${score.toFixed(1)}</div>
                            </div>
                        `).join('')}
                    </div>
                </div>
                <div class="score-display">
                    <div class="score-number">${finalScore.toFixed(1)}</div>
                    <div class="score-label">Overall Score</div>
                    <a href="project.html?id=${project.id}" class="btn btn-secondary" style="margin-top: 1rem;">View Details</a>
                </div>
            </div>
        `;
    }).join('');
}

// Display all projects
async function displayAllProjects() {
    const projectsContainer = document.getElementById('projects-container');
    if (!projectsContainer) return;
    
    showLoading();
    const projects = await fetchProjects();
    hideLoading();
    
    if (projects.length === 0) {
        projectsContainer.innerHTML = `
            <div class="card text-center">
                <h2>No Projects Yet</h2>
                <p style="color: var(--text-secondary); margin-top: 1rem;">
                    Add your first project to get started!
                </p>
                <a href="add-project.html" class="btn btn-primary" style="margin-top: 2rem;">Add Project</a>
            </div>
        `;
        return;
    }
    
    projectsContainer.innerHTML = projects.map((project, index) => `
        <div class="card" style="animation-delay: ${index * 0.1}s">
            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 1rem;">
                <div>
                    <h3 style="color: var(--primary-color); margin-bottom: 0.5rem;">${escapeHtml(project.project_title)}</h3>
                    <div style="color: var(--text-secondary);">Team: ${escapeHtml(project.team_name)}</div>
                </div>
                <span class="badge ${project.evaluated ? 'badge-evaluated' : 'badge-pending'}">
                    ${project.evaluated ? '✓ Evaluated' : '⏳ Pending'}
                </span>
            </div>
            <p style="color: var(--text-secondary); margin-bottom: 1.5rem;">
                ${escapeHtml(project.problem_statement.substring(0, 150))}...
            </p>
            <div style="display: flex; gap: 1rem; flex-wrap: wrap;">
                <a href="project.html?id=${project.id}" class="btn btn-primary">View Details</a>
                ${!project.evaluated ? `
                    <button onclick="evaluateProjectById(${project.id})" class="btn btn-secondary">
                        Evaluate Now
                    </button>
                ` : ''}
                <button onclick="deleteProjectById(${project.id})" class="btn btn-danger">
                    Delete
                </button>
            </div>
        </div>
    `).join('');
}

// Display single project details
async function displayProjectDetails() {
    const urlParams = new URLSearchParams(window.location.search);
    const projectId = parseInt(urlParams.get('id'));
    
    if (!projectId) {
        window.location.href = 'index.html';
        return;
    }
    
    const detailsContainer = document.getElementById('project-details');
    if (!detailsContainer) return;
    
    showLoading();
    const project = await fetchProject(projectId);
    hideLoading();
    
    if (!project) {
        detailsContainer.innerHTML = `
            <div class="card text-center">
                <h2>Project Not Found</h2>
                <a href="index.html" class="btn btn-primary" style="margin-top: 2rem;">Back to Home</a>
            </div>
        `;
        return;
    }
    
    const evaluation = project.evaluation;
    const hasEvaluation = project.evaluated && evaluation;
    
    let evaluationHTML = '';
    if (hasEvaluation) {
        const scores = evaluation.combined_scores || {};
        const bertEval = evaluation.bert_evaluation;
        const openaiEval = evaluation.openai_evaluation;
        const plagiarismCheck = evaluation.plagiarism_check;
        
        evaluationHTML = `
            <div class="cyber-line"></div>
            <h2 style="color: var(--primary-color); margin-bottom: 2rem;">Evaluation Results</h2>
            
            <div class="card" style="margin-bottom: 2rem;">
                <h3 style="margin-bottom: 1.5rem;">Overall Score: 
                    <span style="color: var(--primary-color); font-size: 2rem;">${evaluation.final_score.toFixed(1)}/10</span>
                </h3>
                <div class="score-bars">
                    ${Object.entries(scores).filter(([key]) => key !== 'overall').map(([category, score]) => `
                        <div class="score-bar">
                            <div class="score-bar-label">${capitalize(category)}</div>
                            <div class="score-bar-fill">
                                <div class="score-bar-progress" style="width: ${score * 10}%"></div>
                            </div>
                            <div class="score-bar-value">${score.toFixed(1)}</div>
                        </div>
                    `).join('')}
                </div>
            </div>
            
            ${plagiarismCheck ? `
                <div class="card" style="margin-bottom: 2rem;">
                    <h3 style="margin-bottom: 1rem;">Originality Check</h3>
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; margin-bottom: 1rem;">
                        <div>
                            <div style="color: var(--text-secondary); margin-bottom: 0.5rem;">Originality Score</div>
                            <div style="font-size: 2rem; font-weight: bold; color: var(--accent-color);">
                                ${plagiarismCheck.originality_score.toFixed(1)}/10
                            </div>
                        </div>
                        <div>
                            <div style="color: var(--text-secondary); margin-bottom: 0.5rem;">Plagiarism Risk</div>
                            <div style="font-size: 2rem; font-weight: bold; color: ${plagiarismCheck.plagiarism_risk > 0.5 ? '#ff416c' : '#00ff88'};">
                                ${(plagiarismCheck.plagiarism_risk * 100).toFixed(0)}%
                            </div>
                        </div>
                    </div>
                    <div style="background: rgba(255,255,255,0.05); padding: 1rem; border-radius: 10px; white-space: pre-wrap;">
                        ${escapeHtml(plagiarismCheck.analysis)}
                    </div>
                </div>
            ` : ''}
            
            ${openaiEval ? `
                <div class="card" style="margin-bottom: 2rem;">
                    <h3 style="margin-bottom: 1rem;">OpenAI Analysis</h3>
                    <div style="background: rgba(255,255,255,0.05); padding: 1rem; border-radius: 10px; white-space: pre-wrap; color: var(--text-secondary);">
                        ${escapeHtml(openaiEval.feedback)}
                    </div>
                </div>
            ` : ''}
            
            ${bertEval ? `
                <div class="card">
                    <h3 style="margin-bottom: 1rem;">BERT Analysis</h3>
                    <div style="background: rgba(255,255,255,0.05); padding: 1rem; border-radius: 10px; color: var(--text-secondary);">
                        ${escapeHtml(bertEval.detailed_analysis)}
                    </div>
                </div>
            ` : ''}
        `;
    }
    
    detailsContainer.innerHTML = `
        <div class="card">
            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 2rem;">
                <div>
                    <h1 style="color: var(--primary-color); margin-bottom: 1rem;">${escapeHtml(project.project_title)}</h1>
                    <div style="color: var(--text-secondary); font-size: 1.2rem;">Team: ${escapeHtml(project.team_name)}</div>
                </div>
                <span class="badge ${project.evaluated ? 'badge-evaluated' : 'badge-pending'}">
                    ${project.evaluated ? '✓ Evaluated' : '⏳ Pending'}
                </span>
            </div>
            
            <div style="margin-bottom: 2rem;">
                <h3 style="color: var(--text-secondary); margin-bottom: 1rem;">Problem Statement</h3>
                <p style="line-height: 1.8; color: var(--text-primary);">${escapeHtml(project.problem_statement)}</p>
            </div>
            
            <div style="margin-bottom: 2rem;">
                <h3 style="color: var(--text-secondary); margin-bottom: 1rem;">Proposed Solution</h3>
                <p style="line-height: 1.8; color: var(--text-primary);">${escapeHtml(project.solution)}</p>
            </div>
            
            ${!project.evaluated ? `
                <button onclick="evaluateProjectById(${project.id})" class="btn btn-primary">
                    Evaluate This Project
                </button>
            ` : ''}
        </div>
        
        ${evaluationHTML}
        
        <div style="margin-top: 3rem; text-align: center;">
            <a href="index.html" class="btn btn-secondary">Back to Rankings</a>
        </div>
    `;
}

// Handle project submission
async function handleProjectSubmit(event) {
    event.preventDefault();
    
    const formData = {
        team_name: document.getElementById('team_name').value,
        project_title: document.getElementById('project_title').value,
        problem_statement: document.getElementById('problem_statement').value,
        solution: document.getElementById('solution').value,
        category: document.getElementById('category').value
    };
    
    showLoading('Submitting project...');
    
    const result = await addProject(formData);
    
    hideLoading();
    
    if (result.success) {
        showAlert('Project added successfully!', 'success');
        setTimeout(() => {
            window.location.href = `project.html?id=${result.project.id}`;
        }, 1500);
    } else {
        showAlert('Error adding project: ' + result.error, 'error');
    }
}

// Evaluate project by ID
async function evaluateProjectById(id) {
    if (!confirm('Are you sure you want to evaluate this project? This may take a minute.')) {
        return;
    }
    
    showLoading('Evaluating project... This may take up to a minute.');
    
    const result = await evaluateProject(id);
    
    hideLoading();
    
    if (result.success) {
        showAlert('Project evaluated successfully!', 'success');
        setTimeout(() => {
            window.location.reload();
        }, 1500);
    } else {
        showAlert('Error evaluating project: ' + result.error, 'error');
    }
}

// Delete project by ID
async function deleteProjectById(id) {
    if (!confirm('Are you sure you want to delete this project? This action cannot be undone.')) {
        return;
    }
    
    showLoading('Deleting project...');
    
    const result = await deleteProject(id);
    
    hideLoading();
    
    if (result.success) {
        showAlert('Project deleted successfully!', 'success');
        setTimeout(() => {
            window.location.reload();
        }, 1000);
    } else {
        showAlert('Error deleting project: ' + result.error, 'error');
    }
}

// Utility functions
function showLoading(message = 'Loading...') {
    const overlay = document.createElement('div');
    overlay.className = 'loading-overlay';
    overlay.id = 'loading-overlay';
    overlay.innerHTML = `
        <div class="loading-spinner"></div>
        <div class="loading-text">${message}</div>
    `;
    document.body.appendChild(overlay);
}

function hideLoading() {
    const overlay = document.getElementById('loading-overlay');
    if (overlay) {
        overlay.remove();
    }
}

function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type}`;
    alertDiv.textContent = message;
    alertDiv.style.position = 'fixed';
    alertDiv.style.top = '100px';
    alertDiv.style.right = '20px';
    alertDiv.style.zIndex = '10000';
    alertDiv.style.minWidth = '300px';
    
    document.body.appendChild(alertDiv);
    
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, m => map[m]);
}

function capitalize(str) {
    return str.charAt(0).toUpperCase() + str.slice(1);
}

// Initialize based on page
document.addEventListener('DOMContentLoaded', () => {
    // Set active nav link
    const currentPage = window.location.pathname.split('/').pop() || 'index.html';
    document.querySelectorAll('.nav-link').forEach(link => {
        if (link.getAttribute('href') === currentPage) {
            link.classList.add('active');
        }
    });
    
    // Page-specific initialization
    if (document.getElementById('rankings-container')) {
        displayRankings();
    }
    
    if (document.getElementById('projects-container')) {
        displayAllProjects();
    }
    
    if (document.getElementById('project-details')) {
        displayProjectDetails();
    }
    
    const projectForm = document.getElementById('project-form');
    if (projectForm) {
        projectForm.addEventListener('submit', handleProjectSubmit);
    }
});
