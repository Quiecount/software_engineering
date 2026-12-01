from app import db


class RepairOrder(db.Model):
    __tablename__ = 'repair_order'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    order_no = db.Column(db.String(30), unique=True, nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    worker_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    category = db.Column(
        db.Enum('water', 'electric', 'furniture', 'door', 'network', 'other'),
        nullable=False)
    building = db.Column(db.String(20), nullable=False)
    room = db.Column(db.String(20), nullable=False)
    description = db.Column(db.Text, nullable=False)
    appointment = db.Column(db.String(50))
    scheduled_date = db.Column(db.Date)
    materials = db.Column(db.String(500))
    cost = db.Column(db.Numeric(10, 2))
    dispatch_type = db.Column(db.Enum('manual', 'auto', 'grab'), nullable=False, default='manual')
    status = db.Column(
        db.Enum('submitted', 'assigned', 'repairing', 'completed', 'rated'),
        nullable=False, default='submitted')
    created_at = db.Column(db.DateTime, nullable=False, default=db.func.now())
    assigned_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)

    student = db.relationship('User', foreign_keys=[student_id], backref='orders')
    worker = db.relationship('User', foreign_keys=[worker_id], backref='handled_orders')

    def to_dict(self, with_relations=False):
        data = {
            'id': self.id,
            'order_no': self.order_no,
            'student_id': self.student_id,
            'worker_id': self.worker_id,
            'category': self.category,
            'building': self.building,
            'room': self.room,
            'description': self.description,
            'appointment': self.appointment,
            'scheduled_date': self.scheduled_date.strftime('%Y-%m-%d') if self.scheduled_date else None,
            'materials': self.materials,
            'cost': float(self.cost) if self.cost is not None else None,
            'dispatch_type': self.dispatch_type,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else None,
            'assigned_at': self.assigned_at.strftime('%Y-%m-%d %H:%M') if self.assigned_at else None,
            'completed_at': self.completed_at.strftime('%Y-%m-%d %H:%M') if self.completed_at else None,
        }
        if with_relations:
            data['student_name'] = self.student.name if self.student else None
            data['student_phone'] = self.student.phone if self.student else None
            data['worker_name'] = self.worker.name if self.worker else None
            data['worker_phone'] = self.worker.phone if self.worker else None
            data['worker_specialty'] = self.worker.specialty if self.worker else None
        return data
