from flask import render_template, request, jsonify
from flask_login import current_user, login_required
from flask_mail import Mail, Message
from models import db, User, Subject, Chapter, Quiz, Question, Score, Complain
from flask_restful import Resource, reqparse, marshal_with, fields
from collections import defaultdict

# class ContactForm(FlaskForm):
#     Message = StringField('Describe Your Problem', validators=[DataRequired(), Length(10, 255)])
#     submit = SubmitField('Submit')

def register_user_routes(app, api):
    mail = Mail(app)
    app.config['MAIL_USERNAME'] = 'tirupatiharikrishnareddy@gmail.com' 
    app.config['MAIL_PASSWORD'] = 'hk280371'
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
    
    @app.route('/past_quiz', methods=["GET", "POST"])
    @login_required
    def past_quiz():
        subjects = Subject.query.all()
        attempted_quizzes = db.session.query(Question.quiz_id).join(Score).filter(Score.user_id == current_user.id).all()
        attempted_quiz_ids = [quiz_id for (quiz_id,) in attempted_quizzes]
        
        return render_template('past_quiz.html', subjects=subjects, attempted_quiz_ids=attempted_quiz_ids)
    
    @app.route('/search', methods=['GET'])
    @login_required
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
    
    contactArgs = reqparse.RequestParser()
    contactArgs.add_argument('message', type=str, required=True, help="Message cant be Blank")
    contactSchema={
        'id': fields.Integer,
        'email': fields.String,
        'message': fields.String
    }
    schemaMessage={
        'message':fields.String
    }
    
    @app.route('/help', methods=['GET'])
    @login_required
    def help():
        return render_template('help.html')
    
    @app.route('/graphs/<int:id>', methods=['GET'])
    @login_required
    def graphs(id):
        user = User.query.get_or_404(id)
        return render_template('graphs.html', user_id = user.id)

    class Contact(Resource):
        @login_required
        @marshal_with(contactSchema)
        def get(self):
            msgs = Complain.query.all()
            return msgs
        @marshal_with(schemaMessage)
        def post(self):
            user = User.query.filter_by(id = current_user.id).first()
            email = user.email

            arg = contactArgs.parse_args()
            message = arg['message']
            contact = Complain(email=email,message=message)
            db.session.add(contact)
            # msg = Message("Help Request", recipients=['MAIL_USERNAME'])
            # msg.body = f"Message from: {email}\n\n{message}"
            try:
                # mail.send(msg)
                db.session.commit()
                messageSent = {"message": "Message sent to addmin successfully"}
                return jsonify(messageSent), 200
            except Exception as e:
                # print(f"Error sending email: {e}")
                print(f"error is {e}")
                errorMessage={"error","couldn't send message try again later"}
                return errorMessage, 500
    api.add_resource(Contact, '/api/auth/contact')

    from sqlalchemy.orm import aliased

    class QuizStatisticsBySubject(Resource):
        def get(self, user_id):
            # Create aliased tables to prevent ambiguity
            chapter_alias = aliased(Chapter)
            subject_alias = aliased(Subject)

            # Start the query from the Score table
            quizzes = db.session.query(Quiz, chapter_alias, subject_alias) \
                .select_from(Score) \
                .join(Quiz, Quiz.id == Score.question_id) \
                .join(chapter_alias, chapter_alias.id == Quiz.chapter_id) \
                .join(subject_alias, subject_alias.id == chapter_alias.subject_id) \
                .filter(Score.user_id == user_id) \
                .all()

            # Prepare the data for charting
            subject_counts = defaultdict(int)

            for quiz, chapter, subject in quizzes:
                subject_counts[subject.name] += 1  # Count quizzes taken in each subject

            # Return the data as a JSON response
            data = {
                'labels': list(subject_counts.keys()),  # Subject names
                'values': list(subject_counts.values())  # Quiz counts
            }
            return data
    api.add_resource(QuizStatisticsBySubject, '/api/quiz_stats/<int:user_id>')