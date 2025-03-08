from flask import render_template, request
from flask_login import current_user, login_required
from models import Subject, Chapter, Quiz, Question, Score

def register_user_routes(app):
    @app.route('/')
    @login_required
    def user_dashboard():
        subjects = Subject.query.all()
        return render_template('user_dashboard.html', subjects=subjects)

    @app.route('/view_quiz_results/<int:quiz_id>', methods=["GET"])
    @login_required
    def view_quiz_results(quiz_id):
        quiz = Quiz.query.get_or_404(quiz_id)
        user_answers = Score.query.filter_by(user_id=current_user.id).join(Question).filter(Question.quiz_id == quiz_id).all()
        score = 0
        for user_answer in user_answers:
            if user_answer.selected_option is not None:
                user_answer_str = str(user_answer.selected_option).strip()
                if user_answer_str == str(user_answer.question.correct_option):
                    score += 1

        return render_template('view_quiz_results.html', quiz=quiz, user_answers=user_answers, score=score)
    @app.route('/search', methods=['GET'])
    def search():
        search_term = request.args.get('searchTerm')
        subjects = Subject.query.filter(Subject.name.like(f'%{search_term}%')).all()
        chapters = Chapter.query.filter(Chapter.name.like(f'%{search_term}%')).all()
        quizzes = Quiz.query.filter(Quiz.date_of_quiz.like(f'%{search_term}%')).all()
        return render_template(
            'search.html',
            search_term=search_term,
            subjects=subjects,
            chapters=chapters,
            quizzes=quizzes
        )