from flask import Blueprint, request, jsonify, g
from app import db
from app.models import (
    PayrollHead, EmployeeSalary, SalarySlip, SalarySlipDetail,
    EmployeeLoan, Bonus, Gratuity, Employee, Attendance, LeaveApplication,
    Holiday, Company, PayrollSettings, TaxDeclaration, TaxRegimeSelection,
    Form16, Arrear, FullFinalSettlement, EmployeeExit
)
import uuid, math, json
from datetime import date, datetime, timedelta
from calendar import monthrange

payroll_bp = Blueprint('payroll', __name__)

# ─── HELPERS ───

MONTHS = ['','January','February','March','April','May','June','July','August','September','October','November','December']

def get_settings():
    s = PayrollSettings.query.filter_by(company_id=g.company_id).first()
    if not s:
        s = PayrollSettings(id=str(uuid.uuid4()), company_id=g.company_id)
        db.session.add(s)
        db.session.commit()
    return s

def get_working_days(month, year):
    total = 0
    for d in range(1, monthrange(year, month)[1] + 1):
        dt = date(year, month, d)
        if dt.weekday() < 6:
            total += 1
    return total

def days_in_month(month, year):
    return monthrange(year, month)[1]

# ─── SETTINGS ───

@payroll_bp.route('/settings', methods=['GET', 'PUT'])
def settings():
    s = get_settings()
    if request.method == 'GET':
        return jsonify({'data': {
            'id': s.id, 'pf_wage_limit': float(s.pf_wage_limit or 15000),
            'pf_employee_pct': float(s.pf_employee_pct or 12),
            'pf_employer_pct': float(s.pf_employer_pct or 3.67),
            'eps_pct': float(s.eps_pct or 8.33),
            'eps_max_wage': float(s.eps_max_wage or 15000),
            'esi_wage_limit': float(s.esi_wage_limit or 21000),
            'esi_employee_pct': float(s.esi_employee_pct or 0.75),
            'esi_employer_pct': float(s.esi_employer_pct or 3.25),
            'professional_tax_monthly': float(s.professional_tax_monthly or 200),
            'professional_tax_yearly_max': float(s.professional_tax_yearly_max or 2400),
            'hra_metro_pct': float(s.hra_metro_pct or 50),
            'hra_non_metro_pct': float(s.hra_non_metro_pct or 40),
            'conveyance_standard': float(s.conveyance_standard or 1600),
            'medical_standard': float(s.medical_standard or 1250),
            'tax_regime': s.tax_regime or 'old',
        }}), 200
    d = request.json
    for k, v in d.items():
        if hasattr(s, k):
            setattr(s, k, v)
    db.session.commit()
    return jsonify({'message': 'Settings updated'}), 200

# ─── SEED DEFAULT HEADS ───

DEFAULT_HEADS = [
    {'name': 'Basic Salary', 'code': 'BASIC', 'head_type': 'earning', 'category': 'basic', 'is_percentage': False, 'is_taxable': True, 'is_mandatory': True},
    {'name': 'House Rent Allowance', 'code': 'HRA', 'head_type': 'earning', 'category': 'allowance', 'is_percentage': True, 'percentage_of': 'BASIC', 'percentage_value': 40, 'max_amount': None, 'is_taxable': True, 'is_mandatory': True},
    {'name': 'Conveyance Allowance', 'code': 'CONV', 'head_type': 'earning', 'category': 'allowance', 'is_percentage': False, 'max_amount': 1600, 'is_taxable': False, 'is_mandatory': True},
    {'name': 'Medical Allowance', 'code': 'MED', 'head_type': 'earning', 'category': 'allowance', 'is_percentage': False, 'max_amount': 1250, 'is_taxable': False, 'is_mandatory': True},
    {'name': 'Special Allowance', 'code': 'SPL', 'head_type': 'earning', 'category': 'allowance', 'is_percentage': False, 'is_taxable': True, 'is_mandatory': False},
    {'name': 'Leave Travel Allowance', 'code': 'LTA', 'head_type': 'earning', 'category': 'allowance', 'is_percentage': False, 'is_taxable': True, 'is_mandatory': False},
    {'name': 'Children Education Allowance', 'code': 'CEA', 'head_type': 'earning', 'category': 'allowance', 'is_percentage': False, 'max_amount': 200, 'is_taxable': True, 'is_mandatory': False},
    {'name': 'Performance Bonus', 'code': 'BONUS', 'head_type': 'earning', 'category': 'bonus', 'is_percentage': False, 'is_taxable': True, 'is_mandatory': False},
    {'name': 'Overtime Pay', 'code': 'OT', 'head_type': 'earning', 'category': 'overtime', 'is_percentage': False, 'is_taxable': True, 'is_mandatory': False},
    {'name': 'Arrears', 'code': 'ARR', 'head_type': 'earning', 'category': 'arrear', 'is_percentage': False, 'is_taxable': True, 'is_mandatory': False},
    {'name': 'Employee PF', 'code': 'PF_EE', 'head_type': 'deduction', 'category': 'pf', 'is_percentage': True, 'percentage_of': 'BASIC', 'percentage_value': 12, 'is_taxable': False, 'is_mandatory': True},
    {'name': 'Employer PF', 'code': 'PF_ER', 'head_type': 'deduction', 'category': 'pf_employer', 'is_percentage': True, 'percentage_of': 'BASIC', 'percentage_value': 3.67, 'is_taxable': False, 'is_mandatory': True},
    {'name': 'Employer EPS', 'code': 'EPS', 'head_type': 'deduction', 'category': 'eps', 'is_percentage': True, 'percentage_of': 'BASIC', 'percentage_value': 8.33, 'is_taxable': False, 'is_mandatory': True},
    {'name': 'Professional Tax', 'code': 'PT', 'head_type': 'deduction', 'category': 'tax', 'is_percentage': False, 'is_taxable': False, 'is_mandatory': True},
    {'name': 'ESI Employee', 'code': 'ESI_EE', 'head_type': 'deduction', 'category': 'esi', 'is_percentage': True, 'percentage_of': 'GROSS', 'percentage_value': 0.75, 'is_taxable': False, 'is_mandatory': False},
    {'name': 'ESI Employer', 'code': 'ESI_ER', 'head_type': 'deduction', 'category': 'esi_employer', 'is_percentage': True, 'percentage_of': 'GROSS', 'percentage_value': 3.25, 'is_taxable': False, 'is_mandatory': False},
    {'name': 'TDS / Income Tax', 'code': 'TDS', 'head_type': 'deduction', 'category': 'tax', 'is_percentage': False, 'is_taxable': False, 'is_mandatory': True},
    {'name': 'Loan Deduction', 'code': 'LOAN', 'head_type': 'deduction', 'category': 'loan', 'is_percentage': False, 'is_taxable': False, 'is_mandatory': False},
    {'name': 'Leave Deduction', 'code': 'LV_DED', 'head_type': 'deduction', 'category': 'leave', 'is_percentage': False, 'is_taxable': False, 'is_mandatory': False},
    {'name': 'Voluntary PF', 'code': 'VPF', 'head_type': 'deduction', 'category': 'pf', 'is_percentage': False, 'is_taxable': False, 'is_mandatory': False},
    {'name': 'Income Tax Surcharge', 'code': 'SURCHARGE', 'head_type': 'deduction', 'category': 'tax', 'is_percentage': False, 'is_taxable': False, 'is_mandatory': False},
]

@payroll_bp.route('/heads/seed', methods=['POST'])
def seed_heads():
    existing = PayrollHead.query.filter_by(company_id=g.company_id).count()
    if existing > 0:
        return jsonify({'message': f'{existing} heads already exist'}), 200
    created = []
    for h in DEFAULT_HEADS:
        head = PayrollHead(
            id=str(uuid.uuid4()), company_id=g.company_id, **h
        )
        db.session.add(head)
        created.append(head)
    db.session.commit()
    return jsonify({'message': f'Seeded {len(created)} default heads', 'data': [h.to_dict() for h in created]}), 201

PayrollHead.to_dict = lambda self: {
    'id': self.id, 'name': self.name, 'code': self.code,
    'head_type': self.head_type, 'type': self.head_type, 'category': self.category,
    'description': f"{self.category or ''}".replace('_', ' ').title() or None,
    'is_percentage': self.is_percentage,
    'percentage_of': self.percentage_of,
    'percentage_value': float(self.percentage_value) if self.percentage_value else None,
    'max_amount': float(self.max_amount) if self.max_amount else None,
    'is_taxable': self.is_taxable, 'is_mandatory': self.is_mandatory,
}

