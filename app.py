from flask import Flask, render_template, request, redirect, url_for, flash, send_file
import mysql.connector

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from io import BytesIO

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key")

import os

db = mysql.connector.connect(
    host=os.getenv("MYSQLHOST", "localhost"),
    port=int(os.getenv("MYSQLPORT", 3306)),
    user=os.getenv("MYSQLUSER", "root"),
    password=os.getenv("MYSQLPASSWORD", ""),
    database=os.getenv("MYSQLDATABASE", "application")
)

cursor = db.cursor(dictionary=True)

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        mot_de_passe = request.form["password"]

        sql = """
        SELECT *
        FROM utilisateurs
        WHERE email=%s AND mot_de_passe=%s
        """
        if not db.is_connected():

            db.reconnect()
        cursor.execute(sql, (email, mot_de_passe))

        utilisateur = cursor.fetchone()

        if utilisateur:

            flash("Vous êtes connecté avec succès.", "success")

            return redirect(url_for("dashboard"))

        else:

            flash("Email ou mot de passe incorrect.", "error")

    return render_template("login.html")

@app.route("/motpasseoublier", methods=["GET", "POST"])
def motpasseoublier():

    if request.method == "POST":

        email = request.form["email"]

        print(email)

        flash("Votre demande a été envoyée.", "success")

        return redirect(url_for("login"))

    return render_template("motpasseoublier.html")

@app.route("/dashboard")
def dashboard():

    # Utilisateurs
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM utilisateurs
    """)

    nb_utilisateurs = cursor.fetchone()["total"]


    # Risques
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM risque
    """)

    nb_risques = cursor.fetchone()["total"]


    # Incidents
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM incident
    """)

    nb_incidents = cursor.fetchone()["total"]


    # Plans d'action
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM plan_action
    """)

    nb_plans = cursor.fetchone()["total"]


    # ==========================================
    # RISQUES PAR CATÉGORIE
    # ==========================================

    cursor.execute("""
        SELECT categorie, COUNT(*) AS nombre
        FROM risque
        GROUP BY categorie
    """)

    resultats_categories = cursor.fetchall()

    categories = []

    nombres_categories = []

    for ligne in resultats_categories:

        categories.append(ligne["categorie"])

        nombres_categories.append(ligne["nombre"])


    # ==========================================
    # RISQUES PAR STATUT
    # ==========================================

    cursor.execute("""
        SELECT statut, COUNT(*) AS nombre
        FROM risque
        GROUP BY statut
    """)

    resultats_statuts = cursor.fetchall()

    statuts = []

    nombres_statuts = []

    for ligne in resultats_statuts:

        statuts.append(ligne["statut"])

        nombres_statuts.append(ligne["nombre"])


    # ==========================================
    # ENVOYER TOUT AU HTML
    # ==========================================

    return render_template(

        "dashboard.html",

        nb_utilisateurs=nb_utilisateurs,

        nb_risques=nb_risques,

        nb_incidents=nb_incidents,

        nb_plans=nb_plans,

        categories=categories,

        nombres_categories=nombres_categories,

        statuts=statuts,

        nombres_statuts=nombres_statuts

    )

@app.route("/utilisateurs")
def utilisateurs():

    recherche = request.args.get("recherche", "")

    if recherche:

        sql = """
        SELECT * FROM utilisateurs
        WHERE nom LIKE %s
        OR prenom LIKE %s
        OR email LIKE %s
        """

        valeur = "%" + recherche + "%"

        cursor.execute(sql, (valeur, valeur, valeur))

    else:

        cursor.execute("SELECT * FROM utilisateurs")

    utilisateurs = cursor.fetchall()

    return render_template(
        "utilisateurs.html",
        utilisateurs=utilisateurs,
        recherche=recherche
    )

