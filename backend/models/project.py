from datetime import datetime
from sqlalchemy import Column, Integer, String, Date, DECIMAL, Enum, Text, TIMESTAMP
from backend.config.database import db

class Project(db.Model):
    __tablename__ = 'projects'

    project_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    project_name = db.Column(db.String(255), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date)
    budget_amount = db.Column(db.DECIMAL(15,2), nullable=False, default=0)
    actual_amount = db.Column(db.DECIMAL(15,2), nullable=False, default=0)
    progress_rate = db.Column(db.DECIMAL(5,2), nullable=False, default=0)
    responsible_person = db.Column(db.String(255))
    related_persons = db.Column(db.Text)
    accounting_type = db.Column(db.Enum('software', 'expense', name='accounting_type'), nullable=False, default='expense')
    cost_category = db.Column(db.Enum('sales', 'cost', name='cost_category'), nullable=False, default='cost')
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    monthly_assignments = db.relationship('MonthlyAssignment', backref='project', lazy=True, cascade='all, delete-orphan')
    monthly_actuals = db.relationship('MonthlyActual', backref='project', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'project_id': self.project_id,
            'project_name': self.project_name,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'budget_amount': float(self.budget_amount),
            'actual_amount': float(self.actual_amount),
            'progress_rate': float(self.progress_rate),
            'responsible_person': self.responsible_person,
            'related_persons': self.related_persons,
            'accounting_type': self.accounting_type,
            'cost_category': self.cost_category,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }