from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
 pass

#used for all database-related tasks
db = SQLAlchemy(model_class=Base)