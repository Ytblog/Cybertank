from flask import Flask, render_template, request, redirect, url_for, flash, session, send_from_directory, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'cybertank-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cybertank.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join('static', 'uploads', 'ppts')
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max

ALLOWED_EXTENSIONS = {'ppt', 'pptx', 'pdf'}
ADMIN_PASSWORD = 'cybertank@admin2024'

db = SQLAlchemy(app)

# ─── Models ───────────────────────────────────────────────────────────────────

class Registration(db.Model):
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    email       = db.Column(db.String(120), nullable=False)
    phone       = db.Column(db.String(15),  nullable=False)
    college     = db.Column(db.String(200), nullable=False)
    department  = db.Column(db.String(100), nullable=False)
    year        = db.Column(db.String(20),  nullable=False)
    team_type   = db.Column(db.String(20),  nullable=False)   # solo / duo / team
    team_name   = db.Column(db.String(100), nullable=True)
    member2     = db.Column(db.String(100), nullable=True)
    member3     = db.Column(db.String(100), nullable=True)
    member4     = db.Column(db.String(100), nullable=True)
    idea_title  = db.Column(db.String(200), nullable=False)
    idea_desc   = db.Column(db.Text,        nullable=False)
    payment_ref = db.Column(db.String(100), nullable=True)
    created_at  = db.Column(db.DateTime,    default=datetime.utcnow)
    status      = db.Column(db.String(20),  default='pending')  # pending/confirmed/rejected

class PPTSubmission(db.Model):
    id           = db.Column(db.Integer, primary_key=True)
    team_name    = db.Column(db.String(100), nullable=False)
    presenter    = db.Column(db.String(100), nullable=False)
    email        = db.Column(db.String(120), nullable=False)
    phone        = db.Column(db.String(15),  nullable=False)
    title        = db.Column(db.String(200), nullable=False)
    description  = db.Column(db.Text,        nullable=True)
    filename     = db.Column(db.String(300), nullable=False)
    original_name= db.Column(db.String(300), nullable=False)
    uploaded_at  = db.Column(db.DateTime,    default=datetime.utcnow)
    reviewed     = db.Column(db.Boolean,     default=False)
    notes        = db.Column(db.Text,        nullable=True)

with app.app_context():
    db.create_all()

# ─── Helpers ──────────────────────────────────────────────────────────────────

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin'):
            flash('Admin access required.', 'error')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated

ENTRY_FEES = {'solo': 149, 'duo': 249, 'team': 399}

# ─── Public Routes ─────────────────────────────────────────────────────────────

@app.route('/')
def index():
    total_reg = Registration.query.count()
    return render_template('index.html', total_reg=total_reg)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        team_type = request.form.get('team_type', 'solo')
        reg = Registration(
            name        = request.form['name'],
            email       = request.form['email'],
            phone       = request.form['phone'],
            college     = request.form['college'],
            department  = request.form['department'],
            year        = request.form['year'],
            team_type   = team_type,
            team_name   = request.form.get('team_name', ''),
            member2     = request.form.get('member2', ''),
            member3     = request.form.get('member3', ''),
            member4     = request.form.get('member4', ''),
            idea_title  = request.form['idea_title'],
            idea_desc   = request.form['idea_desc'],
            payment_ref = request.form.get('payment_ref', ''),
        )
        db.session.add(reg)
        db.session.commit()
        flash('Registration successful! We will confirm your slot shortly.', 'success')
        return redirect(url_for('register_success', reg_id=reg.id))
    return render_template('register.html', fees=ENTRY_FEES)

@app.route('/register/success/<int:reg_id>')
def register_success(reg_id):
    reg = Registration.query.get_or_404(reg_id)
    return render_template('register_success.html', reg=reg, fees=ENTRY_FEES)

@app.route('/submit-ppt', methods=['GET', 'POST'])
def submit_ppt():
    if request.method == 'POST':
        if 'ppt_file' not in request.files:
            flash('No file selected.', 'error')
            return redirect(request.url)
        file = request.files['ppt_file']
        if file.filename == '':
            flash('No file selected.', 'error')
            return redirect(request.url)
        if not allowed_file(file.filename):
            flash('Only .ppt, .pptx and .pdf files are allowed.', 'error')
            return redirect(request.url)

        original_name = file.filename
        safe = secure_filename(file.filename)
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S_')
        filename = timestamp + safe

        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

        sub = PPTSubmission(
            team_name    = request.form['team_name'],
            presenter    = request.form['presenter'],
            email        = request.form['email'],
            phone        = request.form['phone'],
            title        = request.form['title'],
            description  = request.form.get('description', ''),
            filename     = filename,
            original_name= original_name,
        )
        db.session.add(sub)
        db.session.commit()
        flash('PPT submitted successfully! The panel will review it before the event.', 'success')
        return redirect(url_for('ppt_success'))
    return render_template('submit_ppt.html')