@payroll_bp.route('/heads', methods=['GET', 'POST'])
def heads():
    if request.method == 'GET':
        heads = PayrollHead.query.filter_by(company_id=g.company_id).all()
        if not heads:
            for h in DEFAULT_HEADS:
                head = PayrollHead(id=str(uuid.uuid4()), company_id=g.company_id, **h)
                db.session.add(head)
            db.session.commit()
            heads = PayrollHead.query.filter_by(company_id=g.company_id).all()
        earnings = [h.to_dict() for h in heads if h.head_type == 'earning']
        deductions = [h.to_dict() for h in heads if h.head_type == 'deduction']
        return jsonify({'data': [h.to_dict() for h in heads], 'earnings': earnings, 'deductions': deductions}), 200
    d = request.json
    h = PayrollHead(
        id=str(uuid.uuid4()), company_id=g.company_id,
        name=d['name'], code=d.get('code'), head_type=d['head_type'],
        category=d.get('category'), is_percentage=d.get('is_percentage', False),
        percentage_of=d.get('percentage_of'), percentage_value=d.get('percentage_value'),
        max_amount=d.get('max_amount'), is_taxable=d.get('is_taxable', False),
        is_mandatory=d.get('is_mandatory', False)
    )
    db.session.add(h)
    db.session.commit()
    return jsonify({'data': h.to_dict(), 'message': 'Created'}), 201

@payroll_bp.route('/heads/<hid>', methods=['PUT', 'DELETE'])
def head_detail(hid):
    h = PayrollHead.query.filter_by(id=hid, company_id=g.company_id).first()
    if not h:
        return jsonify({'error': 'Not found'}), 404
    if request.method == 'DELETE':
        db.session.delete(h)
        db.session.commit()
        return jsonify({'message': 'Deleted'}), 200
    d = request.json
    for k, v in d.items():
        if hasattr(h, k):
            setattr(h, k, v)
    db.session.commit()
    return jsonify({'data': h.to_dict(), 'message': 'Updated'}), 200

# ─── EMPLOYEE SALARY STRUCTURE ───

@payroll_bp.route('/structure/<eid>', methods=['GET', 'POST'])
def structure(eid):
    emp = Employee.query.filter_by(id=eid, company_id=g.company_id).first()
    if not emp:
        return jsonify({'error': 'Employee not found'}), 404
    if request.method == 'GET':
        entries = EmployeeSalary.query.filter_by(employee_id=eid).all()
        heads = PayrollHead.query.filter_by(company_id=g.company_id).all()
        head_map = {h.id: h for h in heads}
        details = []
        for s in entries:
            h = head_map.get(s.payroll_head_id)
            details.append({
                'id': s.id, 'payroll_head_id': s.payroll_head_id,
                'head_name': h.name if h else 'Unknown',
                'head_code': h.code if h else '',
                'head_type': h.head_type if h else '',
                'category': h.category if h else '',
                'amount': float(s.amount or 0),
                'effective_from': s.effective_from.isoformat() if s.effective_from else None,
            })
        return jsonify({'data': details, 'employee': emp.to_dict()}), 200
    d = request.json
    entries = d.get('entries', [d])
    old = EmployeeSalary.query.filter_by(employee_id=eid).all()
    for o in old:
        db.session.delete(o)
    created = []
    today = date.today()
    for e in entries:
        s = EmployeeSalary(
            id=str(uuid.uuid4()), company_id=g.company_id, employee_id=eid,
            payroll_head_id=e['payroll_head_id'], amount=e.get('amount', 0),
            effective_from=datetime.strptime(e.get('effective_from', today.isoformat()), '%Y-%m-%d').date()
        )
        db.session.add(s)
        created.append(s)
    db.session.commit()
    gross = sum(float(s.amount or 0) for s in created)
    heads = PayrollHead.query.filter_by(company_id=g.company_id).all()
    head_map = {h.id: h for h in heads}
    total_ctc = 0
    for s in created:
        h = head_map.get(s.payroll_head_id)
        if h and h.head_type == 'earning':
            total_ctc += float(s.amount or 0) * 12
    for s in created:
        h = head_map.get(s.payroll_head_id)
        if h and h.category in ('pf_employer', 'eps', 'esi_employer'):
            total_ctc += float(s.amount or 0) * 12
    return jsonify({
        'data': [{
            'id': s.id, 'payroll_head_id': s.payroll_head_id,
            'amount': float(s.amount or 0),
            'head_name': head_map[s.payroll_head_id].name if s.payroll_head_id in head_map else ''
        } for s in created],
        'message': 'Salary structure saved',
        'gross_monthly': round(gross, 2),
        'ctc_annual': round(total_ctc, 2),
    }), 201

@payroll_bp.route('/ctc/<eid>', methods=['GET'])
def ctc_breakup(eid):
    emp = Employee.query.filter_by(id=eid, company_id=g.company_id).first()
    if not emp:
        return jsonify({'error': 'Not found'}), 404
    entries = EmployeeSalary.query.filter_by(employee_id=eid).all()
    heads = PayrollHead.query.filter_by(company_id=g.company_id).all()
    head_map = {h.id: h for h in heads}
    earnings = []; employer_contributions = []; total_monthly = 0
    for s in entries:
        h = head_map.get(s.payroll_head_id)
        if not h: continue
        item = {'head': h.name, 'code': h.code, 'monthly': float(s.amount or 0), 'annual': float(s.amount or 0) * 12}
        if h.head_type == 'earning':
            earnings.append(item)
            total_monthly += float(s.amount or 0)
        elif h.category in ('pf_employer', 'eps', 'esi_employer'):
            employer_contributions.append(item)
            total_monthly += float(s.amount or 0)
    ctc_annual = sum(e['annual'] for e in earnings) + sum(e['annual'] for e in employer_contributions)
    return jsonify({'data': {
        'earnings': earnings,
        'employer_contributions': employer_contributions,
        'total_monthly': round(total_monthly, 2),
        'total_ctc_annual': round(ctc_annual, 2),
        'employee_name': emp.full_name,
    }}), 200

# ─── TAX COMPUTATION ───

def compute_tax(annual_gross, ded_80c, ded_80d, ded_80g, ded_80e, ded_80ccd, ded_80tta, other_income, regime='old', metro=False, hra_received=0, hra_paid=0, basic=0):
    total_income = annual_gross + other_income

    if regime == 'new':
        standard_deduction = 75000
        income_after_std = max(total_income - standard_deduction, 0)
        slabs = [(400000, 0), (400000, 0.05), (400000, 0.1), (400000, 0.15), (400000, 0.2), (999999999, 0.3)]
        tax = 0
        remaining = income_after_std
        for slab_limit, rate in slabs:
            if remaining <= 0: break
            taxable = min(remaining, slab_limit)
            tax += taxable * rate
            remaining -= taxable
        rebate = min(tax, 60000) if income_after_std <= 700000 else 0
        tax = max(tax - rebate, 0)
    else:
        standard_deduction = 50000
        hra_exemption = 0
        if hra_paid > 0:
            hra_exemption = min(hra_received * 12, hra_paid * 12 - basic * 12 * 0.1, (basic * 12 * 0.5 if metro else basic * 12 * 0.4))
            hra_exemption = max(hra_exemption, 0)
        gross_after_hra = total_income - hra_exemption
        income_after_std = max(gross_after_hra - standard_deduction, 0)
        total_deductions = min(ded_80c or 0, 150000) + (ded_80d or 0) + (ded_80g or 0) + (ded_80e or 0) + min(ded_80ccd or 0, 50000) + min(ded_80tta or 0, 10000)
        taxable_income = max(income_after_std - total_deductions, 0)
        slabs = [(250000, 0), (250000, 0.05), (500000, 0.2), (999999999, 0.3)]
        tax = 0
        remaining = taxable_income
        for slab_limit, rate in slabs:
            if remaining <= 0: break
            taxable = min(remaining, slab_limit)
            tax += taxable * rate
            remaining -= taxable
        rebate = min(tax, 25000) if taxable_income <= 500000 else 0
        tax = max(tax - rebate, 0)

    cess = tax * 0.04
    total_tax = tax + cess
    monthly_tds = round(total_tax / 12, 2) if total_tax > 0 else 0
    return {
        'total_income': round(total_income, 2),
        'standard_deduction': standard_deduction,
        'gross_taxable': round(income_after_std, 2),
        'deductions_80c': round(min(ded_80c or 0, 150000), 2),
        'deductions_80d': round(ded_80d or 0, 2),
        'total_deductions': round(min(ded_80c or 0, 150000) + (ded_80d or 0) + (ded_80g or 0) + (ded_80e or 0) + min(ded_80ccd or 0, 50000) + min(ded_80tta or 0, 10000), 2),
        'taxable_income': round(taxable_income if regime == 'old' else income_after_std, 2),
        'tax_before_cess': round(tax, 2),
        'education_cess': round(cess, 2),
        'total_tax': round(total_tax, 2),
        'monthly_tds': monthly_tds,
    }

# ─── SALARY PROCESSING ───

def calculate_pt(monthly_gross):
    if monthly_gross <= 7500: return 0
    if monthly_gross <= 10000: return 175
    return 200

def calculate_esi(gross, settings):
    if gross <= float(getattr(settings, 'esi_wage_limit', 21000)):
        return {
            'employee': round(gross * float(settings.esi_employee_pct or 0.75) / 100, 2),
            'employer': round(gross * float(settings.esi_employer_pct or 3.25) / 100, 2),
            'applicable': True,
        }
    return {'employee': 0, 'employer': 0, 'applicable': False}

