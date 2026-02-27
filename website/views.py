from flask import Flask, jsonify
import io
import bcrypt
import mysql.connector
import pandas as pd
from . import db
import numpy as np
from flask import Blueprint, render_template, request,  flash, redirect, abort ,url_for, send_file, session #Blueprint: has many urls , to use the template to see on screen render_template
from flask_login import login_required, current_user
from .models import User, Questionnaire, Images, Sensors, SensorTest
from keras.models import load_model
from keras.preprocessing import image
import tensorflow as tf
import numpy as npcls
from sqlalchemy import create_engine
from dotenv import load_dotenv
views = Blueprint('views', __name__) 
import base64
import os
from PIL import Image
import pymysql
from io import BytesIO
import csv
import threading
test = []
time = 0
acc = {"AcX":[],"AcY":[],"AcZ":[],"GyX":[],"GyY":[],"GyZ":[],"time":[],"user_id":[]}
field_names = ['AcX', 'AcY', 'AcZ','GyX','GyY','GyZ','time']
result=[]
sensor_result=[]
userid=0
val=0
x=False
lock = threading.Lock()
load_dotenv()

def most_frequent(List):
    return max(set(List), key = List.count)

#                                                        2D CNN

def loadmodel(path,weight):    
    json_file = open(path,'r')
    loaded_model_json = json_file.read()
    json_file.close()    
    loaded_model = tf.keras.models.model_from_json(loaded_model_json) 
    loaded_model.load_weights(weight)
    return loaded_model
 
def prepare_image(img):
    img = Image.open(BytesIO(img))
    img = img.resize((224,224),3)
    img = np.expand_dims(img, 0)
    return img  

def predict_result(img,path,weight):
    class_names = ['advanced', 'early', 'healthy', 'mid']   
    model = loadmodel(path,weight)    
    rpredict = model.predict(img)
    return class_names[np.argmax(rpredict[0])]

def predict_result2(path,weight):
    class_names = ["Advanced-PD","Early-PD","Healthy","Mid-PD"]
    model = loadmodel(path,weight)
    X_all = process_data()
    result = model.predict(X_all)
    classlist=[]
    for i in result:
        inverted = np.argmax(i)
        classlist.append(class_names[inverted])
    result1=most_frequent(classlist)

    return result1

#                                                      1D CNN

def convert_csv():
    dataframe1 = pd.DataFrame.from_dict(acc)
    dataframe1.to_csv('Healthy1.csv', index = False)

def generateTimeStepData(ts, fcol, tcol, ntimesteps):   
    X = []
    y = []
    dcol = ts.loc[:, fcol]
    lcol = ts.loc[:, tcol]
    for i in range(ntimesteps, dcol.shape[0]):
        X.append(list(dcol.loc[i-ntimesteps:i-1]))
        y.append(lcol[i])
    X, y = np.array(X), np.array(y)
    return X, y

def process_data():
    adata = pd.DataFrame.from_dict(acc)
    adata=adata.drop('time',axis=1)
    adata['label']='TBC'
    AcX, y_all =  generateTimeStepData(adata, "AcX", "label", 3)
    AcY, y_all =  generateTimeStepData(adata, "AcY", "label", 3)
    AcZ ,y_all =  generateTimeStepData(adata, "AcZ", "label", 3)
    GyX, y_all =  generateTimeStepData(adata, "GyX", "label", 3)
    GyY, y_all =  generateTimeStepData(adata, "GyY", "label", 3)
    GyZ, y_all =  generateTimeStepData(adata, "GyZ", "label", 3)
    X_all = np.concatenate((AcX, AcY, GyX, GyY), axis = 1)
    X_all =  np.concatenate((X_all, AcZ, GyZ), axis = 1 )
    X_all = X_all.reshape(X_all.shape[0], 3, 6).astype('float32') 
    return X_all

