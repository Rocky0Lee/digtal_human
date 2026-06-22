"""
dh_conversation 表模型
"""

from datetime import datetime, timezone
from config.db_config import table_name
from client.db_client import db


class DhConversation(db.Model):
    __tablename__ = table_name['conversation_table']

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    question = db.Column(db.Text, nullable=False, comment='问题')
    answer = db.Column(db.Text, nullable=False, comment='答案')
    file_name = db.Column(db.String(255), default=None, comment='来源文件名')
    file_type = db.Column(db.SmallInteger, default=0, comment='文件类型: 0=json, 1=csv')
    delete_flag = db.Column(db.SmallInteger, default=0, comment='删除标记: 0=未删除, 1=已删除')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), comment='创建时间')

    def to_dict(self):
        return {
            'id': self.id,
            'question': self.question,
            'answer': self.answer,
            'file_name': self.file_name,
            'file_type': self.file_type,
            'delete_flag': self.delete_flag,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None,
        }