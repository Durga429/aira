from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import json

Base = declarative_base()

class AuditRecord(Base):
    __tablename__ = 'audit_events'
    
    id = Column(Integer, primary_key=True)
    dag_id = Column(String(255))
    task_id = Column(String(255))
    run_id = Column(String(255))
    timestamp = Column(DateTime, default=datetime.utcnow)
    status = Column(String(50))
    details = Column(Text, nullable=True)

class AuditTrail:
    def __init__(self, db_path: str = "sqlite:///data/audit.db"):
        self.engine = create_engine(db_path)
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)

    def log_event(self, dag_id: str, task_id: str, run_id: str, status: str, details: dict = None):
        session = self.Session()
        try:
            details_str = json.dumps(details) if details else None
            record = AuditRecord(
                dag_id=dag_id,
                task_id=task_id,
                run_id=run_id,
                status=status,
                details=details_str
            )
            session.add(record)
            session.commit()
            print(f"Audit Logged: {status} for {task_id} in {dag_id}")
        finally:
            session.close()

    def get_events(self, dag_id: str = None, limit: int = 100):
        session = self.Session()
        try:
            query = session.query(AuditRecord).order_by(AuditRecord.timestamp.desc())
            if dag_id:
                query = query.filter_by(dag_id=dag_id)
            records = query.limit(limit).all()
            return [
                {
                    "id": r.id,
                    "dag_id": r.dag_id,
                    "task_id": r.task_id,
                    "run_id": r.run_id,
                    "timestamp": r.timestamp.isoformat(),
                    "status": r.status,
                    "details": json.loads(r.details) if r.details else None
                }
                for r in records
            ]
        finally:
            session.close()