def process_single_employee(emp, month, year, settings=None):
    if not settings:
        settings = get_settings()
    heads = PayrollHead.query.filter_by(company_id=g.company_id).all()
    head_map = {h.code: h for h in heads if h.code}
    salary_entries = EmployeeSalary.query.filter_by(employee_id=emp.id).all()
    entry_map = {e.payroll_head_id: float(e.amount or 0) for e in salary_entries}

    basic_amount = 0
    earnings = {}
    for h in heads:
        if h.head_type != 'earning':
            continue
        amount = 0
        if h.id in entry_map:
            amount = entry_map[h.id]
        elif h.is_percentage and h.percentage_of and h.percentage_of in head_map:
            base_head = head_map[h.percentage_of]
            base_amount = entry_map.get(base_head.id, 0)
            if base_amount > 0:
                amount = base_amount * float(h.percentage_value or 0) / 100
                if h.max_amount and amount > float(h.max_amount):
                    amount = float(h.max_amount)
        if h.code == 'BASIC':
            basic_amount = amount
        if amount > 0:
            earnings[h.code or h.name] = {'name': h.name, 'amount': round(amount, 2), 'is_taxable': h.is_taxable}

    total_earnings = sum(e['amount'] for e in earnings.values())

    gross_for_pf = basic_amount
    pf_wage_limit = float(settings.pf_wage_limit or 15000)
    pf_applicable_gross = min(gross_for_pf, pf_wage_limit) if pf_wage_limit > 0 else gross_for_pf

    pf_employee = round(pf_applicable_gross * float(settings.pf_employee_pct or 12) / 100, 2)
    pf_employer = round(pf_applicable_gross * float(settings.pf_employer_pct or 3.67) / 100, 2)
    eps = round(min(pf_applicable_gross, float(getattr(settings, 'eps_max_wage', 15000))) * float(settings.eps_pct or 8.33) / 100, 2)

    esi = calculate_esi(total_earnings, settings)
    pt = calculate_pt(total_earnings)

    working_days = get_working_days(month, year)
    total_days = days_in_month(month, year)

    attendance = Attendance.query.filter_by(
        company_id=g.company_id, employee_id=emp.id
    ).filter(
        Attendance.date.between(date(year, month, 1), date(year, month, total_days))
    ).all()
    present = sum(1 for a in attendance if a.status in ('present', 'late', 'half_day'))
    absent = sum(1 for a in attendance if a.status == 'absent')
    leave_days = sum(1 for a in attendance if a.status == 'leave')

    leaves_approved = LeaveApplication.query.filter_by(
        employee_id=emp.id, company_id=g.company_id, status='approved'
    ).filter(
        LeaveApplication.from_date <= date(year, month, total_days),
        LeaveApplication.to_date >= date(year, month, 1)
    ).all()
    approved_leave_days = 0
    for lv in leaves_approved:
        start = max(lv.from_date, date(year, month, 1))
        end = min(lv.to_date, date(year, month, total_days))
        approved_leave_days += (end - start).days + 1

    unpaid_days = max(absent - approved_leave_days, 0)
    per_day_rate = total_earnings / max(total_days, 1)
    leave_deduction = round(unpaid_days * per_day_rate, 2)

    loans = EmployeeLoan.query.filter_by(
        employee_id=emp.id, company_id=g.company_id, status='active'
    ).all()
    total_loan_emi = sum(float(l.emi_amount or 0) for l in loans)

    tax_decl = TaxDeclaration.query.filter_by(
        employee_id=emp.id, company_id=g.company_id,
        financial_year=f"{year if month >= 4 else year - 1}-{year + 1 if month >= 4 else year}"
    ).first()

    fy_income = total_earnings * 12 if month >= 4 else total_earnings * (month if month < 4 else month - 4 + 1)
    tax_dec_80c = float(tax_decl.section_80c_total or 0) if tax_decl else 0
    tax_dec_80d = float(tax_decl.section_80d_self or 0) + float(tax_decl.section_80d_parents or 0) if tax_decl else 0
    tax_dec_80g = float(tax_decl.section_80g_donations or 0) if tax_decl else 0
    tax_80e = float(tax_decl.section_80e_education_loan or 0) if tax_decl else 0
    tax_80ccd = float(tax_decl.section_80ccd1b_nps or 0) if tax_decl else 0
    tax_80tta = float(tax_decl.section_80tta_savings_interest or 0) if tax_decl else 0
    other_income = float(tax_decl.other_income or 0) if tax_decl else 0

    regime = settings.tax_regime or 'old'
    tax_selection = TaxRegimeSelection.query.filter_by(
        employee_id=emp.id, company_id=g.company_id
    ).first()
    if tax_selection:
        regime = tax_selection.regime

    tax_result = compute_tax(
        fy_income, tax_dec_80c, tax_dec_80d, tax_dec_80g,
        tax_80e, tax_80ccd, tax_80tta, other_income, regime
    )

    tds_this_month = round(tax_result['monthly_tds'], 2)

    arrears = Arrear.query.filter_by(
        employee_id=emp.id, company_id=g.company_id, status='pending'
    ).all()
    arrear_amount = sum(float(a.amount or 0) for a in arrears if a.is_addition)
    arrear_deduction = sum(float(a.amount or 0) for a in arrears if not a.is_addition)

    bonuses = Bonus.query.filter_by(
        employee_id=emp.id, company_id=g.company_id, paid=False
    ).filter(
        Bonus.month == month, Bonus.year == year
    ).all()
    bonus_amount = sum(float(b.amount or 0) for b in bonuses)

    deductions = {}
    deductions['PF (Employee)'] = {'amount': pf_employee, 'code': 'PF_EE', 'type': 'pf'}
    if esi['applicable'] and esi['employee'] > 0:
        deductions['ESI (Employee)'] = {'amount': esi['employee'], 'code': 'ESI_EE', 'type': 'esi'}
    if pt > 0:
        deductions['Professional Tax'] = {'amount': pt, 'code': 'PT', 'type': 'tax'}
    if tds_this_month > 0:
        deductions['TDS / Income Tax'] = {'amount': tds_this_month, 'code': 'TDS', 'type': 'tax'}
    if total_loan_emi > 0:
        deductions['Loan EMI'] = {'amount': total_loan_emi, 'code': 'LOAN', 'type': 'loan'}
    if leave_deduction > 0:
        deductions['Leave Without Pay'] = {'amount': leave_deduction, 'code': 'LV_DED', 'type': 'leave'}
    if arrear_deduction > 0:
        deductions['Arrear Deduction'] = {'amount': arrear_deduction, 'code': 'ARR_DED', 'type': 'other'}

    total_deductions = sum(d['amount'] for d in deductions.values())
    net_salary = total_earnings + arrear_amount + bonus_amount - total_deductions

    slip = SalarySlip(
        id=str(uuid.uuid4()), company_id=g.company_id, employee_id=emp.id,
        month=month, year=year,
        basic_pay=basic_amount, gross_earnings=total_earnings,
        total_deductions=total_deductions, net_salary=max(net_salary, 0),
        pf_employee=pf_employee, pf_employer=pf_employer,
        professional_tax=pt, tds=tds_this_month,
        esi=esi['employee'], loan_deduction=total_loan_emi,
        leave_deductions=leave_deduction, bonus=bonus_amount,
        overtime_pay=0, incentive=0,
        working_days=working_days, days_present=present,
        days_absent=absent, days_leave=approved_leave_days,
        status='pending', generated_at=datetime.utcnow()
    )
    db.session.add(slip)
    db.session.flush()

    detail_entries = []
    for code, info in earnings.items():
        detail_entries.append(SalarySlipDetail(
            id=str(uuid.uuid4()), salary_slip_id=slip.id,
            head_name=info['name'], head_code=code,
            head_type='earning', amount=info['amount']
        ))
    for name, info in deductions.items():
        detail_entries.append(SalarySlipDetail(
            id=str(uuid.uuid4()), salary_slip_id=slip.id,
            head_name=name, head_code=info['code'],
            head_type='deduction', amount=info['amount']
        ))
    for d in detail_entries:
        db.session.add(d)

    for a in arrears:
        a.status = 'processed'
        a.processed_in_month = month
        a.processed_in_year = year
    for b in bonuses:
        b.paid = True

    return slip, {
        'earnings': earnings,
        'deductions': {k: v['amount'] for k, v in deductions.items()},
        'total_earnings': total_earnings,
        'total_deductions': total_deductions,
        'net_salary': max(net_salary, 0),
        'pf_employee': pf_employee, 'pf_employer': pf_employer,
        'esi': esi, 'professional_tax': pt, 'tds': tds_this_month,
        'working_days': working_days, 'present': present,
        'absent': absent, 'leave_days': approved_leave_days,
        'unpaid_days': unpaid_days, 'leave_deduction': leave_deduction,
        'loan_emi': total_loan_emi, 'arrear_amount': arrear_amount,
        'bonus_amount': bonus_amount, 'ctc_annual': round(total_earnings * 12 + pf_employer * 12 + esi['employer'] * 12, 2),
        'tax_computation': tax_result,
    }

