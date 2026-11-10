# -*- coding: utf-8 -*-
"""Etu - Legal Document Generator & Recourse Engine
Dossier Contentieux Étudiant : Jules REYMOND c/ Université de Lorraine (IUT Nancy-Charlemagne)
"""
import os
import sys
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def calculate_legal_deadlines(notification_date_str="2026-11-04", delay_months=2):
    """
    Calcule les délais de recours contentieux devant le Tribunal Administratif (art. R. 421-1 CJA).
    Délai de recours de droit commun : 2 mois à compter de la décision expresse ou implicite de rejet.
    """
    try:
        dt = datetime.strptime(notification_date_str, "%Y-%m-%d")
    except ValueError:
        dt = datetime.strptime(notification_date_str, "%d/%m/%Y")
        
    limit_date = dt + timedelta(days=int(delay_months * 30.5))
    today = datetime.now()
    days_remaining = (limit_date - today).days
    
    # Délai de mise en demeure amiable (15 jours)
    mise_en_demeure_limit = dt + timedelta(days=15)
    days_remaining_med = (mise_en_demeure_limit - today).days

    return {
        "date_notification": dt.strftime("%d/%m/%Y"),
        "date_notification_iso": dt.strftime("%Y-%m-%d"),
        "delai_mois": delay_months,
        "date_limite_recours": limit_date.strftime("%d/%m/%Y"),
        "date_limite_recours_iso": limit_date.strftime("%Y-%m-%d"),
        "jours_restants": max(0, days_remaining),
        "delai_expire": days_remaining < 0,
        "date_limite_med": mise_en_demeure_limit.strftime("%d/%m/%Y"),
        "jours_restants_med": max(0, days_remaining_med),
        "med_expiree": days_remaining_med < 0,
    }

def calculate_indemnities(
    hourly_smic_brut=11.88,
    majoration_pct=1.4,
    cp_pct=10.0,
    paid_hours_liquidated=45.0,
    preavis_days=8,
    vacation_rate_per_day=13.25,
    cdd_expulsion_hours=100.0,
    damage_docs=600.0,
    damage_moral=800.0
):
    """
    Chiffrage précis et transparent des préjudices subis selon le barème de la mise en demeure.
    Rectifié : Les vacations de septembre, octobre et novembre (30h) ont été payées sur le bulletin de janvier 2026 (030H 09 11 25).
    Les vacations de décembre (10h) sur février 2026 et janvier (5h) sur mars 2026.
    Total liquidé : 45h au taux sec de 11,88 € sans majoration contractuelle de 1,4%.
    Fin janvier 2026 : Arrêt total des heures sous prétexte d'épuisement budgétaire ("plus d'argent").
    """
    rate_with_maj = round(hourly_smic_brut * (1 + (majoration_pct / 100.0)), 2) # 12.05 € brut
    multiplier_cp = 1 + (cp_pct / 100.0) # +10% congés payés
    
    # 1. Régularisation majoration contractuelle de 1.4% sur les 45h déjà payées à 11.88 sec
    diff_rate = round(rate_with_maj - hourly_smic_brut, 2) # 0.17 €
    regu_majoration = round(paid_hours_liquidated * diff_rate * multiplier_cp, 2) # 45 * 0.17 * 1.10 = 8.42 €
    
    # 2. Indemnité d'interruption d'activité soudaine sans préavis (obligation d'information préalable)
    indemnite_preavis = round(preavis_days * vacation_rate_per_day, 2) # 106.00 €
    
    # 3. Préjudice de privation d'activité jusqu'au 31 août 2026 (terme ferme du contrat, base 100h second semestre)
    # Motif d'épuisement budgétaire inopposable à un agent public
    indemnite_eviction = round(cdd_expulsion_hours * rate_with_maj * multiplier_cp, 2) # 100 * 12.05 * 1.10 = 1 325.50 €
    
    # 4. Dommages et intérêts rétention documents sociaux (France Travail / attestation > 8 mois)
    dommages_retention = float(damage_docs)
    
    # 5. Dommages et intérêts préjudice moral et précarité
    dommages_moral = float(damage_moral)
    
    total_brut_hors_dommages = round(regu_majoration + indemnite_preavis + indemnite_eviction, 2)
    total_dommages_net = round(dommages_retention + dommages_moral, 2)
    total_general = round(total_brut_hors_dommages + total_dommages_net, 2)
    
    return {
        "taux_horaire_applique": rate_with_maj,
        "details": [
            {
                "id": 1,
                "poste": "Régularisation majoration contractuelle 1,4%",
                "formule": f"{paid_hours_liquidated:.0f}h liquidées x ({rate_with_maj:.2f} - {hourly_smic_brut:.2f}) € + 10% CP",
                "montant": regu_majoration,
                "type": "brut",
                "fondement": "Art. 2 Contrat SIHAM UL0000219018"
            },
            {
                "id": 2,
                "poste": "Indemnité d'interruption d'activité soudaine",
                "formule": "Manquement à l'obligation d'information préalable (arrêt brutal fin janvier 2026)",
                "montant": indemnite_preavis,
                "type": "brut",
                "fondement": "Manquement de l'employeur public"
            },
            {
                "id": 3,
                "poste": "Préjudice privation unilatérale d'activité jusqu'au terme du CDD",
                "formule": f"Vacations non attribuées jusqu'au 31 août 2026 ({cdd_expulsion_hours:.0f}h prévues) - motif budgétaire inopposable",
                "montant": indemnite_eviction,
                "type": "brut",
                "fondement": "Jurisprudence constante Conseil d'État (CE, 20 mars 1996, n° 143588)"
            },
            {
                "id": 4,
                "poste": "Dommages & intérêts rétention documents sociaux",
                "formule": "Plus de 8 mois de retard injustifié (attestation France Travail bloquante)",
                "montant": dommages_retention,
                "type": "net",
                "fondement": "CE, Ass., 13 nov. 2013, n° 357492 & Art. L. 5424-1 Code du travail"
            },
            {
                "id": 5,
                "poste": "Dommages & intérêts préjudice moral et précarité",
                "formule": "Inertie administrative fautive, détresse économique imposée à un étudiant",
                "montant": dommages_moral,
                "type": "net",
                "fondement": "Responsabilité pour faute de service public"
            }
        ],
        "total_brut_salaires_et_indemnites": total_brut_hors_dommages,
        "total_dommages_net": total_dommages_net,
        "total_general": total_general,
        "paliers_negociation": {
            "plafond_mise_en_demeure": total_general, # 2 839,92 €
            "zone_accord_cible_min": 1500.0,
            "zone_accord_cible_max": 1900.0,
            "seuil_plancher_absolu": 1000.0
        }
    }

