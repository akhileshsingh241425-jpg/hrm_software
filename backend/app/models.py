import uuid
from datetime import datetime, date
from app import db

# ─── COMPANY / ORGANIZATION ───
class Company(db.Model):
    __tablename__ = 'companies'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(255), nullable=False)
    code = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(255)); phone = db.Column(db.String(20))
    address = db.Column(db.Text); city = db.Column(db.String(100)); state = db.Column(db.String(100))
    pincode = db.Column(db.String(10)); country = db.Column(db.String(100), default='India')
    website = db.Column(db.String(255)); logo_url = db.Column(db.Text)
    pan = db.Column(db.String(20)); gst = db.Column(db.String(30)); tan = db.Column(db.String(20))
    pf_code = db.Column(db.String(50)); esi_code = db.Column(db.String(50))
    date_format = db.Column(db.String(20), default='DD-MM-YYYY'); timezone = db.Column(db.String(50), default='Asia/Kolkata')
    financial_year_start = db.Column(db.String(10), default='01-04')
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# ─── USERS / AUTH ───
class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'))
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20))
    is_active = db.Column(db.Boolean, default=True)
    is_locked = db.Column(db.Boolean, default=False)
    last_login = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Role(db.Model):
    __tablename__ = 'roles'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    name = db.Column(db.String(100), nullable=False); slug = db.Column(db.String(100), nullable=False)
    hierarchy_level = db.Column(db.Integer, default=0); is_system = db.Column(db.Boolean, default=False)

class Permission(db.Model):
    __tablename__ = 'permissions'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    module = db.Column(db.String(50), nullable=False)
    action = db.Column(db.String(50), nullable=False)
    resource = db.Column(db.String(100), nullable=False)

role_permissions = db.Table('role_permissions',
    db.Column('role_id', db.String(36), db.ForeignKey('roles.id')),
    db.Column('permission_id', db.String(36), db.ForeignKey('permissions.id')),
)
user_roles = db.Table('user_roles',
    db.Column('user_id', db.String(36), db.ForeignKey('users.id')),
    db.Column('role_id', db.String(36), db.ForeignKey('roles.id')),
)

# ─── DEPARTMENT ───
class Department(db.Model):
    __tablename__ = 'departments'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    name = db.Column(db.String(100), nullable=False); code = db.Column(db.String(20))
    head_id = db.Column(db.String(36), db.ForeignKey('employees.id'))
    parent_id = db.Column(db.String(36), db.ForeignKey('departments.id'))
    description = db.Column(db.Text); budget = db.Column(db.Numeric(12,2), default=0)
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ─── DESIGNATION ───
class Designation(db.Model):
    __tablename__ = 'designations'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    title = db.Column(db.String(100), nullable=False); grade = db.Column(db.String(20))
    min_salary = db.Column(db.Numeric(12,2)); max_salary = db.Column(db.Numeric(12,2))
    description = db.Column(db.Text)

