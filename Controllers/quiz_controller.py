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
        quiz_date = datetime.strptime(quiz.date_of_quiz, "%Y-%m-%d").date()  # Convert to just the date

        # Ensure current date matches quiz date
        if current_time.date() != quiz_date:
            flash("This quiz is not available today. Please check back on the scheduled date.")
            return redirect(url_for('user_dashboard'))

        # Check if the user has already taken the quiz
        existing_score = Score.query.filter_by(user_id=current_user.id).join(Question).filter(Question.quiz_id == quiz.id).first()
        if existing_score:
            flash("You have already taken this quiz")
            return redirect(url_for('user_dashboard'))

        if request.method == "GET":
            session['quiz_started'] = True
            session['quiz_id'] = quiz_id
        
        # Render quiz page
        response = make_response(render_template('take_quiz.html', quiz=quiz))
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        return response
    
    @app.route('/submit_quiz/<int:quiz_id>', methods=["POST"])
    @login_required
    def submit_quiz(quiz_id):
        quiz = Quiz.query.get_or_404(quiz_id)

        # Ensure the user has started the quiz
        if not session.get('quiz_started', False):
            flash("You have not started the quiz yet.")
            return redirect(url_for('take_quiz', quiz_id=quiz_id))

        # Check if the user has already taken the quiz
        existing_score = Score.query.filter_by(user_id=current_user.id).join(Question).filter(Question.quiz_id == quiz.id).first()
        if existing_score:
            flash("You have already taken this quiz")
            return redirect(url_for('user_dashboard'))

        # Process the quiz answers and store them in the Score table
        for question in quiz.questions:
            user_answer = request.form.get(f'question_{question.id}')

            if user_answer:  # Only save answers that the user has chosen
                # Save the answer to the database
                user_answer_record = Score(
                    user_id=current_user.id,
                    question_id=question.id,
                    selected_option=user_answer
                )
                db.session.add(user_answer_record)

        # Commit answers to the database
        db.session.commit()

        # Clean up session
        session.pop('quiz_started', None)
        session.pop('quiz_id', None)

        # Redirect back to the user dashboard
        return redirect(url_for('user_dashboard'))