def get_pieces_justificatives():
    """
    Retourne la liste ordonnée des pièces justificatives avec métadonnées et état fichier.
    """
    pieces_dir = os.path.join(BASE_DIR, "Preneur de note")
    raw_pieces = [
        {
            "num": 1,
            "titre": "Contrat de recrutement d'étudiant vacataire",
            "filename": "Contrat.png",
            "desc": "Contrat signé liant Jules REYMOND et l'Université du 01/09/2025 au 31/08/2026 (Réf SIHAM UL0000219018, CT 69648).",
            "importance": "Cruciale (Preuve du terme au 31/08/2026 et de la majoration de 1,4%)"
        },
        {
            "num": 2,
            "titre": "Bulletin de paie ENSAP - Janvier 2026",
            "filename": "2026_01_BP_janvier.pdf",
            "desc": "Paiement de 30h pour sept/oct/nov 2025 (code 09 11 25) au taux SMIC sec sans majoration de 1,4%.",
            "importance": "Preuve de sous-rémunération et paiement tardif"
        },
        {
            "num": 3,
            "titre": "Bulletin de paie ENSAP - Février 2026",
            "filename": "2026_02_BP_fevrier.pdf",
            "desc": "Paiement de 10h pour nov/déc 2025 (code 11 12 25) au taux SMIC sec sans majoration.",
            "importance": "Preuve d'activité et sous-rémunération"
        },
        {
            "num": 4,
            "titre": "Bulletin de paie ENSAP - Mars 2026",
            "filename": "2026_03_BP_mars.pdf",
            "desc": "Paiement de 5h pour janvier 2026, attestant de l'interruption unilatérale ultérieure.",
            "importance": "Dernier bulletin émis, solde de tout compte absent"
        },
        {
            "num": 5,
            "titre": "Échanges de courriels Mission Handicap (Partie 1)",
            "filename": "Echange_MurielDecker.pdf",
            "desc": "Preuve des relances sans réponse satisfaisante adressées à Muriel Decker.",
            "importance": "Preuve de la carence administrative et de la mise en demeure tacite"
        },
        {
            "num": 6,
            "titre": "Échanges de courriels Mission Handicap (Partie 2)",
            "filename": "Echange_MurielDecker2.pdf",
            "desc": "Suite des réclamations concernant l'attestation France Travail et les régularisations.",
            "importance": "Preuve de rétention fautive des documents sociaux (>8 mois)"
        },
        {
            "num": 7,
            "titre": "Consignes officielles Prise de Notes (Mission Handicap)",
            "filename": "A lire attentivement (à destination des étudiants pour la prise de notes) (1).pdf",
            "desc": "Document fixant les sujétions de présence physique en cours et le délai de 48h sur BU'L.",
            "importance": "Preuve de travail effectif réfutant la règle abusive des 15 minutes"
        },
        {
            "num": 8,
            "titre": "Procédure d'établissement du contrat étudiant",
            "filename": "Procédure pour établir votre contrat de travail (à destination des étudiants).pdf",
            "desc": "Guide officiel de l'Université de Lorraine fixant les modalités administratives.",
            "importance": "Preuve des règles applicables et des engagements de l'Université"
        },
        {
            "num": 9,
            "titre": "Preuve matérielle notes de cours (Cliché 1)",
            "filename": "2026_01_28_22_09_IMG_1834.JPG",
            "desc": "Prise de note réalisée et déposée en amphithéâtre.",
            "importance": "Service fait attesté"
        },
        {
            "num": 10,
            "titre": "Preuve matérielle notes de cours (Cliché 2)",
            "filename": "2026_01_28_22_09_IMG_1835.JPG",
            "desc": "Prise de note réalisée et déposée en amphithéâtre.",
            "importance": "Service fait attesté"
        }
    ]
    
    result = []
    for p in raw_pieces:
        fpath = os.path.join(pieces_dir, p["filename"])
        exists = os.path.isfile(fpath)
        size_kb = round(os.path.getsize(fpath) / 1024.0, 1) if exists else 0
        ext = os.path.splitext(p["filename"])[1].lower()
        result.append({
            **p,
            "exists": exists,
            "size_kb": size_kb,
            "extension": ext,
            "url": f"/pieces/{p['filename']}"
        })
    return result