@payroll_bp.route('/salary/process', methods=['POST'])
def process_salary():
    d = request.json or {}
    month = int(d.get('month', date.today().month))
    year = int(d.get('year', date.today().year))
    employee_id = d.get('employee_id')

    q = Employee.query.filter_by(company_id=g.company_id, status='active')
    if employee_id:
        q = q.filter_by(id=employee_id)
    employees = q.all()

    settings = get_settings()
    processed = []
    errors = []

    for emp in employees:
        existing = SalarySlip.query.filter_by(
            company_id=g.company_id, employee_id=emp.id,
            month=month, year=year
        ).first()
        if existing:
            errors.append({'employee': emp.full_name, 'error': 'Already processed'})
            continue
        try:
            slip, details = process_single_employee(emp, month, year, settings)
            db.session.commit()
            processed.append({
                'slip_id': slip.id,
                'employee_id': emp.id,
                'employee_name': emp.full_name,
                'net_salary': details['net_salary'],
                'gross': details['total_earnings'],
                'deductions': details['total_deductions'],
            })
        except Exception as ex:
            db.session.rollback()
            errors.append({'employee': emp.full_name, 'error': str(ex)})

    return jsonify({
        'data': processed,
        'errors': errors,
        'message': f'Processed {len(processed)} slips with {len(errors)} errors',
    }), 201

# ─── SALARY SLIPS ───

@payroll_bp.route('/salary', methods=['GET'])
def list_salary():
    q = SalarySlip.query.filter_by(company_id=g.company_id)
    m = request.args.get('month')
    y = request.args.get('year')
    eid = request.args.get('employee_id')
    status = request.args.get('status')
    if m: q = q.filter_by(month=int(m))
    if y: q = q.filter_by(year=int(y))
    if eid: q = q.filter_by(employee_id=eid)
    if status: q = q.filter_by(status=status)
    q = q.order_by(SalarySlip.year.desc(), SalarySlip.month.desc(), SalarySlip.generated_at.desc())
    slips = []
    for s in q.all():
        emp = Employee.query.get(s.employee_id)
        slips.append({
            'id': s.id, 'employee_id': s.employee_id,
            'employee_name': emp.full_name if emp else 'Unknown',
            'employee_code': emp.employee_code if emp else '',
            'month': s.month, 'year': s.year,
            'month_name': MONTHS[s.month] if 1 <= (s.month or 0) <= 12 else str(s.month),
            'basic_pay': float(s.basic_pay or 0),
            'gross_earnings': float(s.gross_earnings or 0),
            'gross': float(s.gross_earnings or 0),
            'gross_pay': float(s.gross_earnings or 0),
            'total_deductions': float(s.total_deductions or 0),
            'deductions': float(s.total_deductions or 0),
            'net_salary': float(s.net_salary or 0),
            'net': float(s.net_salary or 0),
            'net_pay': float(s.net_salary or 0),
            'pf_employee': float(s.pf_employee or 0),
            'pf_employer': float(s.pf_employer or 0),
            'professional_tax': float(s.professional_tax or 0),
            'tds': float(s.tds or 0),
            'esi': float(s.esi or 0),
            'loan_deduction': float(s.loan_deduction or 0),
            'leave_deductions': float(s.leave_deductions or 0),
            'bonus': float(s.bonus or 0),
            'working_days': s.working_days,
            'days_present': s.days_present,
            'days_absent': s.days_absent,
            'days_leave': s.days_leave,
            'status': s.status,
            'generated_at': s.generated_at.isoformat() if s.generated_at else None,
        })
    return jsonify({'data': slips}), 200

@payroll_bp.route('/salary/<sid>', methods=['GET'])
def salary_detail(sid):
    s = SalarySlip.query.filter_by(id=sid, company_id=g.company_id).first()
    if not s:
        return jsonify({'error': 'Not found'}), 404
    emp = Employee.query.get(s.employee_id)
    details = SalarySlipDetail.query.filter_by(salary_slip_id=s.id).all()
    company = Company.query.get(g.company_id)

    earnings = [{'name': d.head_name, 'code': d.head_code, 'amount': float(d.amount)} for d in details if d.head_type == 'earning']
    deductions = [{'name': d.head_name, 'code': d.head_code, 'amount': float(d.amount)} for d in details if d.head_type == 'deduction']
    total_earnings = sum(e['amount'] for e in earnings)
    total_deductions = sum(d['amount'] for d in deductions)

    return jsonify({'data': {
        'id': s.id, 'employee_id': s.employee_id,
        'employee': {
            'name': emp.full_name if emp else '',
            'code': emp.employee_code if emp else '',
            'department': emp.department.name if emp and emp.department else '',
            'designation': emp.job_title or '',
            'pan': emp.pan_no or '',
            'uan': emp.pf_uan or '',
            'bank_name': emp.bank_name or '',
            'bank_account': emp.bank_account_no or '',
            'ifsc': emp.ifsc_code or '',
        },
        'company': {
            'name': company.name if company else '',
            'address': f"{getattr(company, 'address', '') or ''}, {getattr(company, 'city', '') or ''}, {getattr(company, 'state', '') or ''}".strip(', '),
            'pan': company.pan or '',
            'tan': company.tan or '',
            'pf_code': company.pf_code or '',
            'esi_code': company.esi_code or '',
        },
        'month': s.month, 'year': s.year,
        'month_name': MONTHS[s.month] if 1 <= s.month <= 12 else str(s.month),
        'earnings': earnings, 'deductions': deductions,
        'total_earnings': total_earnings,
        'total_deductions': total_deductions,
        'net_salary': float(s.net_salary or 0),
        'basic_pay': float(s.basic_pay or 0),
        'pf_employee': float(s.pf_employee or 0),
        'pf_employer': float(s.pf_employer or 0),
        'professional_tax': float(s.professional_tax or 0),
        'tds': float(s.tds or 0),
        'esi': float(s.esi or 0),
        'loan_deduction': float(s.loan_deduction or 0),
        'leave_deductions': float(s.leave_deductions or 0),
        'bonus': float(s.bonus or 0),
        'overtime_pay': float(s.overtime_pay or 0),
        'working_days': s.working_days, 'days_present': s.days_present,
        'days_absent': s.days_absent, 'days_leave': s.days_leave,
        'status': s.status, 'payment_mode': s.payment_mode,
        'transaction_id': s.transaction_id,
        'generated_at': s.generated_at.isoformat() if s.generated_at else None,
        'paid_at': s.paid_at.isoformat() if s.paid_at else None,
    }}), 200


def _inr(n):
    """Format a number in the Indian numbering system, e.g. ₹1,23,456.00"""
    try:
        n = float(n or 0)
    except (TypeError, ValueError):
        n = 0.0
    sign = '-' if n < 0 else ''
    n = abs(n)
    whole = int(n)
    frac = int(round((n - whole) * 100))
    if frac == 100:
        whole += 1; frac = 0
    s = str(whole)
    if len(s) > 3:
        last3 = s[-3:]
        rest = s[:-3]
        parts = []
        while len(rest) > 2:
            parts.insert(0, rest[-2:]); rest = rest[:-2]
        if rest:
            parts.insert(0, rest)
        s = ','.join(parts) + ',' + last3
    return f"{sign}\u20b9{s}.{frac:02d}"