# ─── EMPLOYEE (Complete) ───
class Employee(db.Model):
    __tablename__ = 'employees'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_code = db.Column(db.String(50), unique=True, nullable=False)
    # Personal
    first_name = db.Column(db.String(100), nullable=False); middle_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(10)); date_of_birth = db.Column(db.Date)
    blood_group = db.Column(db.String(5)); religion = db.Column(db.String(50))
    nationality = db.Column(db.String(50), default='Indian')
    marital_status = db.Column(db.String(20)); marriage_date = db.Column(db.Date)
    photo_url = db.Column(db.Text); signature_url = db.Column(db.Text)
    # Contact
    email_official = db.Column(db.String(255)); email_personal = db.Column(db.String(255))
    phone = db.Column(db.String(20)); alternate_phone = db.Column(db.String(20))
    emergency_contact_name = db.Column(db.String(100))
    emergency_contact_relation = db.Column(db.String(50)); emergency_contact_phone = db.Column(db.String(20))
    current_address = db.Column(db.Text); permanent_address = db.Column(db.Text); city = db.Column(db.String(100))
    state = db.Column(db.String(100)); pincode = db.Column(db.String(10))
    # Employment
    department_id = db.Column(db.String(36), db.ForeignKey('departments.id'))
    designation_id = db.Column(db.String(36), db.ForeignKey('designations.id'))
    job_title = db.Column(db.String(100)); grade = db.Column(db.String(20))
    date_of_joining = db.Column(db.Date); date_of_confirmation = db.Column(db.Date)
    probation_period_months = db.Column(db.Integer, default=6)
    employment_type = db.Column(db.String(30), default='permanent')  # permanent, contract, probation, temporary, intern
    work_location = db.Column(db.String(100)); work_shift_id = db.Column(db.String(36), db.ForeignKey('shifts.id'))
    reporting_to_id = db.Column(db.String(36), db.ForeignKey('employees.id'))
    years_of_experience = db.Column(db.Integer, default=0)
    qualification = db.Column(db.Text); source_of_hire = db.Column(db.String(50))
    # Bank
    bank_account_no = db.Column(db.String(50)); bank_name = db.Column(db.String(100))
    bank_branch = db.Column(db.String(100)); ifsc_code = db.Column(db.String(20))
    upi_id = db.Column(db.String(50)); pf_uan = db.Column(db.String(20)); esi_no = db.Column(db.String(20))
    # IDs
    aadhaar_no = db.Column(db.String(20)); pan_no = db.Column(db.String(20)); passport_no = db.Column(db.String(20))
    voter_id = db.Column(db.String(20)); driving_license = db.Column(db.String(20))
    biometric_id = db.Column(db.String(50)); rfid_card_id = db.Column(db.String(50))
    # Status
    status = db.Column(db.String(20), default='active')  # active, inactive, resigned, terminated, suspended
    resign_date = db.Column(db.Date); resign_reason = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    # Relations
    department = db.relationship('Department', foreign_keys=[department_id])

    @property
    def full_name(self): return ' '.join(p for p in [self.first_name, self.middle_name, self.last_name] if p)

    @property
    def age(self):
        if self.date_of_birth:
            today = date.today()
            return today.year - self.date_of_birth.year - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
        return None

    @property
    def service_years(self):
        if self.date_of_joining:
            today = date.today(); years = today.year - self.date_of_joining.year
            if (today.month, today.day) < (self.date_of_joining.month, self.date_of_joining.day): years -= 1
            return years
        return None

    def to_dict(self, full=False):
        d = {
            'id': self.id, 'employee_code': self.employee_code, 'employee_id': self.employee_code,
            'full_name': self.full_name,
            'first_name': self.first_name, 'middle_name': self.middle_name, 'last_name': self.last_name,
            'gender': self.gender, 'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None,
            'age': self.age, 'blood_group': self.blood_group, 'marital_status': self.marital_status,
            'nationality': self.nationality,
            'phone': self.phone, 'email_official': self.email_official, 'email_personal': self.email_personal,
            'email': self.email_official,
            'department_id': self.department_id,
            'department_name': self.department.name if self.department else None,
            'department': self.department.name if self.department else None,
            'designation_id': self.designation_id, 'job_title': self.job_title,
            'designation_title': self.job_title, 'grade': self.grade,
            'date_of_joining': self.date_of_joining.isoformat() if self.date_of_joining else None,
            'employment_type': self.employment_type, 'service_years': self.service_years,
            'work_location': self.work_location, 'reporting_to_id': self.reporting_to_id,
            'reporting_to': self.reporting_to_id,
            'photo_url': self.photo_url, 'status': self.status, 'pf_uan': self.pf_uan, 'pan_no': self.pan_no,
            'aadhaar_no': self.aadhaar_no, 'bank_account_no': self.bank_account_no,
            'bank_name': self.bank_name, 'ifsc_code': self.ifsc_code,
            # aliases used by the frontend forms/detail view
            'address': self.current_address, 'city': self.city, 'state': self.state,
            'postal_code': self.pincode, 'pincode': self.pincode,
            'bank_account': self.bank_account_no, 'pan_number': self.pan_no,
            'uan_number': self.pf_uan, 'esi_number': self.esi_no,
            'emergency_contact_name': self.emergency_contact_name,
            'emergency_contact_phone': self.emergency_contact_phone,
        }
        if full:
            d.update({
                'emergency_contact': {'name': self.emergency_contact_name, 'relation': self.emergency_contact_relation, 'phone': self.emergency_contact_phone},
                'address_detail': {'current': self.current_address, 'permanent': self.permanent_address, 'city': self.city, 'state': self.state, 'pincode': self.pincode},
                'education': [e.to_dict() for e in EmployeeEducation.query.filter_by(employee_id=self.id).all()],
                'documents': [d.to_dict() for d in EmployeeDocument.query.filter_by(employee_id=self.id).all()],
                'work_history': [w.to_dict() for w in WorkHistory.query.filter_by(employee_id=self.id).all()],
                'dependents': [d.to_dict() for d in Dependent.query.filter_by(employee_id=self.id).all()],
                'skills': [{'id': s.id, 'name': s.skill_name, 'skill_name': s.skill_name, 'category': s.category, 'proficiency': s.proficiency} for s in Skill.query.filter_by(employee_id=self.id).all()],
            })
        return d

class EmployeeEducation(db.Model):
    __tablename__ = 'employee_education'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    degree = db.Column(db.String(100)); institution = db.Column(db.String(200))
    year = db.Column(db.Integer); percentage = db.Column(db.Numeric(5,2))
    specialization = db.Column(db.String(100)); grade = db.Column(db.String(20))
    def to_dict(self): return {'id': self.id, 'degree': self.degree, 'institution': self.institution, 'year': self.year, 'percentage': float(self.percentage) if self.percentage else None}

class EmployeeDocument(db.Model):
    __tablename__ = 'employee_documents'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    doc_type = db.Column(db.String(50)); doc_name = db.Column(db.String(200))
    file_url = db.Column(db.Text); verified = db.Column(db.Boolean, default=False)
    verified_by = db.Column(db.String(36)); expiry_date = db.Column(db.Date)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    def to_dict(self): return {'id': self.id, 'doc_type': self.doc_type, 'document_type': self.doc_type, 'doc_name': self.doc_name, 'document_name': self.doc_name, 'file_url': self.file_url, 'verified': self.verified, 'expiry_date': self.expiry_date.isoformat() if self.expiry_date else None}

