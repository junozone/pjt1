from datetime import datetime
from sqlalchemy import Column, Integer, String, DECIMAL, TIMESTAMP, ForeignKey, UniqueConstraint
from backend.config.database import db

class MonthlyAssignment(db.Model):
    __tablename__ = 'monthly_assignments'

    assignment_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    member_id = db.Column(db.Integer, db.ForeignKey('members.member_id', ondelete='CASCADE'), nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.project_id', ondelete='CASCADE'), nullable=False)
    year_month = db.Column(db.String(7), nullable=False)
    assignment_ratio = db.Column(db.DECIMAL(5,2), nullable=False, default=0)
    created_at = db.Column(db.TIMESTAMP, default=datetime.utcnow)
    updated_at = db.Column(db.TIMESTAMP, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        UniqueConstraint('member_id', 'project_id', 'year_month', name='unique_member_project_month'),
    )

    def to_dict(self):
        return {
            'assignment_id': self.assignment_id,
            'member_id': self.member_id,
            'project_id': self.project_id,
            'year_month': self.year_month,
            'assignment_ratio': float(self.assignment_ratio),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }