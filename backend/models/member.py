from datetime import datetime
from sqlalchemy import Column, Integer, String, DECIMAL, TIMESTAMP
from backend.config.database import db

class Member(db.Model):
    __tablename__ = 'members'

    member_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    member_name = db.Column(db.String(255), nullable=False)
    job_type = db.Column(db.String(100))
    unit_price = db.Column(db.DECIMAL(10,2), nullable=False, default=0)
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    monthly_assignments = db.relationship('MonthlyAssignment', backref='member', lazy=True, cascade='all, delete-orphan')
    monthly_actuals = db.relationship('MonthlyActual', backref='member', lazy=True, cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'member_id': self.member_id,
            'member_name': self.member_name,
            'job_type': self.job_type,
            'unit_price': float(self.unit_price),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }