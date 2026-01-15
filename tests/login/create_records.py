"""
Run using "python -m tests.login.create_records" in HomeworkHungry root directory

BEFORE: Create sample records in users, roles, and schools tables
for testing login system

NOW: Create sample records for ALL tables (eventually)
"""

from faker import Faker

from models import Role, User, School, Class, ClassStudent, ClassTeacher
from database import Base, engine, SessionLocal
from auth import hash_password

db = SessionLocal()

fake = Faker()

# Drop all tables first so no duplicate records are created
Base.metadata.drop_all(bind=engine)

# Create all database tables defined in "models.py", if not created already
Base.metadata.create_all(bind=engine)

roles = [
    Role(role="website_administrator"),
    Role(role="school_administrator"),
    Role(role="state_school_teacher"),
    Role(role="state_school_student"),
    Role(role="tutor"),
    Role(role="home_schooled_student"),
]

db.add_all(roles)
db.commit()

# Query roles once and build a lookup: role_name -> role_id
roles = db.query(Role).all()
role_name_to_id = {role.role: role.role_id for role in roles}

schools = [
    School(
        school_name="School 1",
        school_street="School 1 Street",
        school_town="London",
        school_post_code="EC1R 4SR"
    ),
    School(
        school_name="London Design and Engineering UTC",
        school_street="15 University Way",
        school_town="London",
        school_post_code="E16 2RD"
    ),
    School(
        school_name="School 2",
        school_street="School 2 Street",
        school_town="Southampton",
        school_post_code="SO14 3ZH"
    ),
    School(
        school_name="Springfield High School",
        school_street="123 Elm Street",
        school_town="Springfield",
        school_post_code="SP4 5AB"
    )
]

db.add_all(schools)
db.commit()

users = [
    User(
        role_id=role_name_to_id["website_administrator"],
        school_id=None,
        email="admin@homeworkhungry.co.uk",
        # Plain password: adminpassword123
        password=hash_password("adminpassword123"),
        first_name="Admin",
        last_name=None,
        active=True
    ),
    User(
        role_id=role_name_to_id["school_administrator"],
        school_id=1,
        email="lena.whitmore@school1.org",
        # Plain password: lenapassword
        password=hash_password("lenapassword"),
        first_name="Lena",
        last_name="Whitmore",
        active=True
    ),
    User(
        role_id=role_name_to_id["state_school_teacher"],
        school_id=1,
        email="jasper.caldwell.name@school1.org",
        # Plain password: jasperpassword
        password=hash_password("jasperpassword"),
        first_name="Jasper",
        last_name="Caldwell",
        active=True
    ),
    User(
        role_id=role_name_to_id["state_school_student"],
        school_id=1,
        email="amira.solis@school1.org",
        # Plain password: amirapassword
        password=hash_password("amirapassword"),
        first_name="Amira",
        last_name="Solis",
        active=True
    ),
    User(
        role_id=role_name_to_id["tutor"],
        school_id=None,
        email="theo.marlowe@gmail.com",
        # Plain password: theopassword
        password=hash_password("theopassword"),
        first_name="Theo",
        last_name="Marlowe",
        active=True
    ),
    User(
        role_id=role_name_to_id["home_schooled_student"],
        school_id=None,
        email="nia.voss@outlook.com",
        # Plain password: niapassword
        password=hash_password("niapassword"),
        first_name="Nia",
        last_name="Voss",
        active=True
    ),
    User(
        role_id=role_name_to_id["state_school_student"],
        school_id=1,
        email="maya.bennett@outlook.com",
        # Plain password: mayapassword
        password=hash_password("mayapassword"),
        first_name="Maya",
        last_name="Bennett",
        active=True
    ),
    User(
        role_id=role_name_to_id["home_schooled_student"],
        school_id=None,
        email="elliot.morgan@gmail.com",
        # Plain password: elliotpassword
        password=hash_password("elliotpassword"),
        first_name="Elliot",
        last_name="Morgan",
        active=True
    ),
    User(
        role_id=role_name_to_id["school_administrator"],
        school_id=2,
        email="admin@ldeutc.co.uk",
        # Plain password: johnpassword
        password=hash_password("johnpassword"),
        first_name="John",
        last_name="Doe",
        # active=False : website_administrator disapproved account
        active=False
    ),
    User(
        role_id=role_name_to_id["school_administrator"],
        school_id=3,
        email="admin@school2.org",
        # Plain password: janepassword
        password=hash_password("janepassword"),
        first_name="Jane",
        last_name="Doe",
        # active=None : Pending approval from website_administrator
        active=None
    ),
    User(
        role_id=role_name_to_id["school_administrator"],
        school_id=4,
        email="michael.jordan@school4.org",
        # Plain password: michaelpassword
        password=hash_password("michaelpassword"),
        first_name="Michael",
        last_name="Jordan",
        active=None
    )
]

