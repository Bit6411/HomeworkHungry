"""
Run using "python -m tests.login.create_records" in HomeworkHungry root directory

Create sample records in users, roles, and schools tables
for testing login system
"""

from models import Role, User, School
from database import Base, engine, SessionLocal
from auth import hash_password

db = SessionLocal()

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

db.close()