class WorkHistory(db.Model):
    __tablename__ = 'work_history'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    company_name = db.Column(db.String(200)); designation = db.Column(db.String(100))
    from_date = db.Column(db.Date); to_date = db.Column(db.Date)
    responsibilities = db.Column(db.Text); leaving_reason = db.Column(db.Text)
    def to_dict(self): return {'id': self.id, 'company_name': self.company_name, 'designation': self.designation, 'job_title': self.designation, 'from_date': self.from_date.isoformat() if self.from_date else None, 'to_date': self.to_date.isoformat() if self.to_date else None}

class Dependent(db.Model):
    __tablename__ = 'dependents'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    name = db.Column(db.String(100)); relation = db.Column(db.String(50))
    date_of_birth = db.Column(db.Date); occupation = db.Column(db.String(100))
    def to_dict(self): return {'id': self.id, 'name': self.name, 'relation': self.relation, 'relationship': self.relation, 'date_of_birth': self.date_of_birth.isoformat() if self.date_of_birth else None}

# ─── SHIFT MANAGEMENT ───
class Shift(db.Model):
    __tablename__ = 'shifts'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    name = db.Column(db.String(100)); start_time = db.Column(db.Time); end_time = db.Column(db.Time)
    late_threshold_minutes = db.Column(db.Integer, default=15)
    half_day_threshold_minutes = db.Column(db.Integer, default=120)
    is_night_shift = db.Column(db.Boolean, default=False)
    description = db.Column(db.Text)

# ─── ATTENDANCE ───
class Attendance(db.Model):
    __tablename__ = 'attendance'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    shift_id = db.Column(db.String(36), db.ForeignKey('shifts.id'))
    check_in = db.Column(db.DateTime); check_out = db.Column(db.DateTime)
    status = db.Column(db.String(20))  # present, absent, late, half_day, leave, holiday, week_off
    late_minutes = db.Column(db.Integer, default=0); early_leave_minutes = db.Column(db.Integer, default=0)
    overtime_minutes = db.Column(db.Integer, default=0)
    marked_by = db.Column(db.String(36)); marked_via = db.Column(db.String(20))  # manual, biometric, mobile, face
    remarks = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint('employee_id', 'date'),)

class AttendanceRegularization(db.Model):
    __tablename__ = 'attendance_regularization'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    attendance_id = db.Column(db.String(36), db.ForeignKey('attendance.id'))
    date = db.Column(db.Date); expected_check_in = db.Column(db.DateTime)
    expected_check_out = db.Column(db.DateTime); reason = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected
    approved_by = db.Column(db.String(36)); approved_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Holiday(db.Model):
    __tablename__ = 'holidays'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    name = db.Column(db.String(200)); date = db.Column(db.Date, nullable=False)
    type = db.Column(db.String(20), default='public')  # public, optional, company
    is_recurring = db.Column(db.Boolean, default=False)

# ─── LEAVE ───
class LeaveType(db.Model):
    __tablename__ = 'leave_types'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    name = db.Column(db.String(100)); code = db.Column(db.String(20))
    max_days_per_year = db.Column(db.Integer); carry_forward = db.Column(db.Boolean, default=False)
    max_carry_forward = db.Column(db.Integer, default=0)
    requires_approval = db.Column(db.Boolean, default=True); approval_levels = db.Column(db.Integer, default=1)
    is_paid = db.Column(db.Boolean, default=True); gender_restriction = db.Column(db.String(10))
    probation_ineligible = db.Column(db.Boolean, default=False); description = db.Column(db.Text)

class LeaveApplication(db.Model):
    __tablename__ = 'leave_applications'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    leave_type_id = db.Column(db.String(36), db.ForeignKey('leave_types.id'), nullable=False)
    from_date = db.Column(db.Date, nullable=False); to_date = db.Column(db.Date, nullable=False)
    total_days = db.Column(db.Integer); reason = db.Column(db.Text)
    contact_during_leave = db.Column(db.String(100)); alternate_employee_id = db.Column(db.String(36))
    status = db.Column(db.String(20), default='pending')
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
    employee = db.relationship('Employee', foreign_keys=[employee_id])
    leave_type = db.relationship('LeaveType')

class LeaveApproval(db.Model):
    __tablename__ = 'leave_approvals'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    leave_application_id = db.Column(db.String(36), db.ForeignKey('leave_applications.id'), nullable=False)
    approver_id = db.Column(db.String(36), nullable=False); level = db.Column(db.Integer)
    status = db.Column(db.String(20)); comment = db.Column(db.Text)
    approved_at = db.Column(db.DateTime, default=datetime.utcnow)

class CompOff(db.Model):
    __tablename__ = 'comp_offs'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    date = db.Column(db.Date); overtime_hours = db.Column(db.Numeric(5,2))
    reason = db.Column(db.Text); status = db.Column(db.String(20), default='pending')
    expiry_date = db.Column(db.Date); created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ─── PAYROLL ───
