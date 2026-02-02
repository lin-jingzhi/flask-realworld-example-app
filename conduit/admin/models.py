# -*- coding: utf-8 -*-
"""Admin models."""
import datetime as dt

from conduit.database import Column, Model, SurrogatePK, db


class SystemLog(SurrogatePK, Model):
    """System log model for tracking API requests."""

    __tablename__ = 'system_logs'
    endpoint = Column(db.String(200), nullable=False)
    method = Column(db.String(10), nullable=False)
    status_code = Column(db.Integer, nullable=False)
    latency = Column(db.Float, nullable=False)
    request_time = Column(db.DateTime, nullable=False, default=dt.datetime.utcnow)
    user_id = Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    user = db.relationship('User', backref=db.backref('system_logs', lazy='dynamic'))

    def __init__(self, endpoint, method, status_code, latency, user_id=None, **kwargs):
        """Create instance."""
        db.Model.__init__(self, endpoint=endpoint, method=method, status_code=status_code, 
                         latency=latency, user_id=user_id, **kwargs)

    def __repr__(self):
        """Represent instance as a unique string."""
        return '<SystemLog({endpoint!r}, {method!r}, {status_code!r})>'.format(
            endpoint=self.endpoint, method=self.method, status_code=self.status_code)