def rgba2rgb( rgba, background=(255,255,255) ):
    row, col, ch = rgba.shape
    if ch == 3:
        return rgba
    assert ch == 4, 'RGBA image has 4 channels.'
    rgb = np.zeros( (row, col, 3), dtype='float32' )
    r, g, b, a = rgba[:,:,0], rgba[:,:,1], rgba[:,:,2], rgba[:,:,3]
    a = np.asarray( a, dtype='float32') / 255.0
    R, G, B = background

    rgb[:,:,0] = r * a + (1.0 - a) * R
    rgb[:,:,1] = g * a + (1.0 - a) * G
    rgb[:,:,2] = b * a + (1.0 - a) * B

    return np.asarray( rgb, dtype='uint8' )

password = os.getenv("DB_PASSWORD")

def getId():
    global questionnaire_results
    connection = pymysql.connect(
    host='localhost',
    user='root',
    port = 3307,
    password=password,
    db='pd'
)
    try:
        with connection.cursor() as cursor:
            sql = "SELECT history,work,smell,swing,voice,id FROM questionnaire WHERE user_id = %s;"
            cursor.execute(sql,(current_user.id))
            for row in cursor.fetchall():
                # for i in row:
                #     if i != None:
                #         print(i)
                        questionnaire_results = {'history' : row[0], 'work': row[1], 'smell': row[2], 'swing' : row[3], 'voice' : row[4],'id':row[5]}
    finally:
        connection.close()
    return questionnaire_results




#                                                          WEB PAGES 

@views.route("/")
def home():
    # if current_user.is_authenticated:
        # questionnaire_Id = getId()['id']
        # return render_template("home.html",user=current_user,questionnaire_Id=questionnaire_Id)
    # else:
    return render_template("home.html",user=current_user)

@views.route("/user")
@login_required
def userhome():
    global x
    x=False
    if request.method == "GET":
        questionnaire_Id = getId()['id']
        connection = pymysql.connect(
        host='localhost',
        user='root',
        port = 3307,
        password=password,
        db='pd'
        )
        try:
          with connection.cursor() as cursor:
            sql = "SELECT TO_BASE64(img),result FROM image WHERE user_id = %s;"
            cursor.execute(sql,(current_user.id))
            home_latest_test = [{'latest_test':row[0],'latest_result':row[1]} for row in cursor.fetchall()]
            print(len(home_latest_test))
            if len(home_latest_test) > 0:
                last_result = home_latest_test[-1]['latest_result']
                last_image = home_latest_test[-1]['latest_test']
            else:
               last_result = None
               last_image = None 
        finally:
            connection.close()
    return render_template("userhome.html", user=current_user,questionnaire_Id=questionnaire_Id,last_result=last_result,last_image=last_image)

@views.route("/staff")
@login_required
def staffhome():
    user_role = current_user.role
    if user_role == 'Admin':
        return render_template("staffhome.html", user=current_user)
    else:
        flash("Sorry, you are not authorised to access the page", category = "error")
        return redirect(url_for('views.userhome'))

@views.route('/postjson', methods = ['POST'])
def postJsonHandler():
    if request.method == "POST" and x==True:
        global acc,time
        content = request.get_json()  
        AcX = round(content['AcX'],2)
        AcY = round(content['AcY'],2)
        AcZ = round(content['AcZ'],2)
        GyX = round(content['GyX'],2)
        GyY = round(content['GyY'],2)
        GyZ = round(content['GyZ'],2)
        acc["AcX"].append(AcX)
        acc["AcY"].append(AcY)
        acc["AcZ"].append(AcZ)
        acc["GyX"].append(GyX)
        acc["GyY"].append(GyY)
        acc["GyZ"].append(GyZ)
        acc["time"].append(time)
        print(content)

        time +=1
    return acc

@views.route("/userlist", methods=['POST','GET'])
@login_required
def showUserlist():
    global userid
    if request.method == "GET":
        name = 'user'
        connection = pymysql.connect(
        host='localhost',
        user='root',
        port = 3307,
        password=password,
        db='pd'
        )
        try:
            with connection.cursor() as cursor:
                # Prepare the select statement
                sql = "SELECT id, fullName, email FROM user WHERE role = 'User';"
                # sql = "SELECT TO_BASE64(img) FROM image WHERE user_id = %s;"
                cursor.execute(sql)
                userlist = cursor.fetchall()
                userlist_text = [{'id':row[0],'fullName': row[1], 'email': row[2]} for row in userlist]
                print(userlist_text)
            #flash("Sorry, you are not authorised to access the page", category = "error")
        finally:
            connection.close() 
    if request.method == "POST":
        userid = request.form.get('myButton')
        print(userid)
        return(redirect('/dashboard'))
    return render_template("userlist.html",user=current_user,userlist_text=userlist_text)


