"""
Fill 5 years of realistic dummy data for employee EMP102 (Raj Kumar)
for end-to-end testing of the Employee 360 profile and self-service dashboard.

Re-runnable: it clears Raj's existing transactional data first, then refills.
Run:  venv\\Scripts\\python.exe seed_raj_5y.py
"""
import uuid
import random
from datetime import date, datetime, timedelta
from calendar import monthrange

from app import create_app, db
from app.models import (
    Company, Employee, Department, Attendance, LeaveType, LeaveApplication,
    PayrollHead, EmployeeSalary, SalarySlip, SalarySlipDetail, EmployeeLoan,
    Bonus, PerformanceReview, PerformanceMetric, Goal, Feedback360, Skill,
    EmployeeEducation, WorkHistory, Dependent, EmployeeDocument,
)

random.seed(102)
TARGET_CODE = 'EMP102'

app = create_app()
with app.app_context():
    emp = Employee.query.filter_by(employee_code=TARGET_CODE).first()
    if not emp:
        print(f'Employee {TARGET_CODE} not found'); raise SystemExit
    cid = emp.company_id
    eid = emp.id
    today = date.today()
    doj = date(today.year - 5, 4, 1)          # joined 5 years ago, 1 April
    print(f'Seeding 5 years for {emp.full_name} ({emp.employee_code}); joining {doj}')

    # ─── 0. Clear Raj's existing transactional data (idempotent) ───
    slip_ids = [s.id for s in SalarySlip.query.filter_by(employee_id=eid).all()]
    if slip_ids:
        SalarySlipDetail.query.filter(SalarySlipDetail.salary_slip_id.in_(slip_ids)).delete(synchronize_session=False)
    SalarySlip.query.filter_by(employee_id=eid).delete(synchronize_session=False)
    EmployeeSalary.query.filter_by(employee_id=eid).delete(synchronize_session=False)
    Attendance.query.filter_by(employee_id=eid).delete(synchronize_session=False)
    LeaveApplication.query.filter_by(employee_id=eid).delete(synchronize_session=False)
    EmployeeLoan.query.filter_by(employee_id=eid).delete(synchronize_session=False)
    Bonus.query.filter_by(employee_id=eid).delete(synchronize_session=False)
    review_ids = [r.id for r in PerformanceReview.query.filter_by(employee_id=eid).all()]
    if review_ids:
        PerformanceMetric.query.filter(PerformanceMetric.review_id.in_(review_ids)).delete(synchronize_session=False)
    PerformanceReview.query.filter_by(employee_id=eid).delete(synchronize_session=False)
    Goal.query.filter_by(employee_id=eid).delete(synchronize_session=False)
    Feedback360.query.filter_by(employee_id=eid).delete(synchronize_session=False)
    Skill.query.filter_by(employee_id=eid).delete(synchronize_session=False)
    EmployeeEducation.query.filter_by(employee_id=eid).delete(synchronize_session=False)
    WorkHistory.query.filter_by(employee_id=eid).delete(synchronize_session=False)
    Dependent.query.filter_by(employee_id=eid).delete(synchronize_session=False)
    EmployeeDocument.query.filter_by(employee_id=eid).delete(synchronize_session=False)
    db.session.commit()
    print('  cleared old data')

    # ─── 1. Flesh out the employee master record ───
    emp.date_of_joining = doj
    emp.date_of_birth = date(1992, 7, 18)
    emp.gender = 'male'
    emp.marital_status = 'married'
    emp.blood_group = 'B+'
    emp.nationality = 'Indian'
    emp.phone = '9876543210'
    emp.email_personal = 'raj.kumar.personal@gmail.com'
    emp.job_title = 'Senior Software Engineer'
    emp.grade = 'L3'
    emp.employment_type = 'permanent'
    emp.work_location = 'Bangalore HQ'
    emp.years_of_experience = 8
    emp.qualification = 'B.Tech Computer Science'
    emp.current_address = '42, 3rd Cross, Indiranagar'
    emp.permanent_address = '42, 3rd Cross, Indiranagar'
    emp.city = 'Bangalore'
    emp.state = 'Karnataka'
    emp.pincode = '560038'
    emp.emergency_contact_name = 'Anita Kumar'
    emp.emergency_contact_relation = 'Spouse'
    emp.emergency_contact_phone = '9876500000'
    emp.bank_name = 'HDFC Bank'
    emp.bank_account_no = '50100123456789'
    emp.bank_branch = 'Indiranagar'
    emp.ifsc_code = 'HDFC0000123'
    emp.pf_uan = '100200300400'
    emp.esi_no = ''
    emp.aadhaar_no = '4321 8765 9012'
    emp.pan_no = 'ABCPK1234R'
    emp.status = 'active'
    print('  updated employee master')

    # ─── 2. Education ───
    for deg, inst, yr, pct, spec in [
        ('B.Tech', 'VTU - RV College of Engineering', doj.year - 6, 78.5, 'Computer Science'),
        ('Class XII (CBSE)', 'Delhi Public School', doj.year - 10, 88.0, 'Science'),
    ]:
        db.session.add(EmployeeEducation(id=str(uuid.uuid4()), employee_id=eid, degree=deg,
            institution=inst, year=yr, percentage=pct, specialization=spec))

    # ─── 3. Skills ───
    for name, cat, prof, exp in [
        ('Python', 'Backend', 5, 7), ('React', 'Frontend', 4, 5),
        ('PostgreSQL', 'Database', 4, 6), ('AWS', 'Cloud', 3, 4),
        ('Docker', 'DevOps', 4, 4), ('Leadership', 'Soft Skills', 3, 3),
    ]:
        db.session.add(Skill(id=str(uuid.uuid4()), employee_id=eid, skill_name=name,
            category=cat, proficiency=prof, years_experience=exp))

    # ─── 4. Work history (before joining) ───
    db.session.add(WorkHistory(id=str(uuid.uuid4()), employee_id=eid,
        company_name='Infosys Ltd', designation='Software Engineer',
        from_date=date(doj.year - 3, 6, 1), to_date=doj - timedelta(days=10),
        responsibilities='Built REST APIs and microservices', leaving_reason='Career growth'))

    # ─── 5. Dependents ───
    db.session.add(Dependent(id=str(uuid.uuid4()), employee_id=eid, name='Anita Kumar',
        relation='Spouse', date_of_birth=date(1994, 2, 11), occupation='Teacher'))
    db.session.add(Dependent(id=str(uuid.uuid4()), employee_id=eid, name='Aarav Kumar',
        relation='Son', date_of_birth=date(2019, 9, 5), occupation='Student'))

    # ─── 6. Documents ───
    for dt, dn, ver in [('aadhaar', 'Aadhaar Card', True), ('pan', 'PAN Card', True),
                        ('degree', 'B.Tech Degree Certificate', True),
                        ('offer_letter', 'Offer Letter', True),
                        ('relieving', 'Previous Relieving Letter', False)]:
        db.session.add(EmployeeDocument(id=str(uuid.uuid4()), employee_id=eid, doc_type=dt,
            doc_name=dn, file_url=f'/uploads/{dt}.pdf', verified=ver,
            verified_by='system' if ver else None))

    # ─── 7. Salary structure (current) ───
    heads = {h.code: h for h in PayrollHead.query.filter_by(company_id=cid).all() if h.code}
    if not heads:
        print('  WARNING: no payroll heads found; salary slips need heads. Skipping payroll.')
    base_basic_now = 60000  # current basic after 5 yrs of growth
    structure = {
        'BASIC': base_basic_now,
        'HRA': round(base_basic_now * 0.40),
        'CONV': 1600,
        'MED': 1250,
        'SPL': 18000,
    }
    for code, amt in structure.items():
        if code in heads:
            db.session.add(EmployeeSalary(id=str(uuid.uuid4()), company_id=cid, employee_id=eid,
                payroll_head_id=heads[code].id, amount=amt, effective_from=today.replace(day=1)))
    db.session.commit()
    print('  added education, skills, work history, dependents, docs, salary structure')

    # ─── 8. Attendance (weekdays for 5 years) ───
    statuses = (['present'] * 80) + ['late'] * 8 + ['half_day'] * 4 + ['absent'] * 3 + ['leave'] * 5
    att_count = 0
    d = doj
    while d <= today:
        if d.weekday() < 5:  # Mon-Fri
            st = random.choice(statuses)
            ci = co = None
            if st in ('present', 'late', 'half_day'):
                start_min = 0 if st != 'late' else random.randint(20, 59)
                ci = datetime(d.year, d.month, d.day, 9, start_min)
                end_hour = 18 if st != 'half_day' else 13
                co = datetime(d.year, d.month, d.day, end_hour, random.randint(0, 30))
            db.session.add(Attendance(id=str(uuid.uuid4()), company_id=cid, employee_id=eid,
                date=d, status=st, check_in=ci, check_out=co,
                late_minutes=(ci.minute if st == 'late' else 0), marked_via='biometric'))
            att_count += 1
            if att_count % 400 == 0:
                db.session.commit()
        d += timedelta(days=1)
    db.session.commit()
    print(f'  + {att_count} attendance records')

    # ─── 9. Leave applications (a few per year) ───
    leave_types = LeaveType.query.filter_by(company_id=cid).all()
    lt_annual = next((l for l in leave_types if (l.code or '').upper().startswith('ANN') or l.name == 'Annual'), leave_types[0] if leave_types else None)
    lt_sick = next((l for l in leave_types if (l.code or '').upper().startswith('SIC') or l.name == 'Sick'), lt_annual)
    leave_count = 0
    if lt_annual:
        for yr in range(doj.year, today.year + 1):
            # annual leave in May
            fd = date(yr, 5, 10)
            if fd <= today:
                td = fd + timedelta(days=4)
                db.session.add(LeaveApplication(id=str(uuid.uuid4()), company_id=cid, employee_id=eid,
                    leave_type_id=lt_annual.id, from_date=fd, to_date=td, total_days=5,
                    reason='Annual family vacation', status='approved',
                    applied_at=datetime(yr, 5, 1, 10, 0)))
                leave_count += 1
            # sick leave in Nov
            fd2 = date(yr, 11, 15)
            if fd2 <= today and lt_sick:
                td2 = fd2 + timedelta(days=1)
                db.session.add(LeaveApplication(id=str(uuid.uuid4()), company_id=cid, employee_id=eid,
                    leave_type_id=lt_sick.id, from_date=fd2, to_date=td2, total_days=2,
                    reason='Fever / flu', status='approved', applied_at=datetime(yr, 11, 14, 9, 0)))
                leave_count += 1
    # one pending recent request
    if lt_annual:
        fd = today + timedelta(days=7)
        db.session.add(LeaveApplication(id=str(uuid.uuid4()), company_id=cid, employee_id=eid,
            leave_type_id=lt_annual.id, from_date=fd, to_date=fd + timedelta(days=1),
            total_days=2, reason='Personal work', status='pending', applied_at=datetime.utcnow()))
        leave_count += 1
    db.session.commit()
    print(f'  + {leave_count} leave applications')

    # ─── 10. Monthly salary slips for 5 years (with details) ───
    slip_count = 0
    if heads:
        # basic grows ~10% each year; start value 5 years ago
        def basic_for(year_index):
            return round(38000 * (1.10 ** year_index))
        m = date(doj.year, doj.month, 1)
        while m <= today.replace(day=1):
            year_index = m.year - doj.year
            basic = basic_for(year_index)
            hra = round(basic * 0.40)
            conv, med = 1600, 1250
            spl = round(basic * 0.30)
            earnings = [('Basic Salary', 'BASIC', basic), ('House Rent Allowance', 'HRA', hra),
                        ('Conveyance Allowance', 'CONV', conv), ('Medical Allowance', 'MED', med),
                        ('Special Allowance', 'SPL', spl)]
            gross = sum(a for _, _, a in earnings)
            pf = round(min(basic, 15000) * 0.12)
            pt = 200
            taxable_annual = gross * 12
            tds = round((taxable_annual * 0.05) / 12) if taxable_annual > 600000 else 0
            deductions = [('PF (Employee)', 'PF_EE', pf), ('Professional Tax', 'PT', pt)]
            if tds > 0:
                deductions.append(('TDS / Income Tax', 'TDS', tds))
            total_ded = sum(a for _, _, a in deductions)
            net = gross - total_ded
            wd = sum(1 for dd in range(1, monthrange(m.year, m.month)[1] + 1) if date(m.year, m.month, dd).weekday() < 5)
            slip = SalarySlip(id=str(uuid.uuid4()), company_id=cid, employee_id=eid,
                month=m.month, year=m.year, basic_pay=basic, gross_earnings=gross,
                total_deductions=total_ded, net_salary=net, pf_employee=pf,
                pf_employer=round(min(basic, 15000) * 0.0367), professional_tax=pt, tds=tds,
                working_days=wd, days_present=wd - random.randint(0, 2), days_absent=random.randint(0, 1),
                days_leave=random.randint(0, 1),
                status='paid' if m < today.replace(day=1) else 'approved',
                payment_mode='bank_transfer', payment_date=date(m.year, m.month, min(28, monthrange(m.year, m.month)[1])),
                generated_at=datetime(m.year, m.month, 1), paid_at=datetime(m.year, m.month, 28))
            db.session.add(slip)
            db.session.flush()
            for name, code, amt in earnings:
                db.session.add(SalarySlipDetail(id=str(uuid.uuid4()), salary_slip_id=slip.id,
                    head_name=name, head_code=code, head_type='earning', amount=amt))
            for name, code, amt in deductions:
                db.session.add(SalarySlipDetail(id=str(uuid.uuid4()), salary_slip_id=slip.id,
                    head_name=name, head_code=code, head_type='deduction', amount=amt, is_statutory=True))
            slip_count += 1
            # next month
            m = date(m.year + (m.month // 12), (m.month % 12) + 1, 1)
            if slip_count % 12 == 0:
                db.session.commit()
        db.session.commit()
    print(f'  + {slip_count} salary slips')

    # ─── 11. Bonuses (Diwali + annual each year) ───
    bonus_count = 0
    for yr in range(doj.year, today.year + 1):
        for btype, mth, amt, desc in [('diwali', 10, 25000, 'Diwali festival bonus'),
                                       ('annual', 3, 60000, 'Annual performance bonus')]:
            if date(yr, mth, 1) <= today:
                db.session.add(Bonus(id=str(uuid.uuid4()), company_id=cid, employee_id=eid,
                    bonus_type=btype, amount=amt, month=mth, year=yr, description=desc,
                    paid=True, created_at=datetime(yr, mth, 1)))
                bonus_count += 1
    db.session.commit()
    print(f'  + {bonus_count} bonuses')

    # ─── 12. Loan (taken 2 years ago, partly paid) ───
    db.session.add(EmployeeLoan(id=str(uuid.uuid4()), company_id=cid, employee_id=eid,
        loan_type='personal', amount=300000, emi_amount=12500, total_emis=24, paid_emis=18,
        interest_rate=9.5, purpose='Home renovation', status='active',
        sanctioned_by='HR', sanctioned_date=date(today.year - 2, 1, 15),
        created_at=datetime(today.year - 2, 1, 15)))
    db.session.commit()
    print('  + 1 loan')

    # ─── 13. Performance reviews (annual, 5 years) + metrics ───
    ratings = [3.6, 3.9, 4.1, 4.3, 4.5]
    review_count = 0
    for i, yr in enumerate(range(doj.year, doj.year + 5)):
        if date(yr, 12, 31) > today and yr == today.year:
            # current year review still in progress
            status, submitted = 'draft', None
            rating = None
        else:
            status, submitted = 'submitted', datetime(min(yr + 1, today.year), 1, 15)
            rating = ratings[min(i, len(ratings) - 1)]
        r = PerformanceReview(id=str(uuid.uuid4()), company_id=cid, employee_id=eid,
            review_type='annual', period_start=date(yr, 1, 1), period_end=date(yr, 12, 31),
            overall_rating=rating, status=status, submitted_at=submitted,
            strengths='Strong technical ownership, mentors juniors, reliable delivery.',
            areas_for_improvement='Can improve stakeholder communication and delegation.',
            reviewer_comment=f'Solid year. Consistent performer rated {rating}.' if rating else 'Review in progress.',
            created_at=datetime(yr, 12, 20))
        db.session.add(r); db.session.flush()
        for mname, wt, score in [('Technical Skills', 30, (rating or 4)), ('Delivery', 25, (rating or 4)),
                                 ('Teamwork', 20, (rating or 4) - 0.2), ('Communication', 15, (rating or 4) - 0.5),
                                 ('Innovation', 10, (rating or 4) + 0.1)]:
            db.session.add(PerformanceMetric(id=str(uuid.uuid4()), review_id=r.id, metric_name=mname,
                weightage=wt, score=round(min(5, max(1, score)), 1), target=4.5))
        review_count += 1
    db.session.commit()
    print(f'  + {review_count} performance reviews')

    # ─── 14. Goals ───
    goals = [
        ('Migrate monolith to microservices', 'annual', 'okr', 100, 'completed', date(today.year - 1, 1, 1), date(today.year - 1, 12, 31)),
        ('Reduce API latency by 30%', 'quarterly', 'kpi', 80, 'active', date(today.year, 1, 1), date(today.year, 6, 30)),
        ('Mentor 2 junior engineers', 'annual', 'personal', 60, 'active', date(today.year, 1, 1), date(today.year, 12, 31)),
        ('Get AWS Solutions Architect cert', 'quarterly', 'personal', 40, 'active', date(today.year, 4, 1), date(today.year, 9, 30)),
    ]
    for title, gt, cat, prog, st, sd, ed in goals:
        db.session.add(Goal(id=str(uuid.uuid4()), employee_id=eid, title=title, description=title,
            goal_type=gt, category=cat, progress=prog, status=st, start_date=sd, end_date=ed,
            created_at=datetime(sd.year, sd.month, 1)))
    db.session.commit()
    print(f'  + {len(goals)} goals')

    # ─── 15. 360 feedback ───
    for rev, comm, team, lead, rel, inno, overall, strengths in [
        ('peer', 4, 5, 4, 5, 4, 4, 'Great team player, always helps unblock others.'),
        ('manager', 4, 4, 4, 5, 4, 4, 'Dependable and technically strong.'),
        ('subordinate', 5, 5, 4, 4, 5, 5, 'Excellent mentor and patient guide.'),
    ]:
        db.session.add(Feedback360(id=str(uuid.uuid4()), employee_id=eid,
            reviewer_id='peer@acme.com', review_type=rev, communication=comm, teamwork=team,
            leadership=lead, reliability=rel, innovation=inno, overall=overall,
            strengths=strengths, improvements='Delegate more.'))
    db.session.commit()
    print('  + 3 360-feedback entries')

    print('\nDONE. Employee id:', eid)
    print('Login as employee:  raj.kumar@acme.com / password123  (company HRM-001)')
