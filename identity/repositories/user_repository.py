from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from identity.core.exceptions import EmailAlreadyRegistered
from identity.models.user import User

class UserRepository:
    def __init__(self, db:Session):
        self.db=db

    def get_by_id(self, user_id:UUID)->User|None:
        return self.db.get(User, user_id)

    def get_by_email(self, email:str)->User|None:
        return self.db.scalar(select(User).where(User.email==email))

    def add(self, user:User)->User:
        # the UNIQUE constraint decides, so two simultaneous signups cannot both succeed
        self.db.add(user)
        try:
            self.db.commit()
        except IntegrityError as error:
            self.db.rollback()
            raise EmailAlreadyRegistered() from error
        self.db.refresh(user)
        return user