@views.route("/dashboard", methods=['POST', 'GET'])
@login_required
def showDashboard():
    global snsr_text,val,userid
    # questionnaire_Id = getId()['id']
    if request.method == "GET":
        name = 'user'
        connection = pymysql.connect(
        host='localhost',
        user='root',
        port = 3307,
        password=password,
        db='pd'
        )
        try:
            with connection.cursor() as cursor:
                # Prepare the select statement
                sql = "SELECT s.id,u.fullname, to_base64(i.img), i.result, s.sensor_result, s.time_created FROM user AS u, image AS i, sensortest AS s  WHERE u.id = i.user_id AND s.user_id = u.id AND i.user_id = s.user_id AND i.sensortest_id= s.id AND u.id =  %s;"
                # sql = "SELECT TO_BASE64(img) FROM image WHERE user_id = %s;"
                cursor.execute(sql,userid)
                snsrtest = cursor.fetchall()
                snsrtest_text = [{'id':row[0],'fullName': row[1],'img':row[2],'result':row[3],'sensor_result':row[4],'time_created':row[5].strftime("%c")} for row in snsrtest]
                print(snsrtest_text)
            #flash("Sorry, you are not authorised to access the page", category = "error")
        finally:
            connection.close() 

    if request.method == "POST":
        val = request.form.get('myButton')
        print(val)
        return(redirect('/graph'))
    return render_template("dashboard.html",user = current_user,snsrtest_text=snsrtest_text)

@views.route("/graph")
@login_required
def showGraph():
    global val
    # questionnaire_Id = getId()['id']
    if request.method == "GET":
        name = 'user'
        connection = pymysql.connect(
        host='localhost',
        user='root',
        port = 3307,
        password=password,
        db='pd'
        )
        try:
            with connection.cursor() as cursor:
                sql = "SELECT id,AcX,AcY,AcZ,GyX,GyY,GyZ,time FROM sensor WHERE sensortest_id = %s"
                cursor.execute(sql,(val))   
                snsr = cursor.fetchall()
                print(snsr)
                snsr_text = [{'id':row[0],'AcX': row[1], 'AcY': row[2],'AcZ':row[3],'GyX':row[4],'GyY':row[5],'GyZ':row[6],'time':row[7]} for row in snsr]
                print(snsr_text)
                print()
                labAcX=[]
                labAcY=[]
                labAcZ=[]
                labGyX=[]
                labGyY=[]
                labGyZ=[]
                timelist=[]
                for d in snsr_text:
                    labAcX.append(d['AcX'])
                    labAcY.append(d['AcY'])
                    labAcZ.append(d['AcZ'])
                    labGyX.append(d['GyX'])
                    labGyY.append(d['GyY'])
                    labGyZ.append(d['GyZ'])
                    timelist.append(d['time'])
                print(labGyZ)
        
        finally:
            connection.close()  
    return render_template("graph.html",user = current_user,labels=timelist,labAcX=labAcX,labAcY=labAcY,labAcZ=labAcZ,labGyX=labGyX,labGyY=labGyY,labGyZ=labGyZ)

@views.route("/questionnaire/new",methods = ["GET","POST"])
@login_required
def questionnaire(): 
    global x,work,smell,swing,voice,fam_history
    x = False 
    if request.method == "POST":    
        fam_history = request.form['history']
        work = request.form['work']
        smell = request.form['smell']
        swing = request.form['swing']
        voice = request.form['voice']
        age = request.form['age']
        gender = request.form['gender']
        user_id = current_user.id
        if fam_history == "" or work == "" or smell == "" or swing == "" or voice == "" or age == "" or gender == "":
            flash("Not all questions have been answered. Please answer all the questions. ", category ="error")
        else:
            new_questionnaire = Questionnaire(history = fam_history, work=work, smell = smell, swing = swing, voice = voice, user_id=user_id)
            # user = User.query.filter_by(id=current_user.id).first()
            # user.age = age
            # user.gender = gender
            db.session.add(new_questionnaire)
            db.session.commit()
            flash("Questionnaire has been submitted", category = "success")
            return redirect(url_for("views.userhome"))
    else:
        return render_template("questionnaire.html",user=current_user)

