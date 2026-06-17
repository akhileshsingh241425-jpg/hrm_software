from app import create_app, db
from app.models import Company, User, Role, Department, LeaveType, Employee
import uuid
from werkzeug.security import generate_password_hash
from datetime import date

app = create_app()
with app.app_context():
    db.create_all()
    company = Company(id=str(uuid.uuid4()),name='Acme Corp',code='HRM-001',email='admin@acme.com',status='active')
    db.session.add(company); db.session.flush()
    role = Role(id=str(uuid.uuid4()),name='Admin',slug='admin',company_id=company.id)
    db.session.add(role); db.session.flush()
    dept_names = ['Engineering','Sales','Marketing','HR','Finance']
    depts = []
    for n in dept_names:
        d = Department(id=str(uuid.uuid4()),name=n,company_id=company.id)
        db.session.add(d); depts.append(d)
    db.session.flush()
    admin_emp = Employee(id=str(uuid.uuid4()),company_id=company.id,employee_code='ADM001',first_name='Admin',last_name='User',email_official='admin@hrm.com',status='active',department_id=depts[3].id,employment_type='permanent',date_of_joining=date(2024,1,1))
    db.session.add(admin_emp); db.session.flush()
    admin = User(id=str(uuid.uuid4()),company_id=company.id,employee_id=admin_emp.id,email='admin@hrm.com',password_hash=generate_password_hash('admin123'),is_active=True)
    db.session.add(admin)
    emp_data = [('sunita.sharma@school.edu','Sunita','Sharma','female','EMP101'),('raj.kumar@acme.com','Raj','Kumar','male','EMP102'),('priya.singh@acme.com','Priya','Singh','female','EMP103')]
    for em,fn,ln,gender,ec in emp_data:
        e = Employee(id=str(uuid.uuid4()),company_id=company.id,employee_code=ec,first_name=fn,last_name=ln,email_official=em,phone='99990000',date_of_joining=date(2024,1,15),gender=gender,status='active',department_id=depts[0].id,employment_type='permanent')
        db.session.add(e); db.session.flush()
        u = User(id=str(uuid.uuid4()),company_id=company.id,employee_id=e.id,email=em,password_hash=generate_password_hash('password123'),is_active=True)
        db.session.add(u)
    for name,md in [('Annual',20),('Sick',12),('Personal',5)]:
        db.session.add(LeaveType(id=str(uuid.uuid4()),name=name,max_days_per_year=md,company_id=company.id,code=name[:3].upper(),is_paid=True))
    db.session.commit()
    print('SEED DATA CREATED SUCCESSFULLY')
    print(f'Company Code: HRM-001')
    print(f'Admin: admin@hrm.com / admin123')
    print(f'Sunita: sunita.sharma@school.edu / password123')
