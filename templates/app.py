# Copyright 2024 <Votre nom et code permanent>
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from flask import Flask, render_template, request, redirect, url_for # type: ignore
import sqlite3
import random
import os
app = Flask(__name__)



BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'animaux.db')


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# Page d'accueil : 5 animaux au hasard
@app.route('/')
def accueil():
    db = get_db()
    animaux = db.execute("SELECT * FROM animaux ORDER BY RANDOM() LIMIT 5").fetchall()
    return render_template('accueil.html', animaux=animaux)

# Page d'un animal
@app.route('/animal/<int:animal_id>')
def animal(animal_id):
    db = get_db()
    animal = db.execute("SELECT * FROM animaux WHERE id = ?", (animal_id,)).fetchone()
    if animal is None:
        return "Animal introuvable", 404
    return render_template('animal.html', animal=animal)

# Moteur de recherche
@app.route('/templates/recherche.html')
def recherche():
    query = request.args.get('q', '').strip()
    resultats = []

    if query:
        db = get_db()
        like = f"%{query}%"
        resultats = db.execute("""
            SELECT * FROM animaux
            WHERE nom LIKE ? OR espece LIKE ? OR description LIKE ?
        """, (like, like, like)).fetchall()

    return render_template('recherche.html', resultats=resultats, query=query)

# Lancer
if __name__ == '__main__':
    app.run(debug=True)
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA encoding = 'UTF-8'")  # s'assurer UTF-8
    return g.db

@app.teardown_appcontext
def close_db(error):
    db = g.pop('db', None)
    if db is not None:
        db.close()

@app.route('', methods=['GET', 'POST'])
def ajouter():
    if request.method == 'POST':
        # Extraction des données formulaire
        nom = request.form['nom'].strip()
        espece = request.form['espece'].strip()
        race = request.form['race'].strip()
        age = int(request.form['age'])
        description = request.form['description'].strip()
        courriel = request.form['courriel'].strip()
        adresse = request.form['adresse'].strip()
        ville = request.form['ville'].strip()
        cp = request.form['cp'].strip()

        db = get_db()
        cursor = db.cursor()

        # Insertion dans la table animaux (id auto-incrémenté par SQLite)
        cursor.execute("""
            INSERT INTO animaux (nom, espece, race, age, description, courriel, adresse, ville, cp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (nom, espece, race, age, description, courriel, adresse, ville, cp))

        db.commit()

        nouvel_id = cursor.lastrowid  # récupère l'id généré automatiquement

        # Redirection vers la page de l'animal créé
        return redirect(url_for('animal', id=nouvel_id))

    # GET : affiche formulaire
    return render_template('form.html')