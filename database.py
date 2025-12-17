from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # Relationship to jobs
    jobs = db.relationship('Job', backref='project', lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'created_at': self.created_at.isoformat()
        }

class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    
    status = db.Column(db.String(20), default='queued') # queued, running, done, failed
    model_name = db.Column(db.String(50), default='yolov8n.pt')
    epochs = db.Column(db.Integer, default=10)
    batch_size = db.Column(db.Integer, default=16)
    imgsz = db.Column(db.Integer, default=640)
    device = db.Column(db.String(20), default='0') # '0' for GPU, 'cpu' for CPU
    
    created_at = db.Column(db.DateTime, default=datetime.now)
    started_at = db.Column(db.DateTime, nullable=True)
    finished_at = db.Column(db.DateTime, nullable=True)
    
    log_file = db.Column(db.String(200)) # Path to log file
    
    def to_dict(self):
        return {
            'id': self.id,
            'project_id': self.project_id,
            'status': self.status,
            'model_name': self.model_name,
            'epochs': self.epochs,
            'batch_size': self.batch_size,
            'imgsz': self.imgsz,
            'created_at': self.created_at.isoformat(),
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'finished_at': self.finished_at.isoformat() if self.finished_at else None
        }
