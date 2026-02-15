from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash
from . import db
from .models import Note, User

views = Blueprint('views', __name__)

@views.route('/', methods=['GET', 'POST'])
@login_required
def home():
    if request.method == 'POST':
        note = request.form.get('note')
        if len(note) < 1:
            flash('Note is too short!', category='error')
        else:
            new_note = Note(data=note, user_id=current_user.id)
            db.session.add(new_note)
            db.session.commit()
            flash('Note added!', category='success')
    
    return render_template("home.html", user=current_user, notes=current_user.notes)

@views.route('/delete-note/<int:id>', methods=['POST'])
@login_required
def delete_note(id):
    note = Note.query.get_or_404(id)
    if note.user_id == current_user.id:
        db.session.delete(note)
        db.session.commit()
        flash('Note deleted!', category='success')
    else:
        flash('You do not have permission to delete this note!', category='error')
    return redirect(request.referrer or url_for('views.home'))

@views.route('/update-note/<int:id>', methods=['GET', 'POST'])
@login_required
def update_note(id):
    note = Note.query.get_or_404(id)
    if note.user_id != current_user.id:
        flash('You do not have permission to edit this note!', category='error')
        return redirect(url_for('views.home'))
    
    if request.method == 'POST':
        note.data = request.form.get('note')
        db.session.commit()
        flash('Note updated!', category='success')
        return redirect(url_for('views.home'))
    
    return render_template("update_note.html", user=current_user, note=note)

@views.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        
        user = User.query.filter_by(email=email).first()
        if user and user.id != current_user.id:
            flash('Email already exists.', category='error')
        else:
            current_user.username = username
            current_user.email = email
            db.session.commit()
            flash('Profile updated!', category='success')
    return redirect(url_for('views.profile'))

@views.route('/delete-account', methods=['POST'])
@login_required
def delete_account():
    user_id = current_user.id
    logout_user()
    user = User.query.get(user_id)
    db.session.delete(user)
    db.session.commit()
    flash('Account deleted successfully.', category='success')
    return redirect(url_for('auth.login'))

@views.route('/search')
@login_required
def search():
    query = request.args.get('q', '')
    if query:
        notes = Note.query.filter(Note.data.contains(query), Note.user_id == current_user.id).all()
    else:
        notes = current_user.notes
    return render_template("search.html", user=current_user, notes=notes, query=query)
    
    return render_template("profile.html", user=current_user)

@views.route('/change-password', methods=['POST'])
@login_required
def change_password():
    from werkzeug.security import generate_password_hash
    current_password = request.form.get('current_password')
    new_password = request.form.get('new_password')
    confirm_password = request.form.get('confirm_password')
    
    if not check_password_hash(current_user.password, current_password):
        flash('Current password is incorrect.', category='error')
    elif len(new_password) < 6:
        flash('New password must be at least 6 characters.', category='error')
    elif new_password != confirm_password:
        flash('Passwords do not match.', category='error')
    else:
        current_user.password = generate_password_hash(new_password, method='pbkdf2:sha256')
        db.session.commit()
        flash('Password changed successfully!', category='success')
    
    return redirect(url_for('views.profile'))