@app.route("/ajouter_utilisateur", methods=["GET","POST"])
def ajouter_utilisateur():

    if request.method == "POST":

        sql = """
        INSERT INTO utilisateurs
        (nom, prenom, email, telephone,
        mot_de_passe, departement,
        role, statut)

        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        """

        valeurs = (

            request.form["nom"],
            request.form["prenom"],
            request.form["email"],
            request.form["telephone"],
            request.form["mot_de_passe"],
            request.form["departement"],
            request.form["role"],
            request.form["statut"]

        )

        cursor.execute(sql, valeurs)

        db.commit()

        flash("L'utilisateur a été ajouté avec succès.","success")

        return redirect(url_for("utilisateurs"))

    return render_template(
        "ajouter_utilisateur.html",
        utilisateur=None
    )

@app.route("/voir_utilisateur/<int:id>")
def voir_utilisateur(id):

    cursor.execute(
        "SELECT * FROM utilisateurs WHERE id=%s",
        (id,)
    )

    utilisateur = cursor.fetchone()

    if utilisateur is None:

        return "Utilisateur introuvable",404

    return render_template(
        "voir_utilisateur.html",
        utilisateur=utilisateur
    )

@app.route("/modifier_utilisateur/<int:id>", methods=["GET","POST"])
def modifier_utilisateur(id):

    cursor.execute(
        "SELECT * FROM utilisateurs WHERE id=%s",
        (id,)
    )

    utilisateur = cursor.fetchone()

    if utilisateur is None:

        return "Utilisateur introuvable",404

    if request.method == "POST":

        sql = """
        UPDATE utilisateurs

        SET

        nom=%s,
        prenom=%s,
        email=%s,
        telephone=%s,
        mot_de_passe=%s,
        departement=%s,
        role=%s,
        statut=%s

        WHERE id=%s
        """

        valeurs = (

            request.form["nom"],
            request.form["prenom"],
            request.form["email"],
            request.form["telephone"],
            request.form["mot_de_passe"],
            request.form["departement"],
            request.form["role"],
            request.form["statut"],
            id

        )

        cursor.execute(sql, valeurs)

        db.commit()

        flash("L'utilisateur a été modifié avec succès.","success")

        return redirect(url_for("utilisateurs"))

    return render_template(
        "ajouter_utilisateur.html",
        utilisateur=utilisateur
    )

@app.route("/supprimer_utilisateur/<int:id>")
def supprimer_utilisateur(id):

    cursor.execute(
        "DELETE FROM utilisateurs WHERE id=%s",
        (id,)
    )

    db.commit()

    flash("L'utilisateur a été supprimé avec succès.","success")

    return redirect(url_for("utilisateurs"))

@app.route("/risques")
def risques():

    recherche = request.args.get("recherche", "")

    if recherche:

        sql = """
        SELECT *
        FROM risque
        WHERE titre LIKE %s
        OR categorie LIKE %s
        """

        valeur = "%" + recherche + "%"

        cursor.execute(sql, (valeur, valeur))

    else:

        cursor.execute("SELECT * FROM risque")

    risques = cursor.fetchall()

    return render_template(
        "risques.html",
        risques=risques,
        recherche=recherche
    )

@app.route("/ajouter_risque", methods=["GET", "POST"])
def ajouter_risque():

    if request.method == "POST":

        titre = request.form["titre"]
        categorie = request.form["categorie"]

        probabilite = int(request.form["probabilite"])
        impact = int(request.form["impact"])

        criticite = probabilite * impact

        statut = request.form["statut"]
        responsable = request.form["responsable"]
        date_creation = request.form["date_creation"]
        description = request.form["description"]

        sql = """
        INSERT INTO risque
        (
            titre,
            categorie,
            probabilite,
            impact,
            criticite,
            statut,
            responsable,
            date_creation,
            description
        )

        VALUES
        (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """

        valeurs = (

            titre,
            categorie,
            probabilite,
            impact,
            criticite,
            statut,
            responsable,
            date_creation,
            description

        )

        cursor.execute(sql, valeurs)

        db.commit()

        flash("Le risque a été ajouté avec succès.", "success")

        return redirect(url_for("risques"))

    return render_template(
        "ajouter_risque.html",
        risque=None
    )

