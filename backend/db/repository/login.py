from sqlalchemy.orm import session
from db.models.user import User

def get_user_by_email(email : str, db : session):
    user = db.query(User).filter(User.email == email).first()
    return user