@app.route('/submit-ppt/success')
def ppt_success():
    return render_template('ppt_success.html')

@app.route('/download-ppt/<int:ppt_id>')
@admin_required
def download_ppt(ppt_id):
    ppt = PPTSubmission.query.get_or_404(ppt_id)
    return send_from_directory(app.config['UPLOAD_FOLDER'], ppt.filename,
                               as_attachment=True, download_name=ppt.original_name)

# ─── Admin Routes ──────────────────────────────────────────────────────────────

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if request.form.get('password') == ADMIN_PASSWORD:
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        flash('Incorrect password.', 'error')
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect(url_for('index'))

@app.route('/admin')
@admin_required
def admin_dashboard():
    total   = Registration.query.count()
    pending = Registration.query.filter_by(status='pending').count()
    confirmed = Registration.query.filter_by(status='confirmed').count()
    ppts    = PPTSubmission.query.count()
    recent  = Registration.query.order_by(Registration.created_at.desc()).limit(5).all()
    return render_template('admin_dashboard.html',
        total=total, pending=pending, confirmed=confirmed,
        ppts=ppts, recent=recent, fees=ENTRY_FEES)

@app.route('/admin/registrations')
@admin_required
def admin_registrations():
    status = request.args.get('status', 'all')
    if status == 'all':
        regs = Registration.query.order_by(Registration.created_at.desc()).all()
    else:
        regs = Registration.query.filter_by(status=status).order_by(Registration.created_at.desc()).all()
    return render_template('admin_registrations.html', regs=regs, status=status, fees=ENTRY_FEES)

@app.route('/admin/registration/<int:reg_id>/status', methods=['POST'])
@admin_required
def update_reg_status(reg_id):
    reg = Registration.query.get_or_404(reg_id)
    reg.status = request.form.get('status', 'pending')
    db.session.commit()
    flash(f'Registration #{reg_id} status updated to {reg.status}.', 'success')
    return redirect(url_for('admin_registrations'))

@app.route('/admin/registration/<int:reg_id>/delete', methods=['POST'])
@admin_required
def delete_registration(reg_id):
    reg = Registration.query.get_or_404(reg_id)
    db.session.delete(reg)
    db.session.commit()
    flash('Registration deleted.', 'success')
    return redirect(url_for('admin_registrations'))

@app.route('/admin/ppts')
@admin_required
def admin_ppts():
    ppts = PPTSubmission.query.order_by(PPTSubmission.uploaded_at.desc()).all()
    return render_template('admin_ppts.html', ppts=ppts)

@app.route('/admin/ppt/<int:ppt_id>/review', methods=['POST'])
@admin_required
def review_ppt(ppt_id):
    ppt = PPTSubmission.query.get_or_404(ppt_id)
    ppt.reviewed = not ppt.reviewed
    ppt.notes = request.form.get('notes', ppt.notes)
    db.session.commit()
    flash('PPT review status updated.', 'success')
    return redirect(url_for('admin_ppts'))

@app.route('/admin/ppt/<int:ppt_id>/delete', methods=['POST'])
@admin_required
def delete_ppt(ppt_id):
    ppt = PPTSubmission.query.get_or_404(ppt_id)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], ppt.filename)
    if os.path.exists(filepath):
        os.remove(filepath)
    db.session.delete(ppt)
    db.session.commit()
    flash('PPT deleted.', 'success')
    return redirect(url_for('admin_ppts'))

@app.route('/admin/stats')
@admin_required
def admin_stats():
    solo_count = Registration.query.filter_by(team_type='solo').count()
    duo_count  = Registration.query.filter_by(team_type='duo').count()
    team_count = Registration.query.filter_by(team_type='team').count()
    revenue    = (solo_count * 149) + (duo_count * 249) + (team_count * 399)
    return jsonify(solo=solo_count, duo=duo_count, team=team_count, revenue=revenue,
                   total=solo_count+duo_count+team_count)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