def _inr_words(n):
    """Convert a number to Indian English words, e.g. 123456 -> ₹ One Lakh Twenty-Three Thousand Four Hundred Fifty-Six Only"""
    try:
        n = float(n or 0)
    except (TypeError, ValueError):
        n = 0.0
    if n < 0:
        return f"Negative {_inr_words(-n)}"
    if n == 0:
        return "Zero Only"
    whole = int(n)
    frac = int(round((n - whole) * 100))

    ones = ['', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine',
            'Ten', 'Eleven', 'Twelve', 'Thirteen', 'Fourteen', 'Fifteen', 'Sixteen',
            'Seventeen', 'Eighteen', 'Nineteen']
    tens = ['', '', 'Twenty', 'Thirty', 'Forty', 'Fifty', 'Sixty', 'Seventy', 'Eighty', 'Ninety']

    def _convert_below_1000(num):
        res = ''
        if num >= 100:
            res += ones[num // 100] + ' Hundred '
            num %= 100
        if num >= 20:
            res += tens[num // 10] + ' '
            num %= 10
        if num > 0:
            res += ones[num] + ' '
        return res.strip()

    def _convert(num):
        if num == 0:
            return ''
        crore = num // 10000000
        num %= 10000000
        lakh = num // 100000
        num %= 100000
        thousand = num // 1000
        num %= 1000
        hundred = num
        parts = []
        if crore:
            parts.append(_convert_below_1000(crore) + ' Crore')
        if lakh:
            parts.append(_convert_below_1000(lakh) + ' Lakh')
        if thousand:
            parts.append(_convert_below_1000(thousand) + ' Thousand')
        if hundred:
            parts.append(_convert_below_1000(hundred))
        return ' '.join(parts)

    words = _convert(whole)
    if frac > 0:
        words += f" and {_convert_below_1000(frac)} Paise"
    return f"{words} Only"


@payroll_bp.route('/salary/<sid>/pdf', methods=['GET'])
def salary_pdf(sid):
    from io import BytesIO
    from flask import send_file
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import (
        SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
    )

    s = SalarySlip.query.filter_by(id=sid, company_id=g.company_id).first()
    if not s:
        return jsonify({'error': 'Not found'}), 404
    emp = Employee.query.get(s.employee_id)
    company = Company.query.get(g.company_id)
    details = SalarySlipDetail.query.filter_by(salary_slip_id=s.id).all()
    earnings = [(d.head_name, float(d.amount)) for d in details if d.head_type == 'earning']
    deductions = [(d.head_name, float(d.amount)) for d in details if d.head_type == 'deduction']
    # Fallback if no detail rows were stored
    if not earnings:
        earnings = [('Basic Salary', float(s.basic_pay or 0)),
                    ('Other Earnings', float((s.gross_earnings or 0) - (s.basic_pay or 0)))]
    if not deductions:
        deductions = [('Provident Fund', float(s.pf_employee or 0)),
                      ('Professional Tax', float(s.professional_tax or 0)),
                      ('TDS', float(s.tds or 0))]
        deductions = [d for d in deductions if d[1] > 0]

    total_earn = sum(a for _, a in earnings)
    total_ded = sum(a for _, a in deductions)
    net = float(s.net_salary or (total_earn - total_ded))
    month_name = MONTHS[s.month] if 1 <= (s.month or 0) <= 12 else str(s.month)

    BLACK = colors.black
    DARK = colors.HexColor('#333333')
    MID = colors.HexColor('#666666')
    LIGHT = colors.HexColor('#f5f5f5')
    BORDER = colors.HexColor('#cccccc')

    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, topMargin=12 * mm, bottomMargin=12 * mm,
                            leftMargin=14 * mm, rightMargin=14 * mm,
                            title=f'Payslip {month_name} {s.year}')
    styles = getSampleStyleSheet()
    h_company = ParagraphStyle('co', parent=styles['Title'], fontSize=15, textColor=BLACK, spaceAfter=1)
    h_sub = ParagraphStyle('sub', parent=styles['Normal'], fontSize=8, textColor=MID, leading=11)
    h_title = ParagraphStyle('pt', parent=styles['Normal'], fontSize=12, textColor=BLACK, alignment=2, spaceBefore=0)
    h_label = ParagraphStyle('lbl', parent=styles['Normal'], fontSize=7.5, textColor=MID, leading=9)
    h_value = ParagraphStyle('val', parent=styles['Normal'], fontSize=9, textColor=BLACK, leading=12)
    h_footer = ParagraphStyle('foot', parent=styles['Normal'], fontSize=7, textColor=MID, alignment=1, leading=9)
    h_white = ParagraphStyle('wh', parent=styles['Normal'], fontSize=9, textColor=colors.white, leading=11)
    h_white_r = ParagraphStyle('whr', parent=h_white, alignment=2)

    elems = []

    # Header with company and payslip title
    company_addr = ''
    if company:
        parts = []
        for attr in ['address', 'city', 'state', 'pincode']:
            v = getattr(company, attr, None)
            if v: parts.append(str(v))
        company_addr = ', '.join(parts)
    header = Table([[
        Paragraph(f"<b>{company.name if company else 'Company'}</b>", h_company),
        Paragraph(f"<b>PAYSLIP</b><br/><font size=7 color='#666666'>{month_name} {s.year}</font>", h_title),
    ]], colWidths=[100 * mm, 78 * mm])
    header.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    elems.append(header)
    if company_addr:
        elems.append(Paragraph(company_addr, h_sub))
    elems.append(Spacer(1, 3))
    elems.append(HRFlowable(width='100%', thickness=1.5, color=BLACK))
    elems.append(Spacer(1, 6))

    # Employee info grid
    def cell(lbl_text, val_text):
        return [Paragraph(lbl_text, h_label), Paragraph(str(val_text or '-'), h_value)]
    info_data = [
        cell('Employee Name', emp.full_name if emp else '') + cell('Employee Code', emp.employee_code if emp else ''),
        cell('Designation', (emp.job_title if emp else '') or '-') + cell('Department', (emp.department.name if emp and emp.department else '-')),
        cell('PAN', (emp.pan_no if emp else '') or '-') + cell('UAN', (emp.pf_uan if emp else '') or '-'),
        cell('Bank A/C', (emp.bank_account_no if emp else '') or '-') + cell('IFSC', (emp.ifsc_code if emp else '') or '-'),
        cell('Date of Joining', (emp.date_of_joining.isoformat() if emp and emp.date_of_joining else '-')) + cell('Work Location', (emp.work_location if emp else '') or '-'),
        cell('Working Days', str(s.working_days or '-')) + cell('Paid Days', str(s.days_present or '-')),
    ]
    if s.days_absent or s.days_leave:
        info_data.append(
            cell('Days Absent', str(s.days_absent or '0')) + cell('Days Leave', str(s.days_leave or '0'))
        )
    info = Table(info_data, colWidths=[32 * mm, 57 * mm, 32 * mm, 57 * mm])
    info.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 0.5, BORDER),
        ('INNERGRID', (0, 0), (-1, -1), 0.3, BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 6), ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('BACKGROUND', (0, 0), (0, 1), LIGHT),
        ('BACKGROUND', (2, 0), (2, 1), LIGHT),
        ('BACKGROUND', (0, 2), (0, 3), LIGHT),
        ('BACKGROUND', (2, 2), (2, 3), LIGHT),
        ('BACKGROUND', (0, 4), (0, 5), LIGHT),
        ('BACKGROUND', (2, 4), (2, 5), LIGHT),
    ]))
    elems.append(info)
    elems.append(Spacer(1, 8))

    # Earnings + Deductions tables side by side
    def money_table(title, rows, total_label, total_amt):
        data = []
        for name, amt in rows:
            data.append([Paragraph(name, ParagraphStyle('rl', parent=styles['Normal'], fontSize=8.5, textColor=BLACK, leading=11)),
                         Paragraph(_inr(amt), ParagraphStyle('rr', parent=styles['Normal'], fontSize=8.5, textColor=BLACK, alignment=2, leading=11))])
        data.append([Paragraph(f"<b>{total_label}</b>", ParagraphStyle('rl', parent=styles['Normal'], fontSize=8.5, textColor=BLACK, leading=11)),
                     Paragraph(f"<b>{_inr(total_amt)}</b>", ParagraphStyle('rr', parent=styles['Normal'], fontSize=8.5, textColor=BLACK, alignment=2, leading=11))])
        t = Table(data, colWidths=[52 * mm, 34 * mm])
        t.setStyle(TableStyle([
            ('BOX', (0, 0), (-1, -1), 0.5, BORDER),
            ('LINEBELOW', (0, 0), (-1, 0), 0.5, BORDER),
            ('LINEBELOW', (0, 1), (-1, -2), 0.3, BORDER),
            ('LINEABOVE', (0, -1), (-1, -1), 0.5, BORDER),
            ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
            ('LEFTPADDING', (0, 0), (-1, -1), 6), ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ]))
        return t

    earn_table = money_table('EARNINGS', earnings, 'Gross Earnings', total_earn)
    ded_table = money_table('DEDUCTIONS', deductions, 'Total Deductions', total_ded)

    # Headers for earn/ded
    def table_with_header(title, inner_table):
        header_data = [[Paragraph(f"<b>{title}</b>", ParagraphStyle('th', parent=styles['Normal'], fontSize=9, textColor=BLACK, leading=11))]]
        header_tbl = Table(header_data, colWidths=[86 * mm])
        header_tbl.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), LIGHT),
            ('BOX', (0, 0), (-1, -1), 0.5, BORDER),
            ('LINEBELOW', (0, 0), (-1, -1), 0.5, BORDER),
            ('TOPPADDING', (0, 0), (-1, -1), 4), ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ]))
        wrapper = Table([[header_tbl], [inner_table]], colWidths=[86 * mm])
        wrapper.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 0), ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
            ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ]))
        return wrapper

    et = table_with_header('EARNINGS', earn_table)
    dt = table_with_header('DEDUCTIONS', ded_table)
    side = Table([[et, dt]], colWidths=[89 * mm, 89 * mm])
    side.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'),
                              ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (0, 0), 5)]))
    elems.append(side)
    elems.append(Spacer(1, 8))

    # Net pay box
    net_words = _inr_words(net)
    net_tbl_data = [
        [Paragraph("<b>NET PAYABLE</b>", ParagraphStyle('npl', parent=styles['Normal'], fontSize=10, textColor=colors.white, leading=14)),
         Paragraph(f"<b>{_inr(net)}</b>", ParagraphStyle('npr', parent=styles['Normal'], fontSize=13, textColor=colors.white, alignment=2, leading=16))],
    ]
    net_tbl = Table(net_tbl_data, colWidths=[120 * mm, 58 * mm])
    net_tbl.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), DARK),
        ('TOPPADDING', (0, 0), (-1, -1), 8), ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 10), ('RIGHTPADDING', (0, 0), (-1, -1), 10),
    ]))
    elems.append(net_tbl)
    elems.append(Spacer(1, 2))
    elems.append(Paragraph(f"<i>Amount in words: {net_words}</i>", h_sub))
    elems.append(Spacer(1, 5))

    # Payment details
    pay_info = f"<b>Status:</b> {(s.status or 'draft').title()}"
    if s.payment_date:
        pay_info += f"  &nbsp;|&nbsp;  <b>Paid on:</b> {s.payment_date.isoformat()}"
    if s.payment_mode:
        pay_info += f"  &nbsp;|&nbsp;  <b>Mode:</b> {s.payment_mode.replace('_', ' ').title()}"
    if s.transaction_id:
        pay_info += f"  &nbsp;|&nbsp;  <b>Txn:</b> {s.transaction_id}"
    elems.append(Paragraph(pay_info, h_sub))
    elems.append(Spacer(1, 12))

    # Signature line
    sig = Table([
        ['', ''],
        ['', ''],
    ], colWidths=[89 * mm, 89 * mm])
    sig.setStyle(TableStyle([
        ('LINEABOVE', (0, 0), (0, 0), 0.5, BORDER),
        ('LINEABOVE', (1, 0), (1, 0), 0.5, BORDER),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 1), (-1, 1), 0),
        ('LEFTPADDING', (0, 0), (-1, -1), 2),
        ('RIGHTPADDING', (0, 0), (-1, -1), 2),
    ]))
    elems.append(sig)

    elems.append(Spacer(1, 8))
    elems.append(HRFlowable(width='100%', thickness=0.5, color=BORDER))
    elems.append(Spacer(1, 3))
    elems.append(Paragraph(
        "This is a computer-generated payslip and does not require a signature.",
        h_footer))

    doc.build(elems)
    buf.seek(0)
    fname = f"payslip_{(emp.employee_code if emp else 'EMP')}_{month_name}_{s.year}.pdf"
    return send_file(buf, mimetype='application/pdf', as_attachment=True, download_name=fname)