@app.route("/voir_risque/<int:id>")
def voir_risque(id):

    cursor.execute(
        "SELECT * FROM risque WHERE id=%s",
        (id,)
    )

    risque = cursor.fetchone()

    if risque is None:
        return "Risque introuvable", 404

    return render_template(
        "voir_risque.html",
        risque=risque
    )

@app.route("/modifier_risque/<int:id>", methods=["GET", "POST"])

def modifier_risque(id):



    cursor.execute(

        "SELECT * FROM risque WHERE id=%s",

        (id,)

    )



    risque = cursor.fetchone()



    if risque is None:

        return "Risque introuvable", 404



    if request.method == "POST":



        probabilite = int(request.form["probabilite"])

        impact = int(request.form["impact"])



        criticite = probabilite * impact



        sql = """

        UPDATE risque

        SET



        titre=%s,

        categorie=%s,

        probabilite=%s,

        impact=%s,

        criticite=%s,

        statut=%s,

        responsable=%s,

        date_creation=%s,

        description=%s



        WHERE id=%s

        """



        valeurs = (



            request.form["titre"],

            request.form["categorie"],

            probabilite,

            impact,

            criticite,

            request.form["statut"],

            request.form["responsable"],

            request.form["date_creation"],

            request.form["description"],

            id



        )



        cursor.execute(sql, valeurs)



        db.commit()



        flash("Le risque a été modifié avec succès.", "success")



        return redirect(url_for("risques"))



    return render_template(

        "ajouter_risque.html",

        risque=risque

    )

@app.route("/supprimer_risque/<int:id>")

def supprimer_risque(id):



    cursor.execute(

        "DELETE FROM risque WHERE id=%s",

        (id,)

    )



    db.commit()



    flash("Le risque a été supprimé avec succès.", "success")



    return redirect(url_for("risques"))

@app.route("/declaration_incident", methods=["GET", "POST"])
def declaration_incident():

    # Charger les risques pour la liste déroulante
    cursor.execute("SELECT id, titre FROM risque")
    risques = cursor.fetchall()

    if request.method == "POST":

        sql = """
        INSERT INTO incident
        (
            titre,
            categorie,
            date_declaration,
            heure_declaration,
            declarant,
            risque_associe,
            entite_processus,
            lieu,
            description,
            piece_jointe,
            statut
        )
        VALUES
        (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """

        piece = ""

        if request.files["piece_jointe"].filename != "":
            piece = request.files["piece_jointe"].filename

        valeurs = (

            request.form["titre"],
            request.form["categorie"],
            request.form["date_declaration"],
            request.form["heure_declaration"],
            request.form["declarant"],
            request.form["risque_associe"],
            request.form["entite_processus"],
            request.form["lieu"],
            request.form["description"],
            piece,
            "Déclaré"

        )

        cursor.execute(sql, valeurs)
        db.commit()

        flash("L'incident a été déclaré avec succès.", "success")

        return redirect(url_for("liste_incidents"))

    return render_template(
        "declaration_incident.html",
        incident=None,
        risques=risques
    )

@app.route("/liste_incidents")
def liste_incidents():

    recherche = request.args.get("recherche", "")

    if recherche:

        sql = """
        SELECT *
        FROM incident

        WHERE

        titre LIKE %s

        OR categorie LIKE %s

        OR declarant LIKE %s
        """

        valeur = "%" + recherche + "%"

        cursor.execute(
            sql,
            (valeur, valeur, valeur)
        )

    else:

        cursor.execute(
            "SELECT * FROM incident"
        )

    incidents = cursor.fetchall()

    return render_template(

        "liste_incidents.html",

        incidents=incidents,

        recherche=recherche

    )