db.add_all(users)
db.commit()

# Example classes I made up for school_id 1
classes = [
    Class(
        class_name="Computer Science",
        class_code="13A/Cs",
        school_id=1,
        created_by_id=2,
        is_home_school_class=False,
        invite_code=None
    ),
    Class(
        class_name="Maths",
        class_code="13A/Ma",
        school_id=1,
        created_by_id=2,
        is_home_school_class=False,
        invite_code=None
    ),
    Class(
        class_name="Chemistry",
        class_code="13A/Ch",
        school_id=1,
        created_by_id=2,
        is_home_school_class=False,
        invite_code=None
    )
]

db.add_all(classes)
db.commit()

state_school_students = []
# Store user:password combinations for state-school students
state_school_students_credentials = [] # ["user1:pass1", "user2:pass2"]

# Generate 40 student records with a school_id of 1
for _ in range(40):
    first_name = fake.first_name()
    last_name = fake.last_name()
    email = f"{first_name.lower()}.{last_name.lower()}@school1.org"
    password_plain = fake.password(length=10)
    password_hashed = hash_password(password_plain)
    
    state_school_students_credentials.append(f"{email}:{password_plain}")

    state_school_student = User(
        # role_id=4 is state-school student
        role_id=4,
        school_id=1,
        email=email,
        password=password_hashed,
        first_name=first_name,
        last_name=last_name,
        active=True
    )
    state_school_students.append(state_school_student)

db.add_all(state_school_students)
db.commit()

teachers = []
# Store user:password combinations for state-school teachers
state_school_teachers_credentials = [] # ["user1:pass1", "user2:pass2"]

# Generate 6 teacher records with a school_id of 1
for _ in range(6):
    first_name = fake.first_name()
    last_name = fake.last_name()
    email = f"{first_name.lower()}.{last_name.lower()}@school1.org"
    password_plain = fake.password(length=12)
    password_hashed = hash_password(password_plain)
    
    state_school_teachers_credentials.append(f"{email}:{password_plain}")

    teacher = User(
        # role_id=3 is state-school teacher
        role_id=3,
        school_id=1,
        email=email,
        password=password_hashed,
        first_name=first_name,
        last_name=last_name,
        active=True
    )
    teachers.append(teacher)

db.add_all(teachers)
db.commit()

with open("tests/login/state-school-students.txt", "a") as f:
    for combination in state_school_students_credentials:
        f.write(combination + "\n")

with open("tests/login/state-school-teachers.txt", "a") as f:
    for combination in state_school_teachers_credentials:
        f.write(combination + "\n")

class_students = []
class_teachers = []

for user_id in range(12, 58):
    if user_id >= 12 and user_id <= 36:
        class_students.append(
            ClassStudent(
                class_id=1,
                student_id=user_id
            )
        )
    elif user_id >= 37 and user_id <= 46:
        class_students.append(
            ClassStudent(
                class_id=2,
                student_id=user_id
            )
        ) 
    elif user_id >= 47 and user_id <= 51:
        class_students.append(
            ClassStudent(
                class_id=3,
                student_id=user_id
            )
        ) 
    elif user_id >= 52 and user_id <= 54:
        class_students.append(
            ClassTeacher(
                class_id=1,
                teacher_id=user_id
            )
        )
    elif user_id >= 55 and user_id <= 56:
        class_students.append(
            ClassTeacher(
                class_id=2,
                teacher_id=user_id
            )
        )
    else:
        class_students.append(
            ClassTeacher(
                class_id=3,
                teacher_id=user_id
            )
        )
    
db.add_all(class_students)
db.add_all(class_teachers)
db.commit()

db.close()
    
    