class PayrollHead(db.Model):
    __tablename__ = 'payroll_heads'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    name = db.Column(db.String(100)); code = db.Column(db.String(20))
    head_type = db.Column(db.String(20))  # earning, deduction
    category = db.Column(db.String(30))  # basic, allowance, pf, tax, loan
    is_percentage = db.Column(db.Boolean, default=False)
    percentage_of = db.Column(db.String(50)); percentage_value = db.Column(db.Numeric(5,2))
    max_amount = db.Column(db.Numeric(10,2)); is_taxable = db.Column(db.Boolean, default=False)
    is_mandatory = db.Column(db.Boolean, default=False)

class EmployeeSalary(db.Model):
    __tablename__ = 'employee_salary'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    payroll_head_id = db.Column(db.String(36), db.ForeignKey('payroll_heads.id'), nullable=False)
    amount = db.Column(db.Numeric(10,2)); effective_from = db.Column(db.Date)
    __table_args__ = (db.UniqueConstraint('employee_id', 'payroll_head_id', 'effective_from'),)

class SalarySlip(db.Model):
    __tablename__ = 'salary_slips'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    month = db.Column(db.Integer); year = db.Column(db.Integer)
    basic_pay = db.Column(db.Numeric(10,2)); gross_earnings = db.Column(db.Numeric(10,2))
    total_deductions = db.Column(db.Numeric(10,2), default=0); net_salary = db.Column(db.Numeric(10,2))
    leave_deductions = db.Column(db.Numeric(10,2), default=0); late_fines = db.Column(db.Numeric(10,2), default=0)
    overtime_pay = db.Column(db.Numeric(10,2), default=0); bonus = db.Column(db.Numeric(10,2), default=0)
    incentive = db.Column(db.Numeric(10,2), default=0)
    pf_employee = db.Column(db.Numeric(10,2), default=0); pf_employer = db.Column(db.Numeric(10,2), default=0)
    professional_tax = db.Column(db.Numeric(10,2), default=0); tds = db.Column(db.Numeric(10,2), default=0)
    esi = db.Column(db.Numeric(10,2), default=0); loan_deduction = db.Column(db.Numeric(10,2), default=0)
    working_days = db.Column(db.Integer); days_present = db.Column(db.Integer)
    days_absent = db.Column(db.Integer); days_leave = db.Column(db.Integer)
    status = db.Column(db.String(20), default='draft')  # draft, approved, paid
    payment_date = db.Column(db.Date); payment_mode = db.Column(db.String(30))
    transaction_id = db.Column(db.String(100)); approved_by = db.Column(db.String(36))
    generated_at = db.Column(db.DateTime, default=datetime.utcnow); paid_at = db.Column(db.DateTime)
    employee = db.relationship('Employee', foreign_keys=[employee_id])
    __table_args__ = (db.UniqueConstraint('employee_id', 'month', 'year'),)

class EmployeeLoan(db.Model):
    __tablename__ = 'employee_loans'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    loan_type = db.Column(db.String(50))  # personal, education, travel, emergency
    amount = db.Column(db.Numeric(10,2)); emi_amount = db.Column(db.Numeric(10,2))
    total_emis = db.Column(db.Integer); paid_emis = db.Column(db.Integer, default=0)
    interest_rate = db.Column(db.Numeric(5,2), default=0)
    purpose = db.Column(db.Text); status = db.Column(db.String(20), default='active')
    sanctioned_by = db.Column(db.String(36)); sanctioned_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Bonus(db.Model):
    __tablename__ = 'bonuses'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    bonus_type = db.Column(db.String(50))  # diwali, annual, performance, retention
    amount = db.Column(db.Numeric(10,2)); month = db.Column(db.Integer); year = db.Column(db.Integer)
    description = db.Column(db.Text); paid = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Gratuity(db.Model):
    __tablename__ = 'gratuity'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    years_of_service = db.Column(db.Integer); last_drawn_salary = db.Column(db.Numeric(10,2))
    gratuity_amount = db.Column(db.Numeric(10,2)); is_eligible = db.Column(db.Boolean, default=False)
    paid = db.Column(db.Boolean, default=False); paid_date = db.Column(db.Date)

# ─── TIMESHEET ───
class Timesheet(db.Model):
    __tablename__ = 'timesheets'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    project = db.Column(db.String(200)); task = db.Column(db.String(200))
    hours = db.Column(db.Numeric(4,1)); description = db.Column(db.Text)
    status = db.Column(db.String(20), default='submitted')
    approved_by = db.Column(db.String(36)); created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ─── RECRUITMENT ───
class JobPosting(db.Model):
    __tablename__ = 'job_postings'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    department_id = db.Column(db.String(36), db.ForeignKey('departments.id'))
    title = db.Column(db.String(200)); description = db.Column(db.Text)
    requirements = db.Column(db.Text); responsibilities = db.Column(db.Text)
    vacancies = db.Column(db.Integer, default=1); employment_type = db.Column(db.String(30))
    min_experience = db.Column(db.Integer); max_salary = db.Column(db.Numeric(10,2))
    location = db.Column(db.String(100)); status = db.Column(db.String(20), default='draft')
    posted_date = db.Column(db.DateTime); closing_date = db.Column(db.Date)
    created_by = db.Column(db.String(36)); created_at = db.Column(db.DateTime, default=datetime.utcnow)