@app.route("/export_incidents_excel")
def export_incidents_excel():

    recherche = request.args.get("recherche", "")

    # Vérifier la connexion MySQL
    if not db.is_connected():
        db.reconnect()

    # Récupérer les incidents
    if recherche:

        sql = """
        SELECT *
        FROM incident
        WHERE titre LIKE %s
           OR categorie LIKE %s
           OR declarant LIKE %s
        """

        valeur = "%" + recherche + "%"

        cursor.execute(
            sql,
            (valeur, valeur, valeur)
        )

    else:

        cursor.execute(
            "SELECT * FROM incident"
        )

    incidents = cursor.fetchall()

    # --------------------------------------------------
    # CRÉATION DU FICHIER EXCEL
    # --------------------------------------------------

    wb = Workbook()

    ws = wb.active

    ws.title = "Liste des incidents"

    # --------------------------------------------------
    # EN-TÊTES
    # --------------------------------------------------

    entetes = [
        "ID",
        "Titre",
        "Catégorie",
        "Date de déclaration",
        "Heure de déclaration",
        "Déclarant",
        "Risque associé",
        "Entité / Processus",
        "Lieu",
        "Description",
        "Pièce jointe",
        "Statut",
        "Gravité",
        "Impact",
        "Probabilité",
        "Responsable",
        "Cause",
        "Action",
        "Date limite",
        "Commentaire"
    ]

    for col, entete in enumerate(entetes, start=1):

        cell = ws.cell(
            row=1,
            column=col,
            value=entete
        )

        cell.font = Font(
            bold=True,
            color="FFFFFF"
        )

        cell.fill = PatternFill(
            fill_type="solid",
            fgColor="17365D"
        )

        cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

    # --------------------------------------------------
    # DONNÉES
    # --------------------------------------------------

    for incident in incidents:

        ws.append([
            incident["id"],
            incident["titre"],
            incident["categorie"],
            incident["date_declaration"],
            incident["heure_declaration"],
            incident["declarant"],
            incident["risque_associe"],
            incident["entite_processus"],
            incident["lieu"],
            incident["description"],
            incident["piece_jointe"],
            incident["statut"],
            incident["gravite"],
            incident["impact"],
            incident["probabilite"],
            incident["responsable"],
            incident["cause"],
            incident["action"],
            incident["date_limite"],
            incident["commentaire"]
        ])

    # --------------------------------------------------
    # MISE EN FORME
    # --------------------------------------------------

    for row in ws.iter_rows():

        for cell in row:

            cell.alignment = Alignment(
                vertical="center",
                wrap_text=True
            )

    # Bordures
    thin = Side(
        style="thin",
        color="D9E1F2"
    )

    for row in ws.iter_rows():

        for cell in row:

            cell.border = Border(
                left=thin,
                right=thin,
                top=thin,
                bottom=thin
            )

    # Hauteur de l'en-tête
    ws.row_dimensions[1].height = 30

    # Figer la première ligne
    ws.freeze_panes = "A2"

    # Filtre automatique Excel
    ws.auto_filter.ref = ws.dimensions

    # --------------------------------------------------
    # LARGEUR DES COLONNES
    # --------------------------------------------------

    largeurs = [
        8,   # ID
        25,  # Titre
        18,  # Catégorie
        20,  # Date
        20,  # Heure
        30,  # Déclarant
        20,  # Risque
        25,  # Entité
        20,  # Lieu
        40,  # Description
        25,  # Pièce jointe
        15,  # Statut
        15,  # Gravité
        15,  # Impact
        15,  # Probabilité
        25,  # Responsable
        30,  # Cause
        30,  # Action
        20,  # Date limite
        40   # Commentaire
    ]

    for i, largeur in enumerate(largeurs, start=1):

        lettre = ws.cell(
            row=1,
            column=i
        ).column_letter

        ws.column_dimensions[lettre].width = largeur

    # --------------------------------------------------
    # CRÉATION DU FICHIER
    # --------------------------------------------------

    output = BytesIO()

    wb.save(output)

    output.seek(0)

    # Nom du fichier
    if recherche:
        nom_fichier = "Incidents_recherche.xlsx"
    else:
        nom_fichier = "Liste_des_incidents.xlsx"

    return send_file(
        output,
        as_attachment=True,
        download_name=nom_fichier,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

@app.route("/voir_incident/<int:id>")
def voir_incident(id):

    cursor.execute(
        "SELECT * FROM incident WHERE id=%s",
        (id,)
    )

    incident = cursor.fetchone()

    if incident is None:
        return "Incident introuvable", 404

    return render_template(
        "voir_incident.html",
        incident=incident
    )

@app.route("/modifier_incident/<int:id>", methods=["GET", "POST"])
def modifier_incident(id):

    cursor.execute(
        "SELECT * FROM incident WHERE id=%s",
        (id,)
    )

    incident = cursor.fetchone()

    if incident is None:
        return "Incident introuvable", 404

    if request.method == "POST":

        sql = """
        UPDATE incident

        SET

        titre=%s,
        categorie=%s,
        date_declaration=%s,
        heure_declaration=%s,
        declarant=%s,
        risque_associe=%s,
        entite_processus=%s,
        lieu=%s,
        description=%s

        WHERE id=%s
        """

        valeurs = (

            request.form["titre"],
            request.form["categorie"],
            request.form["date_declaration"],
            request.form["heure_declaration"],
            request.form["declarant"],
            request.form["risque_associe"],
            request.form["entite_processus"],
            request.form["lieu"],
            request.form["description"],
            id

        )

        cursor.execute(sql, valeurs)

        db.commit()

        flash("L'incident a été modifié avec succès.", "success")

        return redirect(url_for("liste_incidents"))

    return render_template(
        "declaration_incident.html",
        incident=incident
    )

@app.route("/supprimer_incident/<int:id>")
def supprimer_incident(id):

    cursor.execute(
        "DELETE FROM incident WHERE id=%s",
        (id,)
    )

    db.commit()

    flash("L'incident a été supprimé avec succès.", "success")

    return redirect(url_for("liste_incidents"))

@app.route("/qualifier_incident/<int:id>", methods=["GET", "POST"])
def qualifier_incident(id):

    cursor.execute(
        "SELECT * FROM incident WHERE id=%s",
        (id,)
    )

    incident = cursor.fetchone()

    if incident is None:
        return "Incident introuvable", 404

    if request.method == "POST":

        gravite = request.form["gravite"]
        impact = request.form["impact"]
        probabilite = request.form["probabilite"]
        responsable = request.form["responsable"]
        cause = request.form["cause"]
        action = request.form["action"]
        date_limite = request.form["date_limite"]
        commentaire = request.form["commentaire"]
        statut_plan = request.form["statut"]

        # ------------------------------------------------
        # 1. Mise à jour de l'incident
        # ------------------------------------------------

        # Conversion du statut du plan d'action
        # vers le statut autorisé dans la table incident

        if statut_plan == "Ouvert":
            statut_incident = "En cours"

        elif statut_plan == "En cours":
            statut_incident = "En cours"

        elif statut_plan == "Terminé":
            statut_incident = "Traité"

        else:
            statut_incident = "En cours"

        sql_incident = """
        UPDATE incident
        SET
            gravite=%s,
            impact=%s,
            probabilite=%s,
            responsable=%s,
            cause=%s,
            action=%s,
            date_limite=%s,
            commentaire=%s,
            statut=%s
        WHERE id=%s
        """

        valeurs_incident = (
            gravite,
            impact,
            probabilite,
            responsable,
            cause,
            action,
            date_limite,
            commentaire,
            statut_incident,
            id
        )

        cursor.execute(sql_incident, valeurs_incident)

        # ------------------------------------------------
        # 2. Vérifier si un plan d'action existe
        # ------------------------------------------------

        cursor.execute(
            "SELECT id FROM plan_action WHERE incident_id=%s",
            (id,)
        )

        plan = cursor.fetchone()

        # ------------------------------------------------
        # 3. Mettre à jour le plan existant
        # ------------------------------------------------

        if plan:

            sql_plan = """
            UPDATE plan_action
            SET
                gravite=%s,
                responsable=%s,
                action_corrective=%s,
                date_limite=%s,
                statut=%s,
                commentaire=%s
            WHERE incident_id=%s
            """

            valeurs_plan = (
                gravite,
                responsable,
                action,
                date_limite,
                statut_plan,
                commentaire,
                id
            )

            cursor.execute(sql_plan, valeurs_plan)

        # ------------------------------------------------
        # 4. Créer un nouveau plan d'action
        # ------------------------------------------------

        else:

            sql_plan = """
            INSERT INTO plan_action
            (
                incident_id,
                gravite,
                responsable,
                action_corrective,
                date_limite,
                statut,
                commentaire
            )
            VALUES
            (%s,%s,%s,%s,%s,%s,%s)
            """

            valeurs_plan = (
                id,
                gravite,
                responsable,
                action,
                date_limite,
                statut_plan,
                commentaire
            )

            cursor.execute(sql_plan, valeurs_plan)

        db.commit()

        flash(
            "L'incident a été qualifié avec succès.",
            "success"
        )

        return redirect(url_for("plan_action"))

    return render_template(
        "qualifier_incident.html",
        incident=incident
    )

@app.route("/plan_action")
def plan_action():

    cursor.execute("""
        SELECT
            pa.id,
            pa.incident_id,
            i.titre AS incident,
            pa.gravite,
            pa.responsable,
            pa.action_corrective,
            pa.date_limite,
            pa.statut,
            pa.commentaire
        FROM plan_action pa
        LEFT JOIN incident i
            ON pa.incident_id = i.id
        ORDER BY pa.id DESC
    """)

    plans = cursor.fetchall()

    return render_template(
        "plan_action.html",
        plans=plans
    )

@app.route("/voir_plan_action/<int:id>")
def voir_plan_action(id):

    cursor.execute("""
        SELECT
            pa.id,
            pa.incident_id,
            i.titre AS incident,
            pa.gravite,
            pa.responsable,
            pa.action_corrective,
            pa.date_limite,
            pa.statut,
            pa.commentaire
        FROM plan_action pa
        LEFT JOIN incident i
            ON pa.incident_id = i.id
        WHERE pa.id=%s
    """, (id,))

    plan = cursor.fetchone()

    if plan is None:
        return "Plan d'action introuvable", 404

    return render_template(
        "voir_plan_action.html",
        plan=plan
    )

@app.route("/modifier_plan_action/<int:id>", methods=["GET", "POST"])
def modifier_plan_action(id):

    cursor.execute("""
        SELECT
            pa.id,
            pa.incident_id,
            i.titre AS incident,
            pa.gravite,
            pa.responsable,
            pa.action_corrective,
            pa.date_limite,
            pa.statut,
            pa.commentaire
        FROM plan_action pa
        LEFT JOIN incident i
            ON pa.incident_id = i.id
        WHERE pa.id=%s
    """, (id,))

    plan = cursor.fetchone()

    if plan is None:
        return "Plan d'action introuvable", 404

    if request.method == "POST":

        sql = """
        UPDATE plan_action
        SET
            gravite=%s,
            responsable=%s,
            action_corrective=%s,
            date_limite=%s,
            statut=%s,
            commentaire=%s
        WHERE id=%s
        """

        valeurs = (
            request.form["gravite"],
            request.form["responsable"],
            request.form["action_corrective"],
            request.form["date_limite"],
            request.form["statut"],
            request.form["commentaire"],
            id
        )

        cursor.execute(sql, valeurs)

        db.commit()

        flash(
            "Le plan d'action a été modifié avec succès.",
            "success"
        )

        return redirect(url_for("plan_action"))

    return render_template(
        "modifier_plan_action.html",
        plan=plan
    )

@app.route("/supprimer_plan_action/<int:id>")

def supprimer_plan_action(id):



    cursor.execute(

        "DELETE FROM plan_action WHERE id=%s",

        (id,)

    )



    db.commit()



    flash("Le plan d'action a été supprimé avec succès.","success")



    return redirect(url_for("plan_action"))

@app.route("/statistiques")
def statistiques():

    # ==========================================================
    # 1. NOMBRE D'UTILISATEURS
    # ==========================================================

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM utilisateurs
    """)

    nb_utilisateurs = cursor.fetchone()["total"]


    # ==========================================================
    # 2. NOMBRE DE RISQUES
    # ==========================================================

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM risque
    """)

    nb_risques = cursor.fetchone()["total"]


    # ==========================================================
    # 3. NOMBRE D'INCIDENTS
    # ==========================================================

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM incident
    """)

    nb_incidents = cursor.fetchone()["total"]


    # ==========================================================
    # 4. NOMBRE DE PLANS D'ACTION
    # ==========================================================

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM plan_action
    """)

    nb_plans = cursor.fetchone()["total"]


    # ==========================================================
    # 5. RISQUES PAR CATÉGORIE
    # ==========================================================

    cursor.execute("""
        SELECT
            categorie,
            COUNT(*) AS nombre
        FROM risque
        GROUP BY categorie
        ORDER BY nombre DESC
    """)

    risques_par_categorie = cursor.fetchall()


    # ==========================================================
    # 6. RISQUES PAR STATUT
    # ==========================================================

    cursor.execute("""
        SELECT
            statut,
            COUNT(*) AS nombre
        FROM risque
        GROUP BY statut
        ORDER BY nombre DESC
    """)

    risques_par_statut = cursor.fetchall()


    # ==========================================================
    # 7. INCIDENTS PAR MOIS
    # ==========================================================

    cursor.execute("""
        SELECT
            MONTH(date_declaration) AS mois,
            COUNT(*) AS nombre
        FROM incident
        WHERE date_declaration IS NOT NULL
        GROUP BY MONTH(date_declaration)
        ORDER BY mois
    """)

    incidents_par_mois = cursor.fetchall()


    # ==========================================================
    # 8. RISQUES PAR CRITICITÉ
    # ==========================================================

    cursor.execute("""
        SELECT
            CASE
                WHEN criticite <= 4 THEN 'Faible'
                WHEN criticite <= 9 THEN 'Moyenne'
                WHEN criticite <= 16 THEN 'Élevée'
                ELSE 'Critique'
            END AS criticite,
            COUNT(*) AS nombre
        FROM risque
        GROUP BY
            CASE
                WHEN criticite <= 4 THEN 'Faible'
                WHEN criticite <= 9 THEN 'Moyenne'
                WHEN criticite <= 16 THEN 'Élevée'
                ELSE 'Critique'
            END
        ORDER BY
            MIN(criticite)
    """)

    risques_par_criticite = cursor.fetchall()


    # ==========================================================
    # 9. ENVOYER TOUTES LES DONNÉES À statistiques.html
    # ==========================================================

    return render_template(
        "statistiques.html",

        nb_utilisateurs=nb_utilisateurs,
        nb_risques=nb_risques,
        nb_incidents=nb_incidents,
        nb_plans=nb_plans,

        risques_par_categorie=risques_par_categorie,
        risques_par_statut=risques_par_statut,
        incidents_par_mois=incidents_par_mois,
        risques_par_criticite=risques_par_criticite
    )

