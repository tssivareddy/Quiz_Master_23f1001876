from flask import render_template, request, redirect, url_for, flash
from flask_login import current_user, login_required
from functools import wraps
from models import db, User, Subject, Chapter, Quiz, Question, Score
from datetime import datetime

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash("You do not have permission to access this page.", "danger")
            return redirect(url_for('user_dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def register_admin_routes(app):
    @app.route('/admin/dashboard')
    @login_required
    @admin_required
    def admin_dashboard():
        subjects = Subject.query.all()
        return render_template('admin_dashboard.html', subjects=subjects)

    @app.route('/admin/users')
    @login_required
    @admin_required 
    def admin_users():
        users = User.query.all()
        return render_template('admin_users.html', users=users)

    @app.route('/delete/<string:id>', methods=['GET'])
    @login_required
    @admin_required
    def delete_user(id):
        user = User.query.filter_by(id=id).first()
        if user:
            db.session.delete(user)
            db.session.commit()
            flash('User has been deleted successfully')
        else:
            flash('User not found')

        return redirect(url_for('admin_users'))

    @app.route('/admin/add_subject', methods=["GET", "POST"])
    @login_required
    @admin_required
    def add_subject():
        if request.method == "POST":
            name = request.form.get('name')
            description = request.form.get('description')
            if not name:
                flash("Subject name is required.", "danger")
                return redirect(url_for('add_subject'))

            new_subject = Subject(name=name, description=description)
            db.session.add(new_subject)
            db.session.commit()
            flash("Subject added successfully!", "success")
            return redirect(url_for('admin_dashboard'))

        return render_template('add_subject.html')

    @app.route('/view_subject/<string:id>', methods=["GET", "POST"])
    @login_required
    def view_subject(id):
        subject = Subject.query.get_or_404(id) 
        if not subject:
            flash('Subject not found!', 'danger')
            return redirect(url_for('admin_dashboard'))
        return render_template('view_subject.html', subject=subject)

    @app.route('/admin/delete_subject/<string:id>', methods=["GET", "POST"])
    @login_required
    @admin_required
    def delete_subject(id):
        subject = Subject.query.get_or_404(id) 
        if not subject:
            flash('Subject not found!', 'danger')
            return redirect(url_for('admin_dashboard'))
        else:
            db.session.delete(subject)
            db.session.commit()
            flash('Subject has been deleted successfully')
        return render_template('view_subject.html', subject=subject, Chapter= Chapter)

    @app.route('/admin/add_chapter/<int:subject_id>', methods=["GET", "POST"])
    @login_required
    @admin_required
    def add_chapter(subject_id):
        subject = Subject.query.get_or_404(subject_id)
        if request.method == "POST":
            name = request.form.get('name')
            description = request.form.get('description')
            if not name:
                flash("Chapter name is required.", "danger")
                return redirect(url_for('add_chapter', id=subject_id))

            new_chapter = Chapter(name=name, description=description, subject_id=subject_id)
            db.session.add(new_chapter)
            db.session.commit()
            flash("Chapter added successfully!", "success")
            return redirect(url_for('view_subject', id=subject_id))

        return render_template('add_chapter.html', subject=subject)

    @app.route('/admin/delete_chapter/<int:id>', methods=["GET", "POST"])
    @login_required
    @admin_required
    def delete_chapter(id):
        chapter = Chapter.query.get_or_404(id) 
        if not chapter:
            flash('Chapter not found', 'danger')
            return redirect(url_for('view_subject.html', id=chapter.subject_id))
        else:
            db.session.delete(chapter)
            db.session.commit()
            flash('Subject has been deleted successfully')
        return render_template(url_for('view_subject.html', id=chapter.subject_id))

    @app.route('/admin/chapter/<int:chapter_id>')
    @login_required
    def view_chapter(chapter_id):
        chapter = Chapter.query.get_or_404(chapter_id) 
        return render_template('view_chapter.html', chapter=chapter)

    @app.route('/admin/add_quiz/<int:chapter_id>', methods=["GET", "POST"])
    @login_required
    @admin_required
    def add_quiz(chapter_id):
        chapter = Chapter.query.get_or_404(chapter_id)
        if request.method == "POST":
            date_of_quiz = request.form.get('date_of_quiz')
            time_duration = request.form.get('time_duration')
            remarks = request.form.get('remarks')
            try:
                datetime.strptime(time_duration, "%H:%M")
            except ValueError:
                flash("Invalid time duration format. Please use HH:MM.", "danger")
                return render_template('view_chapter.html', chapter=chapter)
            if not date_of_quiz or not time_duration:
                flash("Date and duration are required.", "danger")
                return render_template('view_chapter.html', chapter=chapter)
            new_quiz = Quiz(chapter_id=chapter_id, date_of_quiz=date_of_quiz, time_duration=time_duration, remarks=remarks)
            db.session.add(new_quiz)
            db.session.commit()
            flash("Quiz added successfully!", "success")
            return render_template('view_chapter.html', chapter=chapter)

        return render_template('add_quiz.html', chapter=chapter)

    @app.route('/admin/delete_quiz/<int:quiz_id>', methods=["GET", "POST"])
    @login_required
    @admin_required
    def delete_quiz(quiz_id):
        quiz = Quiz.query.get_or_404(quiz_id)
        chapter_id = quiz.chapter_id
        db.session.delete(quiz)
        db.session.commit()
        flash("Quiz deleted successfully!", "success")
        return redirect(url_for('view_chapter', chapter_id=chapter_id))

    @app.route('/admin/view_quiz/<string:quiz_id>', methods=["GET", "POST"])
    @login_required
    @admin_required
    def view_quiz(quiz_id):
        quiz = Quiz.query.get_or_404(quiz_id) 
        if not quiz:
            flash('Quiz not found!', 'danger')
            return redirect(url_for('admin_dashboard'))
        return render_template('view_quiz.html', quiz=quiz)


    @app.route('/admin/add_question/<int:quiz_id>', methods=["GET", "POST"])
    @login_required
    @admin_required
    def add_question(quiz_id):
        quiz = Quiz.query.get_or_404(quiz_id)
        if request.method == "POST":
            question_statement = request.form.get('question_statement')
            option1 = request.form.get('option1')
            option2 = request.form.get('option2')
            option3 = request.form.get('option3')
            option4 = request.form.get('option4')
            correct_option = request.form.get('correct_option')
            if not question_statement or not option1 or not option2 or not option3 or not option4 or not correct_option:
                flash("All fields are required.", "danger")
                return redirect(url_for('add_question', quiz_id=quiz_id))

            new_question = Question(
                quiz_id=quiz_id,
                question_statement=question_statement,
                option1=option1,
                option2=option2,
                option3=option3,
                option4=option4,
                correct_option=correct_option
            )
            db.session.add(new_question)
            db.session.commit()
            flash("Question added successfully!", "success")
            return redirect(url_for('admin_dashboard'))

        return render_template('add_question.html', quiz=quiz)

    @app.route('/delete_question/<int:question_id>', methods=["GET"])
    @login_required
    @admin_required
    def delete_question(question_id):
        question = Question.query.get_or_404(question_id)
        quiz_id = question.quiz_id
        db.session.delete(question)
        db.session.commit()
        flash("Question deleted successfully!", "success")
        return redirect(url_for('view_quiz', quiz_id=quiz_id))
    
    @app.route('/view_more/<int:user_id>/<int:quiz_id>', methods=["GET"])
    @login_required
    def view_more(quiz_id, user_id):
        quiz = Quiz.query.get_or_404(quiz_id)
        scores = Score.query.filter_by(user_id=user_id).join(Question).filter(Question.quiz_id == quiz_id).all()
        user_answers = {score.question_id: score.selected_option for score in scores}
        return render_template('view_more.html', quiz=quiz, user_answers=user_answers)
    
    @app.route('/view_results/<int:user_id>', methods=["GET"])
    @login_required
    def view_results(user_id):
        user  = User.query.filter_by(id=user_id).first()
        user_scores = Score.query.filter_by(user_id=user_id).join(Question).join(Quiz).all()
        quizzes = {}
        for score in user_scores:
            quiz_id = score.question.quiz_id
            if quiz_id not in quizzes:
                quizzes[quiz_id] = {
                    'quiz': score.question.quiz,
                    'user_answers': [],
                    'score': 0
                }
            quizzes[quiz_id]['user_answers'].append({
                'question_statement': score.question.question_statement,
                'selected_option': str(score.selected_option) if score.selected_option else None,
                'correct_option': str(score.question.correct_option)
            })
            if score.selected_option is not None:
                user_answer_str = str(score.selected_option).strip()
                if user_answer_str == str(score.question.correct_option):
                    quizzes[quiz_id]['score'] += 1
        return render_template('view_results.html', quizzes=quizzes, user = user)
    
    # @app.route('/admin/admin_graph/<int:user_id>', methods=["GET", "POST"])
    # @login_required
    # @admin_required
    # def admin_graph(user_id):
    #     quiz = Quiz.query.get_or_404(user_id) 
    #     return render_template('view_quiz.html', quiz=quiz)