def get_dossier_data():
    """
    Rassemble l'intégralité des données du dossier contentieux.
    """
    deadlines = calculate_legal_deadlines("2026-11-04", 2)
    indemnities = calculate_indemnities()
    pieces = get_pieces_justificatives()
    docx_path = os.path.join(BASE_DIR, "Mise_en_Demeure_Universite_Lorraine.docx")
    docx_exists = os.path.isfile(docx_path)
    docx_size = os.path.getsize(docx_path) if docx_exists else 0
    
    return {
        "client": {
            "nom": "Monsieur Jules REYMOND",
            "adresse": "8, rue Jean Jaurès, 54390 FROUARD",
            "telephone": "06 32 11 82 74",
            "email": "jules.reymond0509@gmail.com / jules.reymond9@etu.univ-lorraine.fr",
            "nir": "1 07 09 54 395 473 35",
            "siham": "UL0000219018",
            "ct": "69648"
        },
        "adverse": {
            "entite": "Université de Lorraine",
            "representant": "Madame la Présidente de l'Université de Lorraine",
            "direction": "Direction de l'Établissement & DAJ",
            "adresse": "34, cours Léopold – CS 25233, 54052 NANCY CEDEX",
            "composante": "Campus IUT Nancy Charlemagne (Mission Handicap)"
        },
        "contrat": {
            "reference": "UL0000219018",
            "date_signature": "20/10/2025",
            "date_debut": "01/09/2025",
            "date_fin_prevue": "31/08/2026",
            "type": "Contrat d'engagement d'étudiant vacataire (Décret 86-83 & Décret 2017-963)",
            "date_arret_vacations": "Fin Janvier 2026",
            "motif_invoque": "Restrictions budgétaires (sans écrit)"
        },
        "deadlines": deadlines,
        "indemnities": indemnities,
        "pieces": pieces,
        "docx": {
            "filename": "Mise_en_Demeure_Universite_Lorraine.docx",
            "exists": docx_exists,
            "size_kb": round(docx_size / 1024.0, 1),
            "download_url": "/download/docx"
        },
        "pdf": {
            "filename": "Mise_en_Demeure_Universite_Lorraine.pdf",
            "exists": os.path.isfile(os.path.join(BASE_DIR, "Mise_en_Demeure_Universite_Lorraine.pdf")),
            "size_kb": round(os.path.getsize(os.path.join(BASE_DIR, "Mise_en_Demeure_Universite_Lorraine.pdf")) / 1024.0, 1) if os.path.isfile(os.path.join(BASE_DIR, "Mise_en_Demeure_Universite_Lorraine.pdf")) else 0,
            "download_url": "/download/pdf"
        }
    }

if __name__ == '__main__':
    # Si lancé directement, démarrer le serveur web ou afficher un résumé
    try:
        import server
        server.run_server()
    except ImportError:
        dossier = get_dossier_data()
        print(f"=== DOSSIER CONTENTIEUX : {dossier['client']['nom']} ===")
        print(f"Contrat SIHAM : {dossier['contrat']['reference']} (Terme au {dossier['contrat']['date_fin_prevue']})")
        print(f"Total Réclamé : {dossier['indemnities']['total_general']} €")
        print(f"Date limite de recours TA Nancy : {dossier['deadlines']['date_limite_recours']} ({dossier['deadlines']['jours_restants']} jours)")
