# -*- coding: utf-8 -*-
"""Admin models for system monitoring and logging."""
from conduit.database import Column, Model, db, SurrogatePK
from conduit.extensions import db as db_extension
from datetime import datetime


class SystemLog(SurrogatePK, Model):
    """System performance and request monitoring log."""
    
    __tablename__ = 'system_logs'
    
    timestamp = Column(db_extension.DateTime, nullable=False, default=datetime.utcnow, index=True)
    method = Column(db_extension.String(10), nullable=False, index=True)
    path = Column(db_extension.String(500), nullable=False, index=True)
    status_code = Column(db_extension.Integer, nullable=False, index=True)
    duration_ms = Column(db_extension.Integer, nullable=False, index=True)
    query_count = Column(db_extension.Integer, nullable=False, default=0)
    query_time_ms = Column(db_extension.Integer, nullable=False, default=0)
    remote_addr = Column(db_extension.String(45), nullable=True, index=True)
    user_agent = Column(db_extension.String(200), nullable=True)
    error_message = Column(db_extension.Text, nullable=True)
    
    def __repr__(self):
        return f'<SystemLog {self.method} {self.path} {self.status_code}>'
    
    @classmethod
    def get_recent_logs(cls, hours=24, limit=1000):
        """Get recent logs from the last N hours."""
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return cls.query.filter(cls.timestamp >= cutoff).order_by(cls.timestamp.desc()).limit(limit).all()
    
    @classmethod
    def get_error_logs(cls, hours=24, limit=100):
        """Get error logs (status_code >= 400) from the last N hours."""
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return cls.query.filter(
            cls.timestamp >= cutoff,
            cls.status_code >= 400
        ).order_by(cls.timestamp.desc()).limit(limit).all()
    
    @classmethod
    def get_performance_stats(cls, hours=24):
        """Get performance statistics for the last N hours."""
        from sqlalchemy import func
        from datetime import timedelta
        
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        
        stats = db_extension.session.query(
            func.avg(cls.duration_ms).label('avg_duration'),
            func.max(cls.duration_ms).label('max_duration'),
            func.min(cls.duration_ms).label('min_duration'),
            func.avg(cls.query_count).label('avg_queries'),
            func.avg(cls.query_time_ms).label('avg_query_time'),
            func.count(cls.id).label('total_requests')
        ).filter(cls.timestamp >= cutoff).first()
        
        return {
            'avg_duration_ms': float(stats.avg_duration) if stats.avg_duration else 0,
            'max_duration_ms': stats.max_duration or 0,
            'min_duration_ms': stats.min_duration or 0,
            'avg_queries': float(stats.avg_queries) if stats.avg_queries else 0,
            'avg_query_time_ms': float(stats.avg_query_time) if stats.avg_query_time else 0,
            'total_requests': stats.total_requests or 0
        }
    
    @classmethod
    def get_status_code_distribution(cls, hours=24):
        """Get distribution of status codes for the last N hours."""
        from sqlalchemy import func
        from datetime import timedelta
        
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        
        distribution = db_extension.session.query(
            cls.status_code,
            func.count(cls.id).label('count')
        ).filter(cls.timestamp >= cutoff).group_by(cls.status_code).all()
        
        return [{'status_code': item.status_code, 'count': item.count} for item in distribution]
    
    @classmethod
    def get_slow_requests(cls, threshold_ms=1000, hours=24, limit=50):
        """Get slow requests above threshold for the last N hours."""
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        
        return cls.query.filter(
            cls.timestamp >= cutoff,
            cls.duration_ms >= threshold_ms
        ).order_by(cls.duration_ms.desc()).limit(limit).all()
    
    @classmethod
    def cleanup_old_logs(cls, days=30):
        """Clean up logs older than N days."""
        from datetime import timedelta
        cutoff = datetime.utcnow() - timedelta(days=days)
        deleted_count = cls.query.filter(cls.timestamp < cutoff).delete()
        db_extension.session.commit()
        return deleted_count