@app.route("/administration")
def administration():

    # Nombre d'utilisateurs
    cursor.execute("SELECT COUNT(*) AS total FROM utilisateurs")
    nb_utilisateurs = cursor.fetchone()["total"]

    # Nombre de risques
    cursor.execute("SELECT COUNT(*) AS total FROM risque")
    nb_risques = cursor.fetchone()["total"]

    # Nombre d'incidents
    cursor.execute("SELECT COUNT(*) AS total FROM incident")
    nb_incidents = cursor.fetchone()["total"]

    # Nombre de plans d'action
    cursor.execute("SELECT COUNT(*) AS total FROM plan_action")
    nb_plans = cursor.fetchone()["total"]

    # Liste des utilisateurs
    cursor.execute("SELECT * FROM utilisateurs")
    utilisateurs = cursor.fetchall()

    return render_template(
        "administration.html",
        utilisateurs=utilisateurs,
        nb_utilisateurs=nb_utilisateurs,
        nb_risques=nb_risques,
        nb_incidents=nb_incidents,
        nb_plans=nb_plans
    )

@app.route("/deconnexion")

def deconnexion():



    flash("Vous avez été déconnecté avec succès.","success")



    return render_template("deconnexion.html")

if __name__ == "__main__":
    app.run(debug=True)