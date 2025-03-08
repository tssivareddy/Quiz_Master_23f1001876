from flask import render_template, request, redirect, url_for, flash, session, make_response
from flask_login import current_user, login_required
from models import db, Subject, Quiz, Question, Score
from datetime import datetime
from zoneinfo import ZoneInfo

def register_quiz_routes(app):
    
    @app.route('/take_quiz/<string:quiz_id>', methods=["GET", "POST"])
    @login_required
    def take_quiz(quiz_id):
        quiz = Quiz.query.get_or_404(quiz_id)
        current_time = datetime.now(ZoneInfo("Asia/Kolkata"))
        quiz_date = datetime.strptime(quiz.date_of_quiz, "%Y-%m-%d")
        quiz_date = quiz_date.replace(tzinfo=ZoneInfo("Asia/Kolkata"))
        if current_time < quiz_date:
            flash("This quiz is not available yet. Please check back on the scheduled date")
            return redirect(url_for('user_dashboard'))
        existing_score = Score.query.filter_by(user_id=current_user.id).join(Question).filter(Question.quiz_id == quiz.id).first()
        if existing_score:
            flash("You have already taken this quiz")
            return redirect(url_for('user_dashboard'))
        if request.method == "GET":
            session['quiz_started'] = True
            session['quiz_id'] = quiz_id
        
        response = make_response(render_template('take_quiz.html', quiz=quiz))
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response
    
    @app.route('/submit_quiz/<int:quiz_id>', methods=["POST"])
    @login_required
    def submit_quiz(quiz_id):
        quiz = Quiz.query.get_or_404(quiz_id)
        existing_score = Score.query.filter_by(user_id=current_user.id).join(Question).filter(Question.quiz_id == quiz.id).first()
        if existing_score:
            flash("You have already taken this quiz")
            return redirect(url_for('user_dashboard'))
        for question in quiz.questions:
            user_answer = request.form.get(f'question_{question.id}')
            user_answer_record = Score(
                user_id=current_user.id,
                question_id=question.id,
                selected_option=user_answer
            )
            db.session.add(user_answer_record)
        db.session.commit()
    
        session.pop('quiz_started', None)
        session.pop('quiz_id', None)
        return redirect(url_for('user_dashboard'))
    
    @app.route('/past_quiz', methods=["GET", "POST"])
    @login_required
    def past_quiz():
        subjects = Subject.query.all()
        attempted_quizzes = db.session.query(Question.quiz_id).join(Score).filter(Score.user_id == current_user.id).distinct().all()
        attempted_quiz_ids = [quiz_id for (quiz_id,) in attempted_quizzes]
        
        return render_template('past_quiz.html', subjects=subjects, attempted_quiz_ids=attempted_quiz_ids)