class JobApplication(db.Model):
    __tablename__ = 'job_applications'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    job_posting_id = db.Column(db.String(36), db.ForeignKey('job_postings.id'))
    applicant_name = db.Column(db.String(200)); email = db.Column(db.String(255))
    phone = db.Column(db.String(20)); resume_url = db.Column(db.Text)
    cover_letter = db.Column(db.Text); qualification = db.Column(db.String(200))
    experience_years = db.Column(db.Integer); current_ctc = db.Column(db.Numeric(10,2))
    expected_ctc = db.Column(db.Numeric(10,2)); status = db.Column(db.String(20), default='applied')
    interview_date = db.Column(db.DateTime); interview_notes = db.Column(db.Text)
    rating = db.Column(db.Integer); feedback = db.Column(db.Text)
    offer_made = db.Column(db.Boolean, default=False); offer_accepted = db.Column(db.Boolean, default=False)
    joined = db.Column(db.Boolean, default=False); applied_at = db.Column(db.DateTime, default=datetime.utcnow)

class Interview(db.Model):
    __tablename__ = 'interviews'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    application_id = db.Column(db.String(36), db.ForeignKey('job_applications.id'), nullable=False)
    interview_type = db.Column(db.String(30))  # telephonic, online, face_to_face
    interviewer_id = db.Column(db.String(36)); scheduled_at = db.Column(db.DateTime)
    duration_minutes = db.Column(db.Integer); status = db.Column(db.String(20), default='scheduled')
    rating = db.Column(db.Integer); feedback = db.Column(db.Text); created_at = db.Column(db.DateTime, default=datetime.utcnow)

class OnboardingTask(db.Model):
    __tablename__ = 'onboarding_tasks'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'))
    task_name = db.Column(db.String(200)); assigned_to = db.Column(db.String(36))
    is_completed = db.Column(db.Boolean, default=False); completed_date = db.Column(db.DateTime)
    remarks = db.Column(db.Text); created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ─── PERFORMANCE ───
class PerformanceReview(db.Model):
    __tablename__ = 'performance_reviews'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    reviewer_id = db.Column(db.String(36)); review_type = db.Column(db.String(20))
    period_start = db.Column(db.Date); period_end = db.Column(db.Date)
    overall_rating = db.Column(db.Numeric(3,1))
    strengths = db.Column(db.Text); areas_for_improvement = db.Column(db.Text)
    goals_next = db.Column(db.Text); self_assessment = db.Column(db.Text); reviewer_comment = db.Column(db.Text)
    status = db.Column(db.String(20), default='draft'); submitted_at = db.Column(db.DateTime)
    reviewed_at = db.Column(db.DateTime); created_at = db.Column(db.DateTime, default=datetime.utcnow)

class PerformanceMetric(db.Model):
    __tablename__ = 'performance_metrics'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    review_id = db.Column(db.String(36), db.ForeignKey('performance_reviews.id'), nullable=False)
    metric_name = db.Column(db.String(100)); weightage = db.Column(db.Numeric(5,2))
    score = db.Column(db.Numeric(3,1)); target = db.Column(db.Numeric(3,1)); comment = db.Column(db.Text)

class Goal(db.Model):
    __tablename__ = 'goals'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    title = db.Column(db.String(200)); description = db.Column(db.Text)
    goal_type = db.Column(db.String(30))  # quarterly, annual, project
    category = db.Column(db.String(30))  # okr, kpi, personal
    start_date = db.Column(db.Date); end_date = db.Column(db.Date)
    progress = db.Column(db.Integer, default=0)  # 0-100
    status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Feedback360(db.Model):
    __tablename__ = 'feedback_360'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    reviewer_id = db.Column(db.String(36)); review_type = db.Column(db.String(30))
    communication = db.Column(db.Integer); teamwork = db.Column(db.Integer)
    leadership = db.Column(db.Integer); reliability = db.Column(db.Integer)
    innovation = db.Column(db.Integer); overall = db.Column(db.Integer)
    strengths = db.Column(db.Text); improvements = db.Column(db.Text)
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)

class Skill(db.Model):
    __tablename__ = 'skills'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    skill_name = db.Column(db.String(100)); category = db.Column(db.String(50))
    proficiency = db.Column(db.Integer)  # 1-5
    years_experience = db.Column(db.Integer); certification = db.Column(db.String(200))

class Training(db.Model):
    __tablename__ = 'trainings'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    title = db.Column(db.String(200)); description = db.Column(db.Text)
    trainer = db.Column(db.String(100)); start_date = db.Column(db.Date)
    end_date = db.Column(db.Date); duration_hours = db.Column(db.Integer)
    mode = db.Column(db.String(20))  # online, classroom, workshop
    status = db.Column(db.String(20), default='planned')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class TrainingAttendance(db.Model):
    __tablename__ = 'training_attendance'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    training_id = db.Column(db.String(36), db.ForeignKey('trainings.id'), nullable=False)
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    attended = db.Column(db.Boolean, default=False); feedback = db.Column(db.Text)
    certificate_issued = db.Column(db.Boolean, default=False)

