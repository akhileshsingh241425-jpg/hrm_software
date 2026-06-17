from flask import Blueprint, request, jsonify, g
from app import db
from app.models import AssetCategory, Asset, AssetAllocation, Employee
import uuid
from datetime import datetime

asset_bp = Blueprint('assets', __name__)

@asset_bp.route('/categories', methods=['GET', 'POST'])
def categories():
    if request.method == 'GET':
        return jsonify({'data': [{
            'id': c.id, 'name': c.name
        } for c in AssetCategory.query.filter_by(company_id=g.company_id).all()]}), 200
    d = request.json
    c = AssetCategory(
        id=str(uuid.uuid4()), company_id=g.company_id, name=d['name']
    )
    db.session.add(c)
    db.session.commit()
    return jsonify({'data': {'id': c.id}, 'message': 'Created'}), 201

@asset_bp.route('', methods=['GET', 'POST'])
def assets():
    if request.method == 'GET':
        q = Asset.query.filter_by(company_id=g.company_id)
        s = request.args.get('status')
        c = request.args.get('category_id')
        if s:
            q = q.filter_by(status=s)
        if c:
            q = q.filter_by(category_id=c)
        return jsonify({'data': [{
            'id': a.id, 'asset_code': a.asset_code, 'name': a.name,
            'brand': a.brand, 'model': a.model, 'serial_no': a.serial_no,
            'purchase_date': a.purchase_date.isoformat() if a.purchase_date else None,
            'purchase_cost': float(a.purchase_cost or 0), 'status': a.status
        } for a in q.all()]}), 200
    d = request.json
    a = Asset(
        id=str(uuid.uuid4()), company_id=g.company_id, category_id=d.get('category_id'),
        asset_code=d.get('asset_code'), name=d['name'], brand=d.get('brand'),
        model=d.get('model'), serial_no=d.get('serial_no'),
        purchase_date=datetime.strptime(d['purchase_date'], '%Y-%m-%d').date() if d.get('purchase_date') else None,
        purchase_cost=d.get('purchase_cost'),
        warranty_expiry=datetime.strptime(d['warranty_expiry'], '%Y-%m-%d').date() if d.get('warranty_expiry') else None
    )
    db.session.add(a)
    db.session.commit()
    return jsonify({'data': {'id': a.id}, 'message': 'Asset added'}), 201

@asset_bp.route('/allocate', methods=['POST'])
def allocate():
    d = request.json
    a = AssetAllocation(
        id=str(uuid.uuid4()), asset_id=d['asset_id'], employee_id=d['employee_id'],
        allocated_date=datetime.strptime(d['allocated_date'], '%Y-%m-%d').date() if d.get('allocated_date') else None,
        condition_at_allocation=d.get('condition')
    )
    asset = Asset.query.get(d['asset_id'])
    if asset:
        asset.status = 'allocated'
    db.session.add(a)
    db.session.commit()
    return jsonify({'message': 'Asset allocated'}), 201

@asset_bp.route('/allocate/<aid>/return', methods=['POST'])
def return_asset(aid):
    a = AssetAllocation.query.get(aid)
    if not a:
        return jsonify({'error': 'Not found'}), 404
    a.is_returned = True
    a.return_date = datetime.utcnow().date()
    asset = Asset.query.get(a.asset_id)
    if asset:
        asset.status = 'available'
    db.session.commit()
    return jsonify({'message': 'Asset returned'}), 200
