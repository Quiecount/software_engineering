from app import db


class OrderImage(db.Model):
    __tablename__ = 'order_image'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_id = db.Column(db.Integer, db.ForeignKey('repair_order.id', ondelete='CASCADE'), nullable=False)
    image_path = db.Column(db.String(255), nullable=False)
    type = db.Column(db.Enum('report', 'repair'), nullable=False, default='report')
    created_at = db.Column(db.DateTime, nullable=False, default=db.func.now())

    def to_dict(self):
        return {
            'id': self.id,
            'order_id': self.order_id,
            'url': '/uploads/' + self.image_path,
            'type': self.type,
        }