@payroll_bp.route('/salary/<sid>/approve', methods=['POST'])
def approve_slip(sid):
    s = SalarySlip.query.filter_by(id=sid, company_id=g.company_id).first()
    if not s:
        return jsonify({'error': 'Not found'}), 404
    s.status = 'approved'
    s.approved_by = request.json.get('approved_by')
    db.session.commit()
    return jsonify({'message': 'Salary approved', 'data': {'id': s.id, 'status': s.status}}), 200
    s = SalarySlip.query.filter_by(id=sid, company_id=g.company_id).first()
    if not s:
        return jsonify({'error': 'Not found'}), 404
    s.status = 'approved'
    s.approved_by = request.json.get('approved_by')
    db.session.commit()
    return jsonify({'message': 'Salary approved', 'data': {'id': s.id, 'status': s.status}}), 200

@payroll_bp.route('/salary/<sid>/pay', methods=['POST'])
def pay_slip(sid):
    s = SalarySlip.query.filter_by(id=sid, company_id=g.company_id).first()
    if not s:
        return jsonify({'error': 'Not found'}), 404
    d = request.json
    s.status = 'paid'
    s.payment_date = date.today()
    s.payment_mode = d.get('payment_mode', 'bank_transfer')
    s.transaction_id = d.get('transaction_id', str(uuid.uuid4()).replace('-', '')[:16])
    s.paid_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'message': 'Salary paid', 'data': {'id': s.id, 'status': s.status}}), 200

@payroll_bp.route('/salary/<sid>', methods=['DELETE'])
def delete_slip(sid):
    s = SalarySlip.query.filter_by(id=sid, company_id=g.company_id).first()
    if not s:
        return jsonify({'error': 'Not found'}), 404
    SalarySlipDetail.query.filter_by(salary_slip_id=s.id).delete()
    db.session.delete(s)
    db.session.commit()
    return jsonify({'message': 'Deleted'}), 200

@payroll_bp.route('/salary/bulk-approve', methods=['POST'])
def bulk_approve():
    ids = request.json.get('ids', [])
    count = 0
    for sid in ids:
        s = SalarySlip.query.filter_by(id=sid, company_id=g.company_id, status='pending').first()
        if s:
            s.status = 'approved'
            count += 1
    db.session.commit()
    return jsonify({'message': f'Approved {count} slips'}), 200

# ─── ARREARS ───

@payroll_bp.route('/arrears', methods=['GET', 'POST'])
def arrears():
    if request.method == 'GET':
        q = Arrear.query.filter_by(company_id=g.company_id)
        eid = request.args.get('employee_id')
        if eid:
            q = q.filter_by(employee_id=eid)
        q = q.order_by(Arrear.created_at.desc())
        return jsonify({'data': [{
            'id': a.id, 'employee_id': a.employee_id,
            'employee_name': Employee.query.get(a.employee_id).full_name if Employee.query.get(a.employee_id) else '',
            'for_month': a.for_month, 'for_year': a.for_year,
            'amount': float(a.amount or 0), 'reason': a.reason,
            'head_name': a.head_name, 'is_addition': a.is_addition,
            'status': a.status,
        } for a in q.all()]}), 200
    d = request.json
    a = Arrear(
        id=str(uuid.uuid4()), company_id=g.company_id,
        employee_id=d['employee_id'], for_month=d.get('for_month', date.today().month),
        for_year=d.get('for_year', date.today().year),
        amount=d['amount'], reason=d.get('reason'),
        head_name=d.get('head_name', 'Salary Correction'),
        is_addition=d.get('is_addition', True), status='pending'
    )
    db.session.add(a)
    db.session.commit()
    return jsonify({'data': {'id': a.id}, 'message': 'Arrear recorded'}), 201

# ─── TAX DECLARATION ───

@payroll_bp.route('/tax/declaration', methods=['GET', 'POST'])
def tax_declaration():
    eid = request.args.get('employee_id', request.json.get('employee_id') if request.method == 'POST' else None)
    fy = request.args.get('financial_year', date.today().strftime('%Y-%Y'))

    if request.method == 'GET':
        q = TaxDeclaration.query.filter_by(company_id=g.company_id)
        if eid:
            q = q.filter_by(employee_id=eid)
        if fy:
            q = q.filter_by(financial_year=fy)
        decls = q.all()
        return jsonify({'data': [{
            'id': d.id, 'employee_id': d.employee_id,
            'employee_name': Employee.query.get(d.employee_id).full_name if Employee.query.get(d.employee_id) else '',
            'financial_year': d.financial_year,
            'section_80c_total': float(d.section_80c_total or 0),
            'section_80d_self': float(d.section_80d_self or 0),
            'section_80g_donations': float(d.section_80g_donations or 0),
            'section_80ccd1b_nps': float(d.section_80ccd1b_nps or 0),
            'house_rent_paid_monthly': float(d.house_rent_paid_monthly or 0),
            'metro_city': d.metro_city,
            'other_income': float(d.other_income or 0),
            'status': d.status,
        } for d in decls]}), 200

    d = request.json
    existing = TaxDeclaration.query.filter_by(
        company_id=g.company_id, employee_id=d['employee_id'],
        financial_year=d.get('financial_year', f"{date.today().year}-{date.today().year + 1}")
    ).first()
    if existing:
        for k, v in d.items():
            if hasattr(existing, k) and k not in ('id', 'company_id', 'employee_id'):
                setattr(existing, k, v)
        db.session.commit()
        return jsonify({'data': {'id': existing.id}, 'message': 'Updated'}), 200

    decl = TaxDeclaration(
        id=str(uuid.uuid4()), company_id=g.company_id, **d
    )
    db.session.add(decl)
    db.session.commit()
    return jsonify({'data': {'id': decl.id}, 'message': 'Declaration submitted'}), 201

@payroll_bp.route('/tax/regime', methods=['GET', 'POST'])
def tax_regime():
    eid = request.args.get('employee_id', request.json.get('employee_id') if request.method == 'POST' else None)
    if request.method == 'GET':
        sel = TaxRegimeSelection.query.filter_by(
            company_id=g.company_id, employee_id=eid
        ).first()
        return jsonify({'data': {
            'regime': sel.regime if sel else 'old',
            'submitted_at': sel.submitted_at.isoformat() if sel else None,
        }}), 200
    d = request.json
    existing = TaxRegimeSelection.query.filter_by(
        company_id=g.company_id, employee_id=d['employee_id']
    ).first()
    if existing:
        existing.regime = d.get('regime', 'old')
    else:
        existing = TaxRegimeSelection(
            id=str(uuid.uuid4()), company_id=g.company_id,
            employee_id=d['employee_id'],
            financial_year=d.get('financial_year', f"{date.today().year}-{date.today().year + 1}"),
            regime=d.get('regime', 'old')
        )
        db.session.add(existing)
    db.session.commit()
    return jsonify({'message': f"Regime set to {existing.regime}"}), 200

# ─── FORM 16 ───