# ─── EXPENSE ───
class ExpenseCategory(db.Model):
    __tablename__ = 'expense_categories'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    name = db.Column(db.String(100)); code = db.Column(db.String(20))
    max_amount = db.Column(db.Numeric(10,2)); requires_approval = db.Column(db.Boolean, default=True)

class ExpenseClaim(db.Model):
    __tablename__ = 'expense_claims'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    category_id = db.Column(db.String(36), db.ForeignKey('expense_categories.id'))
    amount = db.Column(db.Numeric(10,2)); expense_date = db.Column(db.Date)
    description = db.Column(db.Text); bill_url = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')
    approved_by = db.Column(db.String(36)); approved_at = db.Column(db.DateTime)
    reimbursed = db.Column(db.Boolean, default=False); reimbursed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ─── TRAVEL ───
class TravelRequest(db.Model):
    __tablename__ = 'travel_requests'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    from_location = db.Column(db.String(200)); to_location = db.Column(db.String(200))
    from_date = db.Column(db.Date); to_date = db.Column(db.Date)
    purpose = db.Column(db.Text); mode = db.Column(db.String(50))
    estimated_amount = db.Column(db.Numeric(10,2))
    status = db.Column(db.String(20), default='pending')
    approved_by = db.Column(db.String(36)); created_at = db.Column(db.DateTime, default=datetime.utcnow)

