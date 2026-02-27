from flask import Blueprint, render_template, request, flash, redirect, url_for
# from .models import User, Role
from .models import Questionnaire, User
import os
import bcrypt
from . import db
from flask_login import login_user, login_required, logout_user, current_user
from dotenv import load_dotenv
auth = Blueprint('auth', __name__) 
import pymysql
attempt = False
load_dotenv()

password = os.getenv("DB_PASSWORD")

def test():
    connection = pymysql.connect(
    host='localhost',
    user='root',
    port = 3307,
    password=password,
    db='pd'
)
    try:
        with connection.cursor() as cursor:
            sql = "SELECT user_id from questionnaire"
            cursor.execute(sql)
            trial = cursor.fetchall()
            print(trial)
    finally:
        connection.close()
    return trial

def test2():
    connection = pymysql.connect(
    host='localhost',
    user='root',
    port = 3307,
    password=password,
    db='pd'
)
    try:
          with connection.cursor() as cursor:
            sql = "SELECT MAX(ID) FROM user WHERE role='User';"
            cursor.execute(sql)
            user_id = cursor.fetchone()
            for i in user_id:
                new_user_id = i
    finally:
        connection.close() 
    return new_user_id



@auth.route("/login", methods = ["GET","POST"])
def login():
    global attempt
    if request.method == "POST":
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        # testing = test()
        # testing2 = test2()
        # for row in testing:
        #     for i in row:
        #         if i == testing2:
        #             attempt = True 
        if user:
            userbytes = password.encode('utf-8')
            if bcrypt.checkpw(userbytes, user.password.encode('utf-8')):
                flash("Logged in sucessfully!", category="success")
                login_user(user, remember = True)
                if "admin" in email:  
                    return redirect(url_for('views.staffhome'))
                if attempt == True:
                    return redirect(url_for('views.userhome'))
                else:
                    print(attempt)
                    attempt = True
                    return redirect(url_for('views.questionnaire'))
            else:
                flash("Incorrect password. Try again.", category ="error")
        else:
            flash("Account email does not exist.", category = "error")

    return render_template("login.html", user=current_user)

@auth.route("/logout", methods = ["GET","POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))

@auth.route("/sign-up", methods = ["GET","POST"])
def sign_up():
    if request.method == "POST":
        email = request.form.get('email')
        fullName= request.form.get("fullName")
        age = request.form.get('age')
        gender = request.form.get('gender')
        password1 = request.form.get("password1")
        password2 = request.form.get("password2")
        user = User.query.filter_by(email=email).first()
        if user:
            flash("Email already exists.", category = "error")
        elif len(email)<4:
            flash("Email must be greater than 4 characters.", category ="error")
        elif len(fullName) <5:
            flash("Full name must be greater than 5 characters.", category ="error")
        elif password1 != password2:
            flash("Passwords don\'t match.", category ="error")
        elif len(password1) <3:
            flash("Password must be at least 7 characters.", category ="error")
        elif age == "":
            flash("Age has not been specified.", category ="error")
        elif gender == "":
            flash("Gender has not been chosen.", category ="error")
        elif "admin" in email:
            userbytes = password2.encode('utf-8')
            user = User(
                email=email,
                fullName = fullName,
                password=bcrypt.hashpw(userbytes, bcrypt.gensalt()),
            )
            user.role = 'Admin'           
            db.session.add(user)
            db.session.commit()
            print("Staff added")
            return redirect(url_for("auth.login"))

        else:
            userbytes = password2.encode('utf-8')
            new_user = User(email=email, fullName=fullName, password= bcrypt.hashpw(userbytes, bcrypt.gensalt()))
            new_user.role = 'User'
            db.session.add(new_user)
            db.session.commit()
            # global new_user_id
            # new_user_id = new_user.id 
            flash("Account created successfully", category = "success")
            # questionnaire = Questionnaire()
            # questionnaire.user_id = new_user.id
            # db.session.add(questionnaire)
            # db.session.commit()
            return redirect(url_for("auth.login"))
            # return redirect(url_for("views.questionnaire"))
            # return render_template("questionnaire.html",user=current_user)


    return render_template("sign_up.html", user = current_user)