@payroll_bp.route('/form16/generate/<eid>', methods=['POST'])
def generate_form16(eid):
    emp = Employee.query.filter_by(id=eid, company_id=g.company_id).first()
    if not emp:
        return jsonify({'error': 'Not found'}), 404
    d = request.json
    fy = d.get('financial_year', f"{date.today().year if date.today().month >= 4 else date.today().year - 1}-{date.today().year + 1 if date.today().month >= 4 else date.today().year}")
    fy_parts = fy.split('-')
    fy_start = int(fy_parts[0])
    fy_end = int(fy_parts[1])

    slips = SalarySlip.query.filter_by(
        company_id=g.company_id, employee_id=eid
    ).filter(
        SalarySlip.year >= fy_start, SalarySlip.year <= fy_end,
        SalarySlip.month >= 4 if fy_start > 0 else SalarySlip.month >= 1
    ).all()

    if not slips:
        return jsonify({'error': 'No salary slips found for this financial year'}), 400

    total_gross = sum(float(s.gross_earnings or 0) for s in slips)
    total_pf = sum(float(s.pf_employee or 0) for s in slips)
    total_pt = sum(float(s.professional_tax or 0) for s in slips)
    total_tds = sum(float(s.tds or 0) for s in slips)
    total_esi = sum(float(s.esi or 0) for s in slips)

    tax_decl = TaxDeclaration.query.filter_by(
        employee_id=eid, company_id=g.company_id, financial_year=fy
    ).first()

    deductions_80c = float(tax_decl.section_80c_total or 0) if tax_decl else min(total_pf, 150000)
    deductions_80d = (float(tax_decl.section_80d_self or 0) + float(tax_decl.section_80d_parents or 0)) if tax_decl else 0
    deductions_80g = float(tax_decl.section_80g_donations or 0) if tax_decl else 0
    deductions_80e = float(tax_decl.section_80e_education_loan or 0) if tax_decl else 0
    deductions_80ccd = float(tax_decl.section_80ccd1b_nps or 0) if tax_decl else 0
    deductions_80tta = float(tax_decl.section_80tta_savings_interest or 0) if tax_decl else 0
    other_income = float(tax_decl.other_income or 0) if tax_decl else 0

    regime = 'old'
    tax_sel = TaxRegimeSelection.query.filter_by(
        employee_id=eid, company_id=g.company_id
    ).first()
    if tax_sel:
        regime = tax_sel.regime

    tax_result = compute_tax(
        total_gross, deductions_80c, deductions_80d, deductions_80g,
        deductions_80e, deductions_80ccd, deductions_80tta,
        other_income, regime
    )

    existing = Form16.query.filter_by(
        employee_id=eid, company_id=g.company_id, financial_year=fy
    ).first()
    if not existing:
        existing = Form16(
            id=str(uuid.uuid4()), company_id=g.company_id,
            employee_id=eid, financial_year=fy
        )

    existing.pan = emp.pan_no or ''
    existing.tan = Company.query.get(g.company_id).tan or ''
    existing.part_a_gross_salary = total_gross
    existing.part_a_less_allowances = 0
    existing.part_a_net_salary = total_gross
    existing.part_b_total_income = tax_result['total_income']
    existing.part_b_deductions_80c = min(deductions_80c, 150000)
    existing.part_b_deductions_80d = deductions_80d
    existing.part_b_deductions_80g = deductions_80g
    existing.part_b_deductions_80e = deductions_80e
    existing.part_b_deductions_80ccd = deductions_80ccd
    existing.part_b_deductions_80tta = deductions_80tta
    existing.part_b_total_deductions = tax_result['total_deductions']
    existing.part_b_taxable_income = max(tax_result['taxable_income'], 0)
    existing.part_b_tax_payable = tax_result['tax_before_cess']
    existing.part_b_education_cess = tax_result['education_cess']
    existing.part_b_total_tax = tax_result['total_tax']
    existing.part_b_tds_deducted = total_tds
    existing.part_b_refund = max(total_tds - tax_result['total_tax'], 0)
    existing.is_generated = True
    existing.generated_at = datetime.utcnow()

    if not existing.id:
        db.session.add(existing)
    db.session.commit()

    return jsonify({'data': {
        'id': existing.id, 'financial_year': fy,
        'employee_name': emp.full_name, 'pan': existing.pan,
        'part_a_gross_salary': round(total_gross, 2),
        'part_a_net_salary': round(total_gross, 2),
        'part_b_total_income': tax_result['total_income'],
        'part_b_deductions_80c': min(deductions_80c, 150000),
        'part_b_total_deductions': tax_result['total_deductions'],
        'part_b_taxable_income': tax_result['taxable_income'],
        'part_b_total_tax': tax_result['total_tax'],
        'part_b_tds_deducted': total_tds,
        'part_b_refund': max(total_tds - tax_result['total_tax'], 0),
        'is_generated': True,
    }, 'message': 'Form 16 generated'}), 201

@payroll_bp.route('/form16', methods=['GET'])
def list_form16():
    fy = request.args.get('financial_year')
    eid = request.args.get('employee_id')
    q = Form16.query.filter_by(company_id=g.company_id)
    if fy:
        q = q.filter_by(financial_year=fy)
    if eid:
        q = q.filter_by(employee_id=eid)
    return jsonify({'data': [{
        'id': f.id, 'employee_id': f.employee_id,
        'employee_name': Employee.query.get(f.employee_id).full_name if Employee.query.get(f.employee_id) else '',
        'financial_year': f.financial_year,
        'gross_salary': float(f.part_a_gross_salary or 0),
        'total_tax': float(f.part_b_total_tax or 0),
        'tds_deducted': float(f.part_b_tds_deducted or 0),
        'is_generated': f.is_generated,
        'generated_at': f.generated_at.isoformat() if f.generated_at else None,
    } for f in q.order_by(Form16.generated_at.desc()).all()]}), 200

# ─── FULL & FINAL SETTLEMENT ───

@payroll_bp.route('/full-final', methods=['GET', 'POST'])
def full_final():
    if request.method == 'GET':
        eid = request.args.get('employee_id')
        q = FullFinalSettlement.query.filter_by(company_id=g.company_id)
        if eid:
            q = q.filter_by(employee_id=eid)
        return jsonify({'data': [{
            'id': f.id, 'employee_id': f.employee_id,
            'employee_name': Employee.query.get(f.employee_id).full_name if Employee.query.get(f.employee_id) else '',
            'last_working_day': f.last_working_day.isoformat() if f.last_working_day else None,
            'notice_pay_amount': float(f.notice_pay_amount or 0),
            'leave_encashment_amount': float(f.leave_encashment_amount or 0),
            'gratuity_amount': float(f.gratuity_amount or 0),
            'salary_payable': float(f.salary_payable or 0),
            'net_payable': float(f.net_payable or 0),
            'status': f.status,
        } for f in q.all()]}), 200
    d = request.json
    emp = Employee.query.filter_by(id=d['employee_id'], company_id=g.company_id).first()
    if not emp:
        return jsonify({'error': 'Employee not found'}), 404

    employees = EmployeeSalary.query.filter_by(employee_id=emp.id).all()
    monthly_gross = sum(float(s.amount or 0) for s in employees)

    service_years = emp.service_years or 0
    gratuity_amount = round(monthly_gross * 15 / 26 * service_years, 2) if service_years >= 5 else 0

    leave_balance = 0
    total_leaves_allowed = 18
    leaves_taken = db.session.query(db.func.sum(LeaveApplication.total_days)).filter(
        LeaveApplication.employee_id == emp.id,
        LeaveApplication.status == 'approved',
        db.extract('year', LeaveApplication.from_date) == date.today().year
    ).scalar() or 0
    leave_balance = max(total_leaves_allowed - leaves_taken, 0)
    per_day_rate = monthly_gross / 30
    leave_encashment = round(leave_balance * per_day_rate, 2)

    loans = EmployeeLoan.query.filter_by(employee_id=emp.id, status='active').all()
    loan_outstanding = sum(float(l.amount or 0) - (float(l.emi_amount or 0) * (l.paid_emis or 0)) for l in loans)

    notice_pay = round(monthly_gross * 2, 2)  # 2 months notice
    salary_payable = round(per_day_rate * leave_balance, 2)

    net = gratuity_amount + leave_encashment + salary_payable - notice_pay - loan_outstanding

    settlement = FullFinalSettlement(
        id=str(uuid.uuid4()), company_id=g.company_id,
        employee_id=d['employee_id'], exit_id=d.get('exit_id'),
        last_working_day=datetime.strptime(d['last_working_day'], '%Y-%m-%d').date() if d.get('last_working_day') else date.today(),
        settlement_date=date.today(),
        notice_period_days=d.get('notice_period_days', 60),
        notice_pay_amount=notice_pay, leave_balance=leave_balance,
        leave_encashment_amount=leave_encashment,
        gratuity_amount=gratuity_amount, salary_payable=salary_payable,
        pf_self_contribution=0, pf_employer_contribution=0,
        loan_outstanding=loan_outstanding,
        net_payable=max(net, 0), status='draft'
    )
    db.session.add(settlement)
    db.session.commit()

    return jsonify({'data': {
        'id': settlement.id,
        'employee_name': emp.full_name,
        'monthly_gross': monthly_gross, 'service_years': service_years,
        'gratuity_amount': gratuity_amount,
        'leave_balance': leave_balance, 'leave_encashment': leave_encashment,
        'notice_pay': notice_pay, 'loan_outstanding': loan_outstanding,
        'salary_payable': salary_payable, 'net_payable': max(net, 0),
        'status': 'draft',
    }, 'message': 'Settlement computed'}), 201

