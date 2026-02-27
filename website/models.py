from . import db 
from flask_login import UserMixin 
from sqlalchemy.sql import func

class User(db.Model, UserMixin):
    tablename = 'user'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True)
    password = db.Column(db.String(150))
    fullName = db.Column(db.String(150))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(150))
    images = db.relationship("Images", backref="user_images")
    role = db.Column(db.String(150))

class Questionnaire(db.Model):
    __tablename__ = 'questionnaire'
    id = db.Column(db.Integer, primary_key=True)
    history = db.Column(db.String(150)) 
    work = db.Column(db.String(150))
    smell = db.Column(db.String(150))
    swing = db.Column(db.String(150))
    voice = db.Column(db.String(150))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    user = db.relationship("User", backref=db.backref("user", uselist=False))

class Images(db.Model):
    __tablename__ = 'image'
    id = db.Column(db.Integer, primary_key=True)
    img = db.Column(db.LargeBinary(length=(2**32)-1))    
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    result = db.Column(db.String(20))
    sensortest_id = db.Column(db.Integer(), db.ForeignKey('sensortest.id'))
    sensortest = db.relationship("SensorTest", backref=db.backref("sensortest_image", uselist=False))


class SensorTest(db.Model):
    __tablename__ ="sensortest"
    id = db.Column(db.Integer, primary_key=True)
    time_created = db.Column(db.DateTime(timezone=True), server_default=func.now())
    sensor_result = db.Column(db.String(20))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    user = db.relationship("User", backref=db.backref("user_sensortest", uselist=False))

class Sensors(db.Model):
    __tablename__="sensor"
    id = db.Column(db.Integer, primary_key=True)
    AcX = db.Column(db.Float())
    AcY = db.Column(db.Float())
    AcZ = db.Column(db.Float())
    GyX = db.Column(db.Float())
    GyY = db.Column(db.Float())
    GyZ = db.Column(db.Float())
    time = db.Column(db.Integer)
    sensortest_id = db.Column(db.Integer(), db.ForeignKey('sensortest.id'))
    sensortest = db.relationship("SensorTest", backref=db.backref("sensortest_sensor", uselist=False))

