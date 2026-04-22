from flask import Blueprint, render_template, redirect, url_for, request, flash, send_file
from flask_login import login_required, current_user
from models import db, Project, SystemLog
from prediction import predict_project, load_inference_artifacts
from explainability import explain_regression, explain_classification, generate_project_explanation
from reporting import export_projects_csv, generate_project_pdf
import io

project_bp = Blueprint('project', __name__)

# Preload artifacts
artifacts = load_inference_artifacts()

@project_bp.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'Admin':
        projects = Project.query.all()
    else:
        projects = Project.query.filter_by(created_by=current_user.id).all()
        
    stats = {
        'total': len(projects),
        'high_risk': len([p for p in projects if p.predicted_risk == 'High']),
        'avg_effort': sum(p.predicted_effort for p in projects) / len(projects) if projects else 0,
        'avg_cost': sum(p.predicted_cost_inr for p in projects) / len(projects) if projects else 0
    }
    
    return render_template('project/dashboard.html', projects=projects, stats=stats)

@project_bp.route('/project/create', methods=['GET', 'POST'])
@login_required
def create():
    if request.method == 'POST':
        project_name = request.form.get('name')
        
        # Collect inputs for AI model
        input_data = {
            "project_size": float(request.form.get("project_size")),
            "team_size": int(request.form.get("team_size")),
            "team_experience": float(request.form.get("team_experience")),
            "requirement_clarity": request.form.get("requirement_clarity"),
            "requirement_volatility": float(request.form.get("requirement_volatility")),
            "development_methodology": request.form.get("development_methodology"),
            "schedule_constraint": request.form.get("schedule_constraint")
        }
        
        # 1. Prediction logic
        res = predict_project(input_data, artifacts)
        
        # 2. Save to DB
        new_project = Project(
            name=project_name,
            domain=request.form.get('domain'),
            project_size=input_data['project_size'],
            team_size=input_data['team_size'],
            team_experience=input_data['team_experience'],
            requirement_clarity=input_data['requirement_clarity'],
            requirement_volatility=input_data['requirement_volatility'],
            development_methodology=input_data['development_methodology'],
            schedule_constraint=input_data['schedule_constraint'],
            predicted_effort=res['effort'],
            predicted_cost_usd=0.0,
            predicted_cost_inr=res.get('cost_inr_raw', 0), # Store raw numeric value
            predicted_risk=res['risk'],
            created_by=current_user.id
        )
        
        db.session.add(new_project)
        db.session.commit()
        
        # 3. Log
        log = SystemLog(user_id=current_user.id, action="Project Created", details=f"Created project: {project_name}. Risk: {res['risk']}")
        db.session.add(log)
        db.session.commit()
        
        flash('Project estimation saved successfully!', 'success')
        if res.get('cost_warning'):
            flash(res['cost_warning'], 'warning')
        return redirect(url_for('project.view', project_id=new_project.id))

    return render_template('project/create.html')

@project_bp.route('/project/<int:project_id>')
@login_required
def view(project_id):
    project = Project.query.get_or_404(project_id)
    
    # Recalculate explanation for view (XAI live update)
    input_data = {
        "project_size": project.project_size,
        "team_size": project.team_size,
        "team_experience": project.team_experience,
        "requirement_clarity": project.requirement_clarity,
        "requirement_volatility": project.requirement_volatility,
        "development_methodology": project.development_methodology,
        "schedule_constraint": project.schedule_constraint
    }
    
    preds = predict_project(input_data, artifacts)
    reg_explanation = explain_regression(artifacts['effort_model'], artifacts['feature_names'], preds['processed_input'])
    risk_importance = explain_classification(artifacts['risk_model'], artifacts['feature_names'])
    human_explanation = generate_project_explanation(input_data, preds, reg_explanation, risk_importance)
    
    return render_template('project/view.html', project=project, reg_explanation=reg_explanation, human_explanation=human_explanation)

@project_bp.route('/project/delete/<int:project_id>', methods=['POST'])
@login_required
def delete(project_id):
    project = Project.query.get_or_404(project_id)
    if project.created_by != current_user.id and current_user.role != 'Admin':
        flash('Unauthorized.', 'danger')
        return redirect(url_for('project.dashboard'))
    
    db.session.delete(project)
    db.session.commit()
    flash('Project deleted.', 'info')
    return redirect(url_for('project.dashboard'))

@project_bp.route('/project/actual/<int:project_id>', methods=['POST'])
@login_required
def update_actual(project_id):
    project = Project.query.get_or_404(project_id)
    actual_cost = float(request.form.get('actual_cost'))
    project.actual_cost = actual_cost
    project.cost_variance = actual_cost - project.predicted_cost_inr
    db.session.commit()
    flash('Actual cost updated.', 'success')
    return redirect(url_for('project.view', project_id=project_id))

@project_bp.route('/export/csv')
@login_required
def export_csv():
    if current_user.role == 'Admin':
        projects = Project.query.all()
    else:
        projects = Project.query.filter_by(created_by=current_user.id).all()
    
    csv_data = export_projects_csv(projects)
    return send_file(csv_data, mimetype='text/csv', as_attachment=True, download_name='projects_report.csv')

@project_bp.route('/export/pdf/<int:project_id>')
@login_required
def export_pdf(project_id):
    project = Project.query.get_or_404(project_id)
    pdf_data = generate_project_pdf(project)
    return send_file(pdf_data, mimetype='application/pdf', as_attachment=True, download_name=f'project_{project.id}_report.pdf')
