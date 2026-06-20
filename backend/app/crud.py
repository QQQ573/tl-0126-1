from sqlalchemy.orm import Session
from datetime import datetime, date
from . import models, schemas


def calculate_age(birth_date: date) -> int:
    today = date.today()
    age = today.year - birth_date.year
    if (today.month, today.day) < (birth_date.month, birth_date.day):
        age -= 1
    return age


def get_student(db: Session, student_id: int):
    return db.query(models.Student).filter(
        models.Student.id == student_id,
        models.Student.deleted_at.is_(None)
    ).first()


def get_students(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    name: str = None,
    min_age: int = None,
    max_age: int = None,
):
    today = date.today()
    query = db.query(models.Student).filter(models.Student.deleted_at.is_(None))

    if name:
        query = query.filter(models.Student.name.contains(name))

    if min_age is not None:
        try:
            max_birth = today.replace(year=today.year - min_age)
        except ValueError:
            max_birth = today.replace(year=today.year - min_age, day=28)
        query = query.filter(models.Student.birth_date <= max_birth)

    if max_age is not None:
        try:
            min_birth = today.replace(year=today.year - max_age - 1)
        except ValueError:
            min_birth = today.replace(year=today.year - max_age - 1, day=28)
        query = query.filter(models.Student.birth_date > min_birth)

    total = query.count()
    students = query.offset(skip).limit(limit).all()

    items = []
    for student in students:
        student_dict = {c.name: getattr(student, c.name) for c in student.__table__.columns}
        student_dict['age'] = calculate_age(student.birth_date)
        items.append(student_dict)

    return total, items


def create_student(db: Session, student: schemas.StudentCreate):
    db_student = models.Student(**student.model_dump())
    db.add(db_student)
    db.commit()
    db.refresh(db_student)
    return db_student


def update_student(db: Session, student_id: int, student: schemas.StudentUpdate):
    db_student = get_student(db, student_id)
    if not db_student:
        return None
    update_data = student.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_student, key, value)
    db.commit()
    db.refresh(db_student)
    return db_student


def delete_student(db: Session, student_id: int):
    db_student = get_student(db, student_id)
    if not db_student:
        return None
    db_student.deleted_at = datetime.now()
    db.commit()
    return db_student


def get_camp(db: Session, camp_id: int):
    return db.query(models.Camp).filter(
        models.Camp.id == camp_id,
        models.Camp.deleted_at.is_(None)
    ).first()


def get_camps(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    camp_type: str = None,
    name: str = None,
):
    query = db.query(models.Camp).filter(models.Camp.deleted_at.is_(None))
    
    if camp_type:
        query = query.filter(models.Camp.camp_type == camp_type)
    if name:
        query = query.filter(models.Camp.name.contains(name))
    
    total = query.count()
    camps = query.offset(skip).limit(limit).all()
    return total, camps


def create_camp(db: Session, camp: schemas.CampCreate):
    db_camp = models.Camp(**camp.model_dump())
    db.add(db_camp)
    db.commit()
    db.refresh(db_camp)
    return db_camp


def update_camp(db: Session, camp_id: int, camp: schemas.CampUpdate):
    db_camp = get_camp(db, camp_id)
    if not db_camp:
        return None
    update_data = camp.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_camp, key, value)
    db.commit()
    db.refresh(db_camp)
    return db_camp


def delete_camp(db: Session, camp_id: int):
    db_camp = get_camp(db, camp_id)
    if not db_camp:
        return None
    db_camp.deleted_at = datetime.now()
    db.commit()
    return db_camp


def get_enrollment(db: Session, enrollment_id: int):
    return db.query(models.Enrollment).filter(
        models.Enrollment.id == enrollment_id,
        models.Enrollment.deleted_at.is_(None)
    ).first()


def get_enrollments(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    camp_id: int = None,
    student_id: int = None,
    payment_status: str = None,
):
    query = db.query(models.Enrollment).filter(models.Enrollment.deleted_at.is_(None))
    
    if camp_id:
        query = query.filter(models.Enrollment.camp_id == camp_id)
    if student_id:
        query = query.filter(models.Enrollment.student_id == student_id)
    if payment_status:
        query = query.filter(models.Enrollment.payment_status == payment_status)
    
    total = query.count()
    enrollments = query.offset(skip).limit(limit).all()
    return total, enrollments


def get_student_enrollments(db: Session, student_id: int):
    return db.query(models.Enrollment).filter(
        models.Enrollment.student_id == student_id,
        models.Enrollment.deleted_at.is_(None)
    ).order_by(models.Enrollment.enrollment_date.desc()).all()


def create_enrollment(db: Session, enrollment: schemas.EnrollmentCreate):
    db_enrollment = models.Enrollment(**enrollment.model_dump())
    db.add(db_enrollment)
    db.commit()
    db.refresh(db_enrollment)
    return db_enrollment


def update_enrollment(db: Session, enrollment_id: int, enrollment: schemas.EnrollmentUpdate):
    db_enrollment = get_enrollment(db, enrollment_id)
    if not db_enrollment:
        return None
    update_data = enrollment.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_enrollment, key, value)
    db.commit()
    db.refresh(db_enrollment)
    return db_enrollment


def delete_enrollment(db: Session, enrollment_id: int):
    db_enrollment = get_enrollment(db, enrollment_id)
    if not db_enrollment:
        return None
    db_enrollment.deleted_at = datetime.now()
    db.commit()
    return db_enrollment
