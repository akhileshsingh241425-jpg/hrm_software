from flask import Flask, g, request
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object('app.config.Config')
    CORS(app)
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    from app.api.auth import auth_bp
    from app.api.employee import emp_bp
    from app.api.department import dept_bp
    from app.api.leave import leave_bp
    from app.api.attendance import att_bp
    from app.api.payroll import payroll_bp
    from app.api.recruitment import recruit_bp
    from app.api.performance import perf_bp
    from app.api.expense import expense_bp
    from app.api.travel import travel_bp
    from app.api.asset import asset_bp
    from app.api.discipline import discipline_bp
    from app.api.exit_hrm import exit_bp
    from app.api.reports import report_bp
    from app.api.ai import ai_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(emp_bp, url_prefix='/api/employees')
    app.register_blueprint(dept_bp, url_prefix='/api/departments')
    app.register_blueprint(leave_bp, url_prefix='/api/leave')
    app.register_blueprint(att_bp, url_prefix='/api/attendance')
    app.register_blueprint(payroll_bp, url_prefix='/api/payroll')
    app.register_blueprint(recruit_bp, url_prefix='/api/recruitment')
    app.register_blueprint(perf_bp, url_prefix='/api/performance')
    app.register_blueprint(expense_bp, url_prefix='/api/expenses')
    app.register_blueprint(travel_bp, url_prefix='/api/travel')
    app.register_blueprint(asset_bp, url_prefix='/api/assets')
    app.register_blueprint(discipline_bp, url_prefix='/api/discipline')
    app.register_blueprint(exit_bp, url_prefix='/api/exit')
    app.register_blueprint(report_bp, url_prefix='/api/reports')
    app.register_blueprint(ai_bp, url_prefix='/api/ai')

    @app.before_request
    def set_company():
        from app.models import Company
        cid = request.headers.get('X-Company-Id', '')
        if cid:
            co = Company.query.filter((Company.id==cid)|(Company.code==cid)).first()
            g.company_id = co.id if co else cid
        else:
            co = Company.query.first()
            g.company_id = co.id if co else ''

    @app.route('/api/health')
    def health():
        return {'status': 'ok', 'service': 'hrm-software'}

    return app