class TravelClaim(db.Model):
    __tablename__ = 'travel_claims'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    travel_request_id = db.Column(db.String(36), db.ForeignKey('travel_requests.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    expense_type = db.Column(db.String(50))  # transport, hotel, food, other
    amount = db.Column(db.Numeric(10,2)); bill_url = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')

# ─── ASSET ───
class AssetCategory(db.Model):
    __tablename__ = 'asset_categories'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    name = db.Column(db.String(100)); description = db.Column(db.Text)

class Asset(db.Model):
    __tablename__ = 'assets'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    category_id = db.Column(db.String(36), db.ForeignKey('asset_categories.id'))
    asset_code = db.Column(db.String(50), unique=True); name = db.Column(db.String(200))
    brand = db.Column(db.String(100)); model = db.Column(db.String(100))
    serial_no = db.Column(db.String(100)); purchase_date = db.Column(db.Date)
    purchase_cost = db.Column(db.Numeric(10,2)); warranty_expiry = db.Column(db.Date)
    status = db.Column(db.String(20), default='available')  # available, allocated, maintenance, disposed

class AssetAllocation(db.Model):
    __tablename__ = 'asset_allocations'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    asset_id = db.Column(db.String(36), db.ForeignKey('assets.id'), nullable=False)
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    allocated_date = db.Column(db.Date); return_date = db.Column(db.Date)
    condition_at_allocation = db.Column(db.Text); remarks = db.Column(db.Text)
    is_returned = db.Column(db.Boolean, default=False)

# ─── DISCIPLINE ───
class DisciplinaryCase(db.Model):
    __tablename__ = 'disciplinary_cases'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    case_type = db.Column(db.String(50))  # misconduct, attendance, performance, behavior
    title = db.Column(db.String(200)); description = db.Column(db.Text)
    severity = db.Column(db.String(20))  # verbal_warning, written_warning, final_warning, suspension, termination
    status = db.Column(db.String(20), default='open')
    issued_by = db.Column(db.String(36)); issued_date = db.Column(db.Date)
    closed_date = db.Column(db.Date); outcome = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class WarningLetter(db.Model):
    __tablename__ = 'warning_letters'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    disciplinary_case_id = db.Column(db.String(36), db.ForeignKey('disciplinary_cases.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    letter_type = db.Column(db.String(30)); content = db.Column(db.Text)
    issued_by = db.Column(db.String(36)); issued_date = db.Column(db.Date)
    acknowledged = db.Column(db.Boolean, default=False); acknowledged_at = db.Column(db.DateTime)

class ShowCause(db.Model):
    __tablename__ = 'show_causes'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    reason = db.Column(db.Text); issued_date = db.Column(db.Date)
    response_date = db.Column(db.Date); response = db.Column(db.Text)
    status = db.Column(db.String(20), default='pending')

# ─── EXIT MANAGEMENT ───
class EmployeeExit(db.Model):
    __tablename__ = 'employee_exits'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    resignation_date = db.Column(db.Date); last_working_date = db.Column(db.Date)
    reason = db.Column(db.Text); exit_type = db.Column(db.String(30))  # resign, terminated, retired, abandoned
    is_eligible_for_rehire = db.Column(db.Boolean, default=True)
    notice_period_days = db.Column(db.Integer); notice_period_served = db.Column(db.Integer)
    leave_encashment = db.Column(db.Numeric(10,2), default=0)
    notice_pay_deduction = db.Column(db.Numeric(10,2), default=0)
    gratuity_amount = db.Column(db.Numeric(10,2), default=0)
    settlement_amount = db.Column(db.Numeric(10,2), default=0)
    experience_letter_issued = db.Column(db.Boolean, default=False)
    full_final_settled = db.Column(db.Boolean, default=False)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ExitClearance(db.Model):
    __tablename__ = 'exit_clearances'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    exit_id = db.Column(db.String(36), db.ForeignKey('employee_exits.id'), nullable=False)
    department = db.Column(db.String(50))  # finance, it, admin, library
    item = db.Column(db.String(200))  # laptop returned, id card, library books
    is_cleared = db.Column(db.Boolean, default=False)
    cleared_by = db.Column(db.String(36)); cleared_date = db.Column(db.DateTime)
    remarks = db.Column(db.Text)

class ExitInterview(db.Model):
    __tablename__ = 'exit_interviews'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    exit_id = db.Column(db.String(36), db.ForeignKey('employee_exits.id'), nullable=False)
    reason_for_leaving = db.Column(db.Text); feedback = db.Column(db.Text)
    would_recommend = db.Column(db.Boolean); suggestions = db.Column(db.Text)
    conducted_by = db.Column(db.String(36)); conducted_date = db.Column(db.DateTime)

# ─── CONTRACT ───
class Contract(db.Model):
    __tablename__ = 'contracts'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    contract_type = db.Column(db.String(30))  # employment, internship, consultancy
    start_date = db.Column(db.Date); end_date = db.Column(db.Date)
    duration_months = db.Column(db.Integer); notice_period_days = db.Column(db.Integer)
    renewal_date = db.Column(db.Date); auto_renewal = db.Column(db.Boolean, default=False)
    document_url = db.Column(db.Text); status = db.Column(db.String(20), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ─── ALERTS / NOTIFICATIONS ───
class Notification(db.Model):
    __tablename__ = 'notifications'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    recipient_id = db.Column(db.String(36))  # employee_id (null = broadcast)
    title = db.Column(db.String(200)); message = db.Column(db.Text)
    channel = db.Column(db.String(20))  # in_app, email, sms, whatsapp
    type = db.Column(db.String(30))  # birthday, anniversary, approval, alert
    is_read = db.Column(db.Boolean, default=False); sent_at = db.Column(db.DateTime, default=datetime.utcnow)

class AlertRule(db.Model):
    __tablename__ = 'alert_rules'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    name = db.Column(db.String(100)); event = db.Column(db.String(50))
    days_before = db.Column(db.Integer, default=0)  # notify X days before
    channel = db.Column(db.String(20)); is_active = db.Column(db.Boolean, default=True)

# ─── ENHANCED PAYROLL MODELS ───

class PayrollSettings(db.Model):
    __tablename__ = 'payroll_settings'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'), unique=True)
    pf_wage_limit = db.Column(db.Numeric(10,2), default=15000.00)
    pf_employee_pct = db.Column(db.Numeric(5,2), default=12.00)
    pf_employer_pct = db.Column(db.Numeric(5,2), default=3.67)
    eps_pct = db.Column(db.Numeric(5,2), default=8.33)
    eps_max_wage = db.Column(db.Numeric(10,2), default=15000.00)
    esi_wage_limit = db.Column(db.Numeric(10,2), default=21000.00)
    esi_employee_pct = db.Column(db.Numeric(5,2), default=0.75)
    esi_employer_pct = db.Column(db.Numeric(5,2), default=3.25)
    professional_tax_monthly = db.Column(db.Numeric(10,2), default=200.00)
    professional_tax_yearly_max = db.Column(db.Numeric(10,2), default=2400.00)
    hra_metro_pct = db.Column(db.Numeric(5,2), default=50.00)
    hra_non_metro_pct = db.Column(db.Numeric(5,2), default=40.00)
    conveyance_standard = db.Column(db.Numeric(10,2), default=1600.00)
    medical_standard = db.Column(db.Numeric(10,2), default=1250.00)
    lta_standard = db.Column(db.Numeric(10,2), default=0.00)
    tax_regime = db.Column(db.String(10), default='old')  # old, new
    financial_year = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class SalarySlipDetail(db.Model):
    __tablename__ = 'salary_slip_details'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    salary_slip_id = db.Column(db.String(36), db.ForeignKey('salary_slips.id'), nullable=False)
    head_name = db.Column(db.String(100), nullable=False)
    head_code = db.Column(db.String(20))
    head_type = db.Column(db.String(20))  # earning, deduction
    amount = db.Column(db.Numeric(10,2), default=0)
    is_statutory = db.Column(db.Boolean, default=False)
    salary_slip = db.relationship('SalarySlip', backref='details')

class Arrear(db.Model):
    __tablename__ = 'arrears'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    for_month = db.Column(db.Integer)  # month being corrected
    for_year = db.Column(db.Integer)
    processed_in_month = db.Column(db.Integer)  # month when processed
    processed_in_year = db.Column(db.Integer)
    amount = db.Column(db.Numeric(10,2), default=0)
    reason = db.Column(db.Text)
    head_name = db.Column(db.String(100))
    is_addition = db.Column(db.Boolean, default=True)  # True = addition, False = deduction
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class TaxRegimeSelection(db.Model):
    __tablename__ = 'tax_regime_selections'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    financial_year = db.Column(db.String(20))
    regime = db.Column(db.String(10))  # old, new
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)

class TaxDeclaration(db.Model):
    __tablename__ = 'tax_declarations'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    financial_year = db.Column(db.String(20))
    section_80c_total = db.Column(db.Numeric(10,2), default=0)
    section_80c_ppf = db.Column(db.Numeric(10,2), default=0)
    section_80c_epf = db.Column(db.Numeric(10,2), default=0)
    section_80c_lic = db.Column(db.Numeric(10,2), default=0)
    section_80c_tuition = db.Column(db.Numeric(10,2), default=0)
    section_80c_fd = db.Column(db.Numeric(10,2), default=0)
    section_80c_others = db.Column(db.Numeric(10,2), default=0)
    section_80d_self = db.Column(db.Numeric(10,2), default=0)
    section_80d_parents = db.Column(db.Numeric(10,2), default=0)
    section_80g_donations = db.Column(db.Numeric(10,2), default=0)
    section_80e_education_loan = db.Column(db.Numeric(10,2), default=0)
    section_80eea_housing_loan = db.Column(db.Numeric(10,2), default=0)
    section_80tta_savings_interest = db.Column(db.Numeric(10,2), default=0)
    section_80ccd1b_nps = db.Column(db.Numeric(10,2), default=0)
    professional_tax_paid = db.Column(db.Numeric(10,2), default=0)
    house_rent_paid_monthly = db.Column(db.Numeric(10,2), default=0)
    hra_received_monthly = db.Column(db.Numeric(10,2), default=0)
    metro_city = db.Column(db.Boolean, default=False)
    other_income = db.Column(db.Numeric(10,2), default=0)
    other_income_detail = db.Column(db.Text)
    status = db.Column(db.String(20), default='draft')
    verified_by = db.Column(db.String(36))
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)
    verified_at = db.Column(db.DateTime)

class Form16(db.Model):
    __tablename__ = 'form16'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    financial_year = db.Column(db.String(20))
    pan = db.Column(db.String(20))
    tan = db.Column(db.String(20))
    part_a_gross_salary = db.Column(db.Numeric(12,2), default=0)
    part_a_less_allowances = db.Column(db.Numeric(12,2), default=0)
    part_a_net_salary = db.Column(db.Numeric(12,2), default=0)
    part_b_total_income = db.Column(db.Numeric(12,2), default=0)
    part_b_deductions_80c = db.Column(db.Numeric(12,2), default=0)
    part_b_deductions_80d = db.Column(db.Numeric(12,2), default=0)
    part_b_deductions_80g = db.Column(db.Numeric(12,2), default=0)
    part_b_deductions_80e = db.Column(db.Numeric(12,2), default=0)
    part_b_deductions_80ccd = db.Column(db.Numeric(12,2), default=0)
    part_b_deductions_80tta = db.Column(db.Numeric(12,2), default=0)
    part_b_total_deductions = db.Column(db.Numeric(12,2), default=0)
    part_b_taxable_income = db.Column(db.Numeric(12,2), default=0)
    part_b_tax_payable = db.Column(db.Numeric(12,2), default=0)
    part_b_education_cess = db.Column(db.Numeric(12,2), default=0)
    part_b_total_tax = db.Column(db.Numeric(12,2), default=0)
    part_b_relief_89 = db.Column(db.Numeric(12,2), default=0)
    part_b_tds_deducted = db.Column(db.Numeric(12,2), default=0)
    part_b_refund = db.Column(db.Numeric(12,2), default=0)
    is_generated = db.Column(db.Boolean, default=False)
    generated_at = db.Column(db.DateTime)
    employee = db.relationship('Employee', foreign_keys=[employee_id])

class FullFinalSettlement(db.Model):
    __tablename__ = 'full_final_settlements'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    exit_id = db.Column(db.String(36), db.ForeignKey('employee_exits.id'))
    last_working_day = db.Column(db.Date)
    settlement_date = db.Column(db.Date)
    notice_period_days = db.Column(db.Integer, default=0)
    notice_pay_amount = db.Column(db.Numeric(10,2), default=0)
    leave_balance = db.Column(db.Integer, default=0)
    leave_encashment_amount = db.Column(db.Numeric(10,2), default=0)
    gratuity_amount = db.Column(db.Numeric(10,2), default=0)
    salary_payable = db.Column(db.Numeric(10,2), default=0)
    bonus_payable = db.Column(db.Numeric(10,2), default=0)
    pf_self_contribution = db.Column(db.Numeric(10,2), default=0)
    pf_employer_contribution = db.Column(db.Numeric(10,2), default=0)
    loan_outstanding = db.Column(db.Numeric(10,2), default=0)
    other_deductions = db.Column(db.Numeric(10,2), default=0)
    net_payable = db.Column(db.Numeric(10,2), default=0)
    status = db.Column(db.String(20), default='draft')
    settled_by = db.Column(db.String(36))
    settled_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# ─── CERTIFICATIONS ───
class Certificate(db.Model):
    __tablename__ = 'certificates'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    company_id = db.Column(db.String(36), db.ForeignKey('companies.id'))
    employee_id = db.Column(db.String(36), db.ForeignKey('employees.id'), nullable=False)
    cert_type = db.Column(db.String(50))  # experience, bonafide, training
    cert_number = db.Column(db.String(50), unique=True)
    issue_date = db.Column(db.Date); content = db.Column(db.Text)
    issued_by = db.Column(db.String(36)); is_signed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
