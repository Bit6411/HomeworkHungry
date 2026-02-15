"""
Stores all the different tables HomeworkHungry will be using

ORM Data Types --> SQL Data Types
String(n) --> VARCHAR(n) : Stores a string containing up to and including n characters
CHAR(n) --> CHAR(n) : Stores a string exactly n characters long
(Signed) Integer --> INT : Stores integers, assuming signed, from -2147483648 to 2147483647
Boolean --> TINYINT : Maps True to 1 and False to 0
"""

from sqlalchemy import Column, ForeignKey, Integer, String, CHAR, Boolean, Date
from database import Base

# No need to specify autoincrement=True for id in MySQL, a primary_key that is an integer defaults to auto-increment
# nullable not specified for field defaults to true
# unique not specified for field defaults to None (which practically means False)
# unique=True implies index=True

class Role(Base):
    __tablename__ = "roles"
    
    role_id = Column(Integer, primary_key=True)
    role = Column(String(100), nullable=False, unique=True)

class User(Base):
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True)
    # role_id in "users" table is a foreign key that is mapped to role_id in "roles" table
    role_id = Column(Integer, ForeignKey("roles.role_id"), nullable=False)
    # A school_id can be NULL when dealing with home-schooled students and private tutors, but a primary key cannot be NULL
    school_id = Column(Integer, ForeignKey("schools.school_id"), nullable=True)
    # Index speeds up queries, beneficial as many queries are likely to be performed with this field, e.g. in login
    email = Column(String(254), nullable=False, unique=True, index=True)
    password = Column(String(255), nullable=False)
    first_name = Column(String(50))
    last_name = Column(String(50))
    active = Column(Boolean, nullable=True)

class School(Base):
    __tablename__ = "schools"

    school_id = Column(Integer, primary_key=True)
    school_name = Column(String(100), nullable=False)
    school_street = Column(String(100), nullable=False)
    school_town = Column(String(50), nullable=False)
    school_post_code = Column(String(30), nullable=False)

class Class(Base):
    __tablename__ = "classes"

    class_id = Column(Integer, primary_key=True)
    class_name = Column(String(100), nullable=False)
    class_code = Column(String(20), nullable=False, index=True)
    school_id = Column(Integer, ForeignKey("schools.school_id"), nullable=True, index=True)
    created_by_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)
    
    # Field below introduces redundancy
    # is_home_school_class = Column(Boolean, nullable=False)
    
    # invite_code is nullable as state-school classes will have students and teachers set by school admin
    invite_code = Column(CHAR(6), nullable=True, unique=True)

class ClassStudent(Base):
    __tablename__ = "class_students"

    # class_id and student_id form a composite primary key
    # a record cannot have duplicated class_id, student_id pairs
    class_id = Column(Integer, ForeignKey("classes.class_id"), primary_key=True)
    student_id = Column(Integer, ForeignKey("users.user_id"), primary_key=True)

class ClassTeacher(Base):
    __tablename__ = "class_teachers"

    # class_id and teacher_id form a composite primary key
    # a record cannot have duplicated class_id, teacher_id pairs
    class_id = Column(Integer, ForeignKey("classes.class_id"), primary_key=True)
    teacher_id = Column(Integer, ForeignKey("users.user_id"), primary_key=True)

class Homework(Base):
    __tablename__ = "homeworks"

    homework_id = Column(Integer, primary_key=True)
    class_id = Column(Integer, ForeignKey("classes.class_id"))
    created_by_id = Column(Integer, ForeignKey("users.user_id"))
    title = Column(String(100), nullable=False)
    description = Column(String(3000), nullable=False)
    set_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=False)
