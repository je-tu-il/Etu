import os
import shutil
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

def create_document():
    doc = docx.Document()

    # Set page margins (2 cm around)
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)

    # Title Banner
    p_title = doc.add_paragraph()
    r_title = p_title.add_run("LETTRE RECOMMANDÉE AVEC DEMANDE D'AVIS DE RÉCEPTION (LRAR)\nValant mise en demeure formelle et demande préalable indemnitaire")
    r_title.bold = True
    r_title.font.size = Pt(13)
    r_title.font.name = "Arial"
    r_title.font.color.rgb = RGBColor(180, 20, 20)
    p_title.paragraph_format.space_after = Pt(2)

    p_sub = doc.add_paragraph()
    r_sub = p_sub.add_run("(Au sens de l'article R. 421-1 du Code de justice administrative et de l'article 1231-6 du Code civil)")
    r_sub.italic = True
    r_sub.font.size = Pt(9.5)
    r_sub.font.name = "Arial"
    r_sub.font.color.rgb = RGBColor(100, 100, 100)
    p_sub.paragraph_format.space_after = Pt(12)

    # 2-Column Table: Expediteur / Destinataire
    table_parties = doc.add_table(rows=1, cols=2)
    table_parties.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_parties.autofit = False

    c_left, c_right = table_parties.rows[0].cells
    c_left.width = Inches(3.4)
    c_right.width = Inches(3.4)

    p_exp = c_left.paragraphs[0]
    r_exp_t = p_exp.add_run("EXPÉDITEUR :\n")
    r_exp_t.bold = True
    r_exp_t.font.size = Pt(10)
    r_exp_t.font.name = "Arial"
    r_exp_c = p_exp.add_run(
        "Monsieur Jules REYMOND\n"
        "8, rue Jean Jaurès\n"
        "54390 FROUARD\n"
        "Tél. : 06 32 11 82 74\n"
        "Courriel : jules.reymond0509@gmail.com\n"
        "NIR : 1 07 09 54 395 473 35\n"
        "Contrat SIHAM : UL0000219018\n"
        "CT Étudiant : n° 69648"
    )
    r_exp_c.font.size = Pt(9.5)
    r_exp_c.font.name = "Arial"

    p_dest = c_right.paragraphs[0]
    r_dest_t = p_dest.add_run("DESTINATAIRE :\n")
    r_dest_t.bold = True
    r_dest_t.font.size = Pt(10)
    r_dest_t.font.name = "Arial"
    r_dest_c = p_dest.add_run(
        "À l'attention de Madame la Présidente\n"
        "Université de Lorraine\n"
        "Direction de l'Établissement\n"
        "34, cours Léopold – CS 25233\n"
        "54052 NANCY CEDEX\n\n"
        "Fait à Frouard, le 4 novembre 2026"
    )
    r_dest_c.font.size = Pt(9.5)
    r_dest_c.font.name = "Arial"

    p_sep = doc.add_paragraph()
    p_sep.paragraph_format.space_after = Pt(4)

    # Copies
    p_cop = doc.add_paragraph()
    r_cop_t = p_cop.add_run("Copies pour information transmises par voie électronique & postale :\n")
    r_cop_t.bold = True
    r_cop_t.font.size = Pt(9)
    r_cop_t.font.name = "Arial"
    r_cop_c = p_cop.add_run(
        "• Monsieur le Directeur de la Modernisation et de la Gestion des RH (Université de Lorraine)\n"
        "• Direction des Affaires Juridiques (DAJ) de l'Université de Lorraine\n"
        "• Mission Handicap Étudiante (IUT Nancy Charlemagne – Mmes Decker, Marteau et Duban)"
    )
    r_cop_c.italic = True
    r_cop_c.font.size = Pt(8.5)
    r_cop_c.font.name = "Arial"
    p_cop.paragraph_format.space_after = Pt(10)

    # Objet
    p_obj = doc.add_paragraph()
    r_obj_t = p_obj.add_run("OBJET : ")
    r_obj_t.bold = True
    r_obj_t.font.size = Pt(10)
    r_obj_t.font.name = "Arial"
    r_obj_c = p_obj.add_run(
        "1. Régularisation de la majoration contractuelle de 1,4 % sur les 45 heures liquidées (bulletins janvier, février, mars 2026).\n"
        "2. Demande indemnitaire préalable consécutive à la cessation unilatérale des vacations pour motif d'épuisement budgétaire et à la privation d'activité jusqu'au terme du CDD n° UL0000219018 (31 août 2026).\n"
        "3. Sommation de délivrance sous astreinte des documents de fin de contrat (attestation France Travail, certificat de travail, solde de tout compte).\n"
        "4. Réparation des préjudices financiers, matériels et moraux subis par l'agent."
    )
    r_obj_c.font.size = Pt(9.5)
    r_obj_c.font.name = "Arial"
    p_obj.paragraph_format.space_after = Pt(10)

    # Madame la Présidente
    p_sal = doc.add_paragraph()
    r_sal = p_sal.add_run("Madame la Présidente,")
    r_sal.bold = True
    r_sal.font.size = Pt(10.5)
    r_sal.font.name = "Arial"
    p_sal.paragraph_format.space_after = Pt(6)

    # Intro
    p_in = doc.add_paragraph()
    r_in = p_in.add_run(
        "Par le présent courrier, j'entends porter officiellement et solennellement à votre connaissance les manquements majeurs commis par les services de l'Université de Lorraine (Mission Handicap et Direction des Ressources Humaines) dans l'exécution de mon contrat d'engagement d'étudiant vacataire, et solliciter le règlement intégral et immédiat des créances indemnitaires et de régularisation qui me sont légitimement dues.\n\n"
        "Le présent acte constitue une mise en demeure formelle faisant courir les intérêts moratoires au taux légal en application de l'article 1231-6 du Code civil, ainsi qu'une demande indemnitaire préalable liant le contentieux conformément aux dispositions de l'article R. 421-1 du Code de justice administrative."
    )
    r_in.font.size = Pt(9.5)
    r_in.font.name = "Arial"
    p_in.paragraph_format.space_after = Pt(10)

    def add_section_header(title):
        p = doc.add_paragraph()
        r = p.add_run(title)
        r.bold = True
        r.font.size = Pt(11)
        r.font.name = "Arial"
        r.font.color.rgb = RGBColor(25, 55, 110)
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(5)

    # Section I
    add_section_header("I. RAPPEL DES FAITS ET CARENCE DE L'ADMINISTRATION")
    p_f1 = doc.add_paragraph()
    r_f1 = p_f1.add_run(
        "Suivant contrat d'engagement d'étudiant vacataire référencé sous le numéro SIHAM UL0000219018 (CT n° 69648), conclu en application des articles L. 811-2 et D. 811-1 à D. 811-9 du Code de l'éducation et du décret n° 2017-963 du 10 mai 2017, j'ai été recruté par l'Université de Lorraine pour accomplir des missions d'accompagnement et de prise de notes au bénéfice d'étudiants en situation de handicap pour l'année universitaire 2025-2026.\n\n"
        "Aux termes de l'Article 1er de ce contrat, signé par vous-même par délégation de votre Directeur des RH en date du 20 octobre 2025 :\n"
        "« Le présent contrat prend effet à compter du 1 septembre 2025 et prend fin le 31 août 2026. »\n"
        "Il s'agit donc d'un contrat d'une durée ferme de 12 mois.\n\n"
        "J'ai rigoureusement accompli ma mission dès la rentrée de septembre 2025 (présence assidue aux cours, retranscription, mise en forme et dépôt sur la plateforme BU'L sous 48h). Pourtant, la gestion administrative de mon contrat est entachée de manquements caractérisés :"
    )
    r_f1.font.size = Pt(9.5)
    r_f1.font.name = "Arial"
    p_f1.paragraph_format.space_after = Pt(5)

    bullets_f = [
        ("1. Cessation unilatérale d'attribution des vacations pour prétendu motif budgétaire : ",
         "À compter de la fin janvier 2026, la Mission Handicap a subitement cessé de me confier la moindre heure de vacation, m'indiquant verbalement que l'Université n'avait plus de budget (« plus d'argent »). J'ai ainsi été unilatéralement privé d'activité et de revenus pour l'intégralité du second semestre alors même que mon contrat d'engagement courait de plein droit jusqu'au 31 août 2026."),
        ("2. Non-respect du taux horaire contractuel (omission de la majoration de 1,4 %) : ",
         "Les 45 heures accomplies et liquidées sur mes bulletins ENSAP de janvier 2026 (30h au titre de sept/oct/nov 2025), février 2026 (10h au titre de nov/déc 2025) et mars 2026 (5h au titre de janvier 2026) ont toutes été rémunérées au taux sec de 11,88 € brut/h, omettant délibérément la majoration contractuelle de 1,4 % stipulée à l'Article 2 du contrat."),
        ("3. Rétention illégale prolongée de l'attestation France Travail : ",
         "Le contrat étant parvenu à son terme légal du 31 août 2026, et malgré mes demandes écrites formelles répétées des 2 février, 12 mars et 24 juin 2026, aucun document de fin de contrat (notamment l'attestation employeur destinée à France Travail indispensable à l'ouverture de mes droits aux allocations chômage) ne m'a été délivré."),
        ("4. Silence administratif fautif pendant plus de huit mois : ",
         "Pendant plus de huit mois, vos services sont demeurés dans une inertie totale, me laissant sans ressources, sans justification écrite et dans une précarité inacceptable pour un étudiant.")
    ]
    for b_t, b_c in bullets_f:
        p = doc.add_paragraph(style='List Bullet')
        r_t = p.add_run(b_t)
        r_t.bold = True
        r_t.font.size = Pt(9.5)
        r_t.font.name = "Arial"
        r_c = p.add_run(b_c)
        r_c.font.size = Pt(9.5)
        r_c.font.name = "Arial"
        p.paragraph_format.space_after = Pt(3)

    # Section II
    add_section_header("II. FONDEMENTS JURIDIQUES ET MOYENS DE DROIT")
    jur_items = [
        ("1. Inopposabilité des contraintes budgétaires et faute de service pour privation d'activité jusqu'au terme : ",
         "En liant l'agent par un contrat d'étudiant vacataire pour l'année universitaire 2025-2026 prenant fin le 31 août 2026, l'établissement public est tenu d'exécuter loyalement ses engagements. Les difficultés ou restrictions budgétaires internes à l'administration ne sauraient en aucun cas être opposées à un agent public pour cesser unilatéralement ses fonctions. Selon la jurisprudence constante du Conseil d'État (CE, 20 mars 1996, n° 143588 ; CE, 18 novembre 2011, n° 340510), l'agent privé unilatéralement d'activité avant l'échéance normale de son contrat a droit à la réparation intégrale du préjudice financier résultant de la perte de rémunération jusqu'au terme prévu."),
        ("2. Violation de l'Article 2 du contrat (Majoration contractuelle de 1,4 %) : ",
         "L'article 2 du contrat stipule expressément que la rémunération horaire est calculée sur la base du SMIC brut en vigueur majoré de 1,4 %, augmenté de 10 % d'indemnité compensatrice de congés payés. L'omission de cette majoration sur les 45 heures liquidées constitue un manquement contractuel ouvrant droit à rappel immédiat."),
        ("3. Inopposabilité de la « règle des 15 minutes » et temps de travail effectif (Art. L. 711-1 du CGFP) : ",
         "Le forfait officieux consistant à ne rémunérer que 15 minutes pour 1 heure de présence en cours ne figure pas au contrat et méconnaît les règles du temps de travail effectif passé sous subordination directe. La requalification intégrale des heures de présence physique sera expressément sollicitée devant la juridiction administrative en cas de contentieux au fond."),
        ("4. Rétention fautive des documents sociaux (Art. R. 1234-9 et L. 5424-1 du Code du travail) : ",
         "Le contrat ayant pris fin le 31 août 2026, l'Université a l'obligation légale d'ordre public de délivrer l'attestation France Travail, le certificat de travail et le reçu pour solde de tout compte. En refusant de les délivrer après plus de 8 mois de relances, l'Université commet une faute engageant sa responsabilité pour blocage injustifié des allocations chômage (CE, Ass., 13 novembre 2013, n° 357492).")
    ]
    for j_t, j_c in jur_items:
        p = doc.add_paragraph()
        r_t = p.add_run(j_t)
        r_t.bold = True
        r_t.font.size = Pt(9.5)
        r_t.font.name = "Arial"
        r_c = p.add_run(j_c)
        r_c.font.size = Pt(9.5)
        r_c.font.name = "Arial"
        p.paragraph_format.space_after = Pt(4)

    # Section III Table
    add_section_header("III. ÉTAT LIQUIDATIF DÉTAILLÉ DES CRÉANCES RÉCLAMÉES")
    table_calc = doc.add_table(rows=1, cols=3)
    table_calc.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_calc.autofit = False

    hdr_cells = table_calc.rows[0].cells
    hdr_titles = ['Poste de préjudice / Créance', 'Base de calcul légale / contractuelle', 'Montant réclamé']
    widths = [Inches(2.5), Inches(3.0), Inches(1.3)]
    for i, name in enumerate(hdr_titles):
        hdr_cells[i].width = widths[i]
        p = hdr_cells[i].paragraphs[0]
        r = p.add_run(name)
        r.bold = True
        r.font.size = Pt(9)
        r.font.name = "Arial"
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="E8EEF5"/>')
        hdr_cells[i]._tc.get_or_add_tcPr().append(shd)

    creances = [
        ('1. Régularisation majoration contractuelle 1,4%', 'Sur les 45 h liquidées à 11,88 € sans majoration (+ 10% CP)', '8,42 € brut'),
        ('2. Indemnité d\'interruption d\'activité soudaine', 'Manquement à l\'obligation d\'information préalable (arrêt fin janv. 2026)', '106,00 € brut'),
        ('3. Préjudice privation d\'activité jusqu\'au terme', 'Vacations non attribuées jusqu\'au 31/08/2026 pour motif budgétaire (base 100h)', '1 325,50 € brut'),
        ('4. Préjudice rétention documents sociaux', 'Faute de service privant des droits sociaux chômage (CE, 13 nov. 2013)', '600,00 € net'),
        ('5. Dommages-intérêts préjudice moral & financier', 'Résistance abusive, précarité imposée et 8 mois de silence administratif', '800,00 € net'),
        ('TOTAL GÉNÉRAL AMIABLE RÉCLAMÉ', 'Hors intérêts moratoires légaux et frais irrépétibles', '2 839,92 €')
    ]

    for item, base, mnt in creances:
        row = table_calc.add_row()
        c0, c1, c2 = row.cells
        c0.width, c1.width, c2.width = widths
        r0 = c0.paragraphs[0].add_run(item)
        r0.font.size = Pt(8.5)
        r0.font.name = "Arial"
        r1 = c1.paragraphs[0].add_run(base)
        r1.font.size = Pt(8.5)
        r1.font.name = "Arial"
        r2 = c2.paragraphs[0].add_run(mnt)
        r2.bold = True
        r2.font.size = Pt(9)
        r2.font.name = "Arial"
        if 'TOTAL' in item:
            r0.bold = True
            for c in (c0, c1, c2):
                shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F5E8E8"/>')
                c._tc.get_or_add_tcPr().append(shd)

    # Section IV
    add_section_header("IV. SOMMATION DE TRANSMISSION DES DOCUMENTS DE DÉPART")
    p_somm = doc.add_paragraph()
    r_somm = p_somm.add_run(
        "Par la présente, je vous somme de me délivrer sous un délai impératif de quinze (15) jours à compter de la réception du présent courrier :\n"
        "1. L'attestation employeur destinée à France Travail, dûment complétée, signée et télétransmise ;\n"
        "2. Le certificat de travail constatant la durée de mon contrat du 1er septembre 2025 au 31 août 2026 ;\n"
        "3. Le reçu pour solde de tout compte et les bulletins de paie de régularisation.\n\n"
        "À défaut d'exécution dans ce délai, une requête en référé mesures utiles (article L. 521-3 du Code de justice administrative) sera immédiatement introduite devant le Tribunal Administratif de Nancy afin de faire ordonner cette délivrance sous une astreinte financière de 50,00 € par jour de retard."
    )
    r_somm.font.size = Pt(9.5)
    r_somm.font.name = "Arial"
    p_somm.paragraph_format.space_after = Pt(8)

    # Section V
    add_section_header("V. CONCLUSIONS ET DÉLAI D'ACTION")
    p_ccl = doc.add_paragraph()
    r_ccl = p_ccl.add_run(
        "Soucieux de favoriser un règlement amiable, je reste disposé à formaliser le dénouement de ce litige par la signature d'un protocole d'accord transactionnel (articles 2044 et suivants du Code civil).\n\n"
        "À défaut d'accord transactionnel ou de règlement intégral des sommes réclamées sous un délai péremptoire de quinze (15) jours à réception de la présente :\n"
        "• Le contentieux indemnitaire sera réputé lié conformément à l'article R. 421-1 du Code de justice administrative ;\n"
        "• Une requête indemnitaire au fond ainsi qu'un référé-provision (article L. 521-4 du CJA) seront engagés sans autre préavis devant le Tribunal Administratif de Nancy ;\n"
        "• Les sommes réclamées porteront intérêts moratoires au taux légal à compter de la première présentation de la présente lettre, avec capitalisation annuelle (article 1343-2 du Code civil) ;\n"
        "• Une indemnité de 1 000,00 € sera expressément sollicitée au titre des frais irrépétibles (article L. 761-1 du CJA), et les agissements constatés seront signalés au Défenseur des Droits ainsi qu'aux fédérations syndicales étudiantes.\n\n"
        "Je vous prie d'agréer, Madame la Présidente, l'expression de ma considération distinguée.\n\n\n"
        "Jules REYMOND"
    )
    r_ccl.font.size = Pt(9.5)
    r_ccl.font.name = "Arial"
    p_ccl.paragraph_format.space_after = Pt(12)

    # Bordereau des pieces
    p_bdr = doc.add_paragraph()
    r_bdr_t = p_bdr.add_run("Bordereau des pièces justificatives jointes :\n")
    r_bdr_t.bold = True
    r_bdr_t.font.size = Pt(9)
    r_bdr_t.font.name = "Arial"
    r_bdr_c = p_bdr.add_run(
        "• Pièce n° 1 : Copie intégrale du Contrat de recrutement d'étudiant vacataire signé le 20/10/2025 (Réf. SIHAM UL0000219018).\n"
        "• Pièce n° 2 : Bulletins de paie ENSAP émis par l'Université de Lorraine (Janvier, Février et Mars 2026 liquidant 45h au total).\n"
        "• Pièce n° 3 : Copies des courriels adressés au Service Handicap (Mme Decker, Mme Marteau, Mme Duban) attestant des relances restées sans résolution.\n"
        "• Pièce n° 4 : Document officiel du Service Handicap : « A lire attentivement (à destination des étudiants pour la prise de notes) ».\n"
        "• Pièce n° 5 : Relevé d'identité bancaire (RIB) pour le versement des sommes dues."
    )
    r_bdr_c.italic = True
    r_bdr_c.font.size = Pt(8.5)
    r_bdr_c.font.name = "Arial"

    base_dir = os.path.dirname(os.path.abspath(__file__))
    docx_file = os.path.join(base_dir, "Mise_en_Demeure_Universite_Lorraine.docx")
    pdf_file = os.path.join(base_dir, "Mise_en_Demeure_Universite_Lorraine.pdf")
    mail_dir = os.path.join(base_dir, "DOSSIER_A_ENVOYER_PAR_MAIL")

    doc.save(docx_file)
    print(f"[OK] Document DOCX mis à jour : {docx_file}")

    # Conversion en PDF haute fidélité
    try:
        from docx2pdf import convert
        print("[*] Conversion automatique en PDF...")
        convert(docx_file, pdf_file)
        print(f"[OK] Document PDF généré : {pdf_file}")
    except Exception as e:
        print(f"[!] Avertissement conversion PDF : {e}")

    # Synchronisation dans le dossier prêt pour le courriel
    if os.path.isdir(mail_dir):
        if os.path.isfile(docx_file):
            shutil.copy2(docx_file, os.path.join(mail_dir, "00_LETTRE_Mise_en_Demeure_Universite_Lorraine.docx"))
        if os.path.isfile(pdf_file):
            shutil.copy2(pdf_file, os.path.join(mail_dir, "00_LETTRE_Mise_en_Demeure_Universite_Lorraine.pdf"))
        print("[OK] Fichiers DOCX et PDF synchronisés dans DOSSIER_A_ENVOYER_PAR_MAIL.")

if __name__ == '__main__':
    create_document()