@payroll_bp.route('/full-final/<fid>/approve', methods=['POST'])
def approve_settlement(fid):
    f = FullFinalSettlement.query.filter_by(id=fid, company_id=g.company_id).first()
    if not f:
        return jsonify({'error': 'Not found'}), 404
    f.status = 'approved'
    f.settled_by = request.json.get('settled_by')
    f.settled_at = datetime.utcnow()
    db.session.commit()
    emp = Employee.query.get(f.employee_id)
    if emp:
        emp.status = 'resigned'
    db.session.commit()
    return jsonify({'message': 'Settlement approved'}), 200

# ─── LOANS ───

@payroll_bp.route('/loans', methods=['GET', 'POST'])
def loans():
    if request.method == 'GET':
        q = EmployeeLoan.query.filter_by(company_id=g.company_id)
        eid = request.args.get('employee_id')
        if eid:
            q = q.filter_by(employee_id=eid)
        return jsonify({'data': [{
            'id': l.id, 'employee_id': l.employee_id,
            'employee_name': Employee.query.get(l.employee_id).full_name if Employee.query.get(l.employee_id) else '',
            'loan_type': l.loan_type, 'amount': float(l.amount or 0),
            'emi_amount': float(l.emi_amount or 0), 'emi': float(l.emi_amount or 0),
            'total_emis': l.total_emis, 'total_months': l.total_emis, 'paid_emis': l.paid_emis or 0,
            'remaining': float((l.amount or 0) - (l.emi_amount or 0) * (l.paid_emis or 0)),
            'interest_rate': float(l.interest_rate or 0),
            'purpose': l.purpose, 'reason': l.purpose, 'status': l.status,
        } for l in q.order_by(EmployeeLoan.created_at.desc()).all()]}), 200
    d = request.json
    ln = EmployeeLoan(
        id=str(uuid.uuid4()), company_id=g.company_id,
        employee_id=d['employee_id'], loan_type=d.get('loan_type', 'personal'),
        amount=d['amount'], emi_amount=d.get('emi_amount', d.get('emi', 0)),
        total_emis=d.get('total_emis', d.get('total_months', 12)), paid_emis=0,
        interest_rate=d.get('interest_rate', 0), purpose=d.get('purpose') or d.get('reason'),
        status='active', sanctioned_by=d.get('sanctioned_by'),
        sanctioned_date=date.today()
    )
    db.session.add(ln)
    db.session.commit()
    return jsonify({'data': {
        'id': ln.id, 'employee_id': ln.employee_id,
        'employee_name': Employee.query.get(ln.employee_id).full_name if Employee.query.get(ln.employee_id) else '',
        'loan_type': ln.loan_type, 'amount': float(ln.amount or 0),
        'emi': float(ln.emi_amount or 0), 'emi_amount': float(ln.emi_amount or 0),
        'total_months': ln.total_emis, 'total_emis': ln.total_emis,
        'interest_rate': float(ln.interest_rate or 0), 'status': ln.status,
    }, 'message': 'Loan created'}), 201

@payroll_bp.route('/loans/<lid>/pay', methods=['POST'])
def pay_loan_emi(lid):
    ln = EmployeeLoan.query.filter_by(id=lid, company_id=g.company_id).first()
    if not ln:
        return jsonify({'error': 'Not found'}), 404
    ln.paid_emis = (ln.paid_emis or 0) + 1
    if ln.paid_emis >= ln.total_emis:
        ln.status = 'closed'
    db.session.commit()
    return jsonify({'message': f'EMI {ln.paid_emis}/{ln.total_emis} paid'}), 200

# ─── BONUSES ───

@payroll_bp.route('/bonuses', methods=['GET', 'POST'])
def bonuses():
    if request.method == 'GET':
        q = Bonus.query.filter_by(company_id=g.company_id)
        eid = request.args.get('employee_id')
        if eid:
            q = q.filter_by(employee_id=eid)
        return jsonify({'data': [{
            'id': b.id, 'employee_id': b.employee_id,
            'employee_name': Employee.query.get(b.employee_id).full_name if Employee.query.get(b.employee_id) else '',
            'bonus_type': b.bonus_type, 'amount': float(b.amount or 0),
            'month': b.month, 'year': b.year, 'paid': b.paid,
            'description': b.description,
        } for b in q.order_by(Bonus.created_at.desc()).all()]}), 200
    d = request.json
    raw_month = d.get('month', date.today().month)
    raw_year = date.today().year
    # UI sends a YYYY-MM string from <input type="month">
    if isinstance(raw_month, str) and '-' in raw_month:
        try:
            parts = raw_month.split('-')
            raw_year = int(parts[0]); raw_month = int(parts[1])
        except (ValueError, IndexError):
            raw_month = date.today().month
    else:
        try:
            raw_month = int(raw_month)
        except (ValueError, TypeError):
            raw_month = date.today().month
    b = Bonus(
        id=str(uuid.uuid4()), company_id=g.company_id,
        employee_id=d['employee_id'], bonus_type=d.get('bonus_type', 'performance'),
        amount=d['amount'], month=raw_month,
        year=d.get('year', raw_year), description=d.get('description')
    )
    db.session.add(b)
    db.session.commit()
    return jsonify({'data': {
        'id': b.id, 'employee_id': b.employee_id,
        'employee_name': Employee.query.get(b.employee_id).full_name if Employee.query.get(b.employee_id) else '',
        'bonus_type': b.bonus_type, 'amount': float(b.amount or 0),
        'month': b.month, 'year': b.year, 'paid': b.paid,
    }, 'message': 'Bonus added'}), 201

# ─── GRATUITY ───

@payroll_bp.route('/gratuity/<eid>', methods=['GET'])
def gratuity(eid):
    emp = Employee.query.filter_by(id=eid, company_id=g.company_id).first()
    if not emp:
        return jsonify({'error': 'Not found'}), 404
    service_years = emp.service_years or 0
    salary = EmployeeSalary.query.filter_by(employee_id=eid).all()
    monthly_basic = sum(float(s.amount or 0) for s in salary if PayrollHead.query.get(s.payroll_head_id) and PayrollHead.query.get(s.payroll_head_id).code == 'BASIC')
    gratuity_amount = round(monthly_basic * 15 / 26 * service_years, 2) if service_years >= 5 else 0

    return jsonify({'data': {
        'employee_name': emp.full_name, 'service_years': service_years,
        'last_basic': monthly_basic, 'gratuity_amount': gratuity_amount,
        'eligible': service_years >= 5,
    }}), 200

# ─── PAYROLL REPORTS ───

@payroll_bp.route('/reports/summary', methods=['GET'])
def payroll_summary():
    m = int(request.args.get('month', date.today().month))
    y = int(request.args.get('year', date.today().year))

    slips = SalarySlip.query.filter_by(company_id=g.company_id, month=m, year=y).all()

    total_gross = sum(float(s.gross_earnings or 0) for s in slips)
    total_ded = sum(float(s.total_deductions or 0) for s in slips)
    total_net = sum(float(s.net_salary or 0) for s in slips)
    total_pf = sum(float(s.pf_employee or 0) for s in slips)
    total_pf_er = sum(float(s.pf_employer or 0) for s in slips)
    total_tds = sum(float(s.tds or 0) for s in slips)
    total_pt = sum(float(s.professional_tax or 0) for s in slips)
    total_esi = sum(float(s.esi or 0) for s in slips)
    total_bonus = sum(float(s.bonus or 0) for s in slips)

    employees_count = Employee.query.filter_by(company_id=g.company_id, status='active').count()

    return jsonify({'data': {
        'month': m, 'year': y,
        'total_employees': employees_count,
        'slips_generated': len(slips),
        'total_gross': round(total_gross, 2),
        'total_deductions': round(total_ded, 2),
        'total_net_payable': round(total_net, 2),
        'total_pf_employee': round(total_pf, 2),
        'total_pf_employer': round(total_pf_er, 2),
        'total_tds': round(total_tds, 2),
        'total_professional_tax': round(total_pt, 2),
        'total_esi': round(total_esi, 2),
        'total_bonus': round(total_bonus, 2),
        'month_name': MONTHS[m] if 1 <= m <= 12 else str(m),
    }}), 200

@payroll_bp.route('/reports/yearly', methods=['GET'])
def yearly_report():
    y = int(request.args.get('year', date.today().year))
    monthly_data = []
    for m in range(1, 13):
        slips = SalarySlip.query.filter_by(company_id=g.company_id, month=m, year=y).all()
        if not slips:
            continue
        monthly_data.append({
            'month': m, 'month_name': MONTHS[m],
            'employee_count': len(slips),
            'gross': round(sum(float(s.gross_earnings or 0) for s in slips), 2),
            'net': round(sum(float(s.net_salary or 0) for s in slips), 2),
            'tds': round(sum(float(s.tds or 0) for s in slips), 2),
            'pf': round(sum(float(s.pf_employee or 0) for s in slips), 2),
        })
    return jsonify({'data': monthly_data, 'year': y}), 200
