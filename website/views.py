from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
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
    return redirect(url_for('views.home'))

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
    
    return render_template("profile.html", user=current_user)