@views.route("/questionnaire/<int:questionnaire_id>", methods = ["GET","POST"])
@login_required
def updateQuestionnaire(questionnaire_id): 
    if request.method == "GET":
        questionnaire_Id = getId()['id']
        print(questionnaire_Id)
        questionnaire_history = getId()['history']
        questionnaire_work = getId()['work']
        questionnaire_smell = getId()['smell']
        questionnaire_voice = getId()['voice']
        questionnaire_swing = getId()['swing']
        print(questionnaire_smell)
        return render_template("questionnaire.html",user=current_user,questionnaire_history=questionnaire_history,questionnaire_smell=questionnaire_smell,questionnaire_work=questionnaire_work,questionnaire_swing=questionnaire_swing,questionnaire_voice=questionnaire_voice,questionnaire_Id=questionnaire_Id)
    
    if request.method == "POST":    
        history = request.form['history']
        work = request.form['work']
        smell = request.form['smell']
        swing = request.form['swing']
        voice = request.form['voice']
        user_id = current_user.id
        questionnaire = Questionnaire.query.filter_by(user_id=user_id).first()
        questionnaire.history = history
        questionnaire.work = work
        questionnaire.smell = smell
        questionnaire.swing = swing
        questionnaire.voice = voice
        db.session.commit()
        flash("Questionnaire has been updated", category = "success")
        return redirect(url_for('views.userhome'))
    # else:
    #     return render_template("questionnaire.html",user=current_user, questionnaire_id = questionnaire_id)

    

@views.route("/draw",methods = ["GET","POST"])
@login_required
def draw():
    global x,acc,time,result,sensor_result
    user_id = current_user.id 
    questionnaire_Id = getId()['id']
    if request.method == "GET":
        x=True
        acc = {"AcX":[],"AcY":[],"AcZ":[],"GyX":[],"GyY":[],"GyZ":[],"time":[]}
        time=0
        return render_template("draw.html", user = current_user,questionnaire_Id=questionnaire_Id)

    if request.method == "POST":
        x=False
        output = request.form["jsvar"]
        img_output = base64.b64decode(output.split(',')[1])
        image = (Image.open(Image.io.BytesIO(img_output)))
        image = np.array(image.resize((224,224),3))
        image = rgba2rgb(image)
        image = image / 255.0
        img = np.expand_dims(image, 0)
        presult = predict_result(img,'./website/model1.json','./website/my_model1.h5') 
        result = str(presult)
        sensor_result = predict_result2('./website/model_sensor.json','./website/accelerometer_model.h5')
        sensortest= SensorTest(sensor_result=sensor_result, user_id = user_id)
        db.session.add(sensortest)
        db.session.commit()

        connection = pymysql.connect(
        host='localhost',
        user='root',
        port = 3307,
        password=password,
        db='pd'
        )


        with connection.cursor() as cursor:
            # Prepare the select statement
            sql = "SELECT id FROM sensortest ORDER BY ID DESC LIMIT 1;"
            # sql = "SELECT TO_BASE64(img) FROM image WHERE user_id = %s;"
            cursor.execute(sql)
            row = cursor.fetchall()


        image = Images(img = img_output, user_id = user_id,result=result,sensortest_id=row[0][0])
        acc1 = pd.DataFrame.from_dict(acc)
        acc1['sensortest_id']=row[0][0]
        acc1 = acc1.reset_index(drop=True)
        acc2=acc1.values.tolist()
        try:
            cursor=connection.cursor()
            #values = list(zip(acc2['AcX'], acc2['AcX'], acc2['AcZ'], acc2['GyX'], acc2['GyY'], acc2['GyZ'], acc2['time'],acc2['user_id']))
            query = "INSERT INTO sensor (AcX, AcY ,AcZ ,GyX ,GyY ,GyZ ,time ,sensortest_id) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)"
            cursor.executemany(query,acc2)
            connection.commit()
        finally:
            cursor.close()
            connection.close()  
        db.session.add(image)
        db.session.commit()
        return redirect("/results")
    
    
@views.route("/results",methods=["GET"])
@login_required
def results():
    if request.method == "GET":
        questionnaire_Id = getId()['id']
        return render_template("results.html", user=current_user,result=result,sensor_result=sensor_result,questionnaire_Id=questionnaire_Id)

@views.route("/upload",methods = ["GET","POST"])
@login_required
def upload():
    global result,x,lock,questionnaire_Id
    questionnaire_Id = getId()['id']
    if request.method == "GET":
        return render_template("upload.html", user = current_user,name='user',questionnaire_Id=questionnaire_Id)
    if request.method == "POST":
        startSensor = request.form.get('startSensor')
        print(startSensor)
        with lock:
            if startSensor == 'True':
                x=True
        print(x)
        print()
        endSensor = request.form.get('endSensor')
        print(request.form)
        with lock:
            if endSensor == 'False':
                x=False
        print(x)
        image_upload = None
        while image_upload is None:
            if 'image_upload' in request.files:
                image_upload = request.files['image_upload']

        img_output_upload = image_upload.read()
        img_string = base64.b64encode(img_output_upload).decode()
        image_processed = prepare_image(img_output_upload)
        presult = predict_result(image_processed,'./website/model1.json','./website/my_model1.h5') 
        result = str(presult)
        print(result)
        user_id = current_user.id 
        image = Images(img = img_output_upload, user_id = user_id,result = result)
        db.session.add(image)
        db.session.commit() 
        return render_template("upload.html",user = current_user,result=result,name='user',img_string=img_string,questionnaire_Id=questionnaire_Id)

@views.route("/history",methods = ["GET"])
@login_required
def history():
    if request.method == "GET":
        questionnaire_Id = getId()['id']
        connection = pymysql.connect(
        host='localhost',
        user='root',
        port = 3307,
        password=password,
        db='pd'
        )

        try:
          with connection.cursor() as cursor:
            # Prepare the select statement
            sql = "SELECT to_base64(i.img), s.time_created, i.result, s.sensor_result FROM image AS i, sensortest AS s WHERE i.sensortest_id =s.id AND i.user_id = %s;"
            # sql = "SELECT TO_BASE64(img) FROM image WHERE user_id = %s;"
            cursor.execute(sql,(current_user.id))
        
            json_text = [{'drawings': row[0], 'time_created': row[1].strftime("%c"),'result':row[2],'sensor_result':row[3]} for row in cursor.fetchall()]

        finally:
            connection.close() 
    return render_template("history.html",user = current_user,json_text=json_text,questionnaire_Id=questionnaire_Id)

@views.route("/improve",methods = ["GET","POST"])
@login_required
def improve():
    if request.method == "GET":
        questionnaire_Id = getId()['id']
        return render_template("improve.html", user = current_user,questionnaire_Id=questionnaire_Id)

@views.route("/downloadCSV",methods = ["POST"]) 
def downloadCSV():
    connection = pymysql.connect(
    host='localhost',
    user='root',
    port = 3307,
    password=password,
    db='pd'
    )

    try:
        with connection.cursor() as cursor:
        # Prepare the select statement
            sql = "SELECT AcX,AcY,AcZ,GyX,GyY,GyZ,time FROM sensor WHERE sensortest_id = %s;"
            # sql = "SELECT TO_BASE64(img) FROM image WHERE user_id = %s;"
            cursor.execute(sql,(val))   
            snsr = cursor.fetchall()
        
            snsr_text = [{'AcX': row[0], 'AcY': row[1],'AcZ':row[2],'GyX':row[3],'GyY':row[4],'GyZ':row[5],'time':row[6]} for row in snsr]
            df = pd.DataFrame(snsr_text)
            df_csv = df.to_csv(index=False)
                # Create a string buffer
            buf_str = io.StringIO(df_csv)

            # Create a bytes buffer from the string buffer
            buf_byt = io.BytesIO(buf_str.read().encode("utf-8"))
            
            # Return the CSV data as an attachment
            return send_file(buf_byt,
                            mimetype="text/csv",
                            as_attachment=True,
                            download_name="data.csv")

    finally:
        connection.close() 


