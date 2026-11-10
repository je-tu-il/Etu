# -*- coding: utf-8 -*-
"""Etu - Legal Dashboard Server
Serveur web interactif pour le dossier contentieux : Jules REYMOND c/ Université de Lorraine
"""
import os
import sys
import json
import socket
import mimetypes
import webbrowser
import subprocess
from threading import Timer
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, unquote

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

import core_engine

# Configuration journalisation fichier de secours
LOG_FILE = os.path.join(BASE_DIR, "server.log")

def log_debug(msg):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"{msg}\n")
    except Exception:
        pass

class DossierHTTPRequestHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format, *args):
        # Protégé contre sys.stdout == None sous pythonw
        try:
            msg = f"[{self.log_date_time_string()}] {self.command} {self.path} -> {args[1]}"
            if sys.stdout is not None:
                sys.stdout.write(msg + "\n")
                sys.stdout.flush()
        except Exception:
            pass

    def send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def send_data_response(self, data_bytes, content_type="application/json; charset=utf-8", status=200, disposition=None):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data_bytes)))
        if disposition:
            self.send_header("Content-Disposition", disposition)
        self.send_cors_headers()
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data_bytes)

    def do_HEAD(self):
        self.do_GET()

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_cors_headers()
        self.end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        # 0. Favicon (évite 404 dans les navigateurs)
        if path == "/favicon.ico":
            # SVG miniature d'une balance de justice
            svg_icon = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><text y=".9em" font-size="90">&#9878;</text></svg>'
            self.send_data_response(svg_icon, content_type="image/svg+xml")
            return

        # 1. Page d'accueil Dashboard
        if path in ("/", "/index.html"):
            index_path = os.path.join(BASE_DIR, "index.html")
            if os.path.isfile(index_path):
                with open(index_path, "rb") as f:
                    content = f.read()
                self.send_data_response(content, content_type="text/html; charset=utf-8")
            else:
                self.send_error(404, "Fichier index.html introuvable.")
            return

        # 2. API - Données complètes du dossier
        if path == "/api/dossier":
            data = core_engine.get_dossier_data()
            body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
            self.send_data_response(body, content_type="application/json; charset=utf-8")
            return

        # 3. API - Texte de la mise en demeure (Markdown)
        if path == "/api/document/md":
            md_path = os.path.join(BASE_DIR, "Mise_en_Demeure_Universite_Lorraine.md")
            if os.path.isfile(md_path):
                with open(md_path, "r", encoding="utf-8") as f:
                    content = f.read()
                body = json.dumps({"success": True, "content": content}, ensure_ascii=False).encode("utf-8")
                self.send_data_response(body)
            else:
                self.send_error(404, "Document Markdown introuvable.")
            return

        # 4. API - Stratégie avocat (Markdown)
        if path == "/api/strategy/md":
            strat_path = os.path.join(BASE_DIR, "Strategie_Avocat_et_Negociation.md")
            if os.path.isfile(strat_path):
                with open(strat_path, "r", encoding="utf-8") as f:
                    content = f.read()
                body = json.dumps({"success": True, "content": content}, ensure_ascii=False).encode("utf-8")
                self.send_data_response(body)
            else:
                self.send_error(404, "Guide de stratégie introuvable.")
            return

        # 5a. Téléchargement direct du .PDF
        if path == "/download/pdf":
            pdf_path = os.path.join(BASE_DIR, "Mise_en_Demeure_Universite_Lorraine.pdf")
            if not os.path.isfile(pdf_path):
                self.generate_docx_file()
            if os.path.isfile(pdf_path):
                with open(pdf_path, "rb") as f:
                    body = f.read()
                self.send_data_response(
                    body,
                    content_type="application/pdf",
                    disposition='inline; filename="Mise_en_Demeure_Universite_Lorraine.pdf"'
                )
            else:
                self.send_error(500, "Fichier PDF introuvable.")
            return

        # 5. Téléchargement direct du .DOCX
        if path == "/download/docx":
            docx_path = os.path.join(BASE_DIR, "Mise_en_Demeure_Universite_Lorraine.docx")
            if not os.path.isfile(docx_path):
                self.generate_docx_file()
            if os.path.isfile(docx_path):
                with open(docx_path, "rb") as f:
                    body = f.read()
                self.send_data_response(
                    body,
                    content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    disposition='attachment; filename="Mise_en_Demeure_Universite_Lorraine.docx"'
                )
            else:
                self.send_error(500, "Impossible de trouver ou générer le fichier .DOCX.")
            return

        # 6. Téléchargement direct du .MD
        if path == "/download/md":
            md_path = os.path.join(BASE_DIR, "Mise_en_Demeure_Universite_Lorraine.md")
            if os.path.isfile(md_path):
                with open(md_path, "rb") as f:
                    body = f.read()
                self.send_data_response(
                    body,
                    content_type="text/markdown; charset=utf-8",
                    disposition='attachment; filename="Mise_en_Demeure_Universite_Lorraine.md"'
                )
            else:
                self.send_error(404, "Fichier Markdown introuvable.")
            return

        # 7. Consultation des pièces justificatives (/pieces/<filename>)
        if path.startswith("/pieces/"):
            filename = unquote(path[len("/pieces/"):])
            # Sécurité anti path traversal
            if ".." in filename or filename.startswith("/") or filename.startswith("\\"):
                self.send_error(403, "Accès interdit.")
                return
            file_path = os.path.join(BASE_DIR, "Preneur de note", filename)
            if os.path.isfile(file_path):
                mime, _ = mimetypes.guess_type(file_path)
                if not mime:
                    mime = "application/octet-stream"
                with open(file_path, "rb") as f:
                    body = f.read()
                self.send_data_response(
                    body,
                    content_type=mime,
                    disposition=f'inline; filename="{os.path.basename(file_path)}"'
                )
            else:
                self.send_error(404, f"Pièce justificative non trouvée : {filename}")
            return

        # Fichiers statiques généraux éventuels
        local_path = os.path.join(BASE_DIR, path.lstrip("/"))
        if os.path.isfile(local_path) and os.path.abspath(local_path).startswith(BASE_DIR):
            mime, _ = mimetypes.guess_type(local_path)
            with open(local_path, "rb") as f:
                body = f.read()
            self.send_data_response(body, content_type=mime or "text/plain")
            return

        self.send_error(404, "Page ou ressource introuvable.")

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path

        # 1. Régénération du document .DOCX
        if path == "/api/generate-docx":
            success, msg = self.generate_docx_file()
            body = json.dumps({"success": success, "message": msg}, ensure_ascii=False).encode("utf-8")
            self.send_data_response(body, status=200 if success else 500)
            return

        # 1b. Ouverture directe du document PDF
        if path == "/api/open-pdf":
            pdf_path = os.path.join(BASE_DIR, "Mise_en_Demeure_Universite_Lorraine.pdf")
            if not os.path.isfile(pdf_path):
                self.generate_docx_file()
            try:
                if os.name == 'nt':
                    os.startfile(pdf_path)
                else:
                    subprocess.Popen(['xdg-open', pdf_path])
                res = {"success": True, "message": "Document PDF ouvert avec succès."}
            except Exception as e:
                res = {"success": False, "message": f"Erreur lors de l'ouverture : {str(e)}"}
            body = json.dumps(res, ensure_ascii=False).encode("utf-8")
            self.send_data_response(body)
            return

        # 2. Ouverture directe dans Microsoft Word (Windows)
        if path == "/api/open-word":
            docx_path = os.path.join(BASE_DIR, "Mise_en_Demeure_Universite_Lorraine.docx")
            if not os.path.isfile(docx_path):
                self.generate_docx_file()
            try:
                if os.name == 'nt':
                    os.startfile(docx_path)
                else:
                    subprocess.Popen(['xdg-open', docx_path])
                res = {"success": True, "message": "Document ouvert avec succès dans Word."}
            except Exception as e:
                res = {"success": False, "message": f"Erreur lors de l'ouverture : {str(e)}"}
            body = json.dumps(res, ensure_ascii=False).encode("utf-8")
            self.send_data_response(body)
            return

        # 2b. Ouverture du dossier des pièces pour le mail
        if path == "/api/open-folder":
            folder_path = os.path.join(BASE_DIR, "DOSSIER_A_ENVOYER_PAR_MAIL")
            try:
                if os.name == 'nt':
                    os.startfile(folder_path)
                else:
                    subprocess.Popen(['xdg-open', folder_path])
                res = {"success": True, "message": "Dossier ouvert dans l'explorateur."}
            except Exception as e:
                res = {"success": False, "message": f"Erreur lors de l'ouverture du dossier : {str(e)}"}
            body = json.dumps(res, ensure_ascii=False).encode("utf-8")
            self.send_data_response(body)
            return

        # 3. Recalcul dynamique des indemnités
        if path == "/api/calculate":
            content_length = int(self.headers.get("Content-Length", 0))
            body_bytes = self.rfile.read(content_length).decode("utf-8")
            try:
                params = json.loads(body_bytes) if body_bytes else {}
                paid_hours = float(params.get("paid_hours_liquidated", 45.0))
                smic = float(params.get("hourly_smic_brut", 11.88))
                maj = float(params.get("majoration_pct", 1.4))
                cdd_hours = float(params.get("cdd_expulsion_hours", 100.0))
                dmg_docs = float(params.get("damage_docs", 600.0))
                dmg_moral = float(params.get("damage_moral", 800.0))
                notif_date = params.get("notification_date", "2026-11-04")

                res_indemnities = core_engine.calculate_indemnities(
                    hourly_smic_brut=smic,
                    majoration_pct=maj,
                    paid_hours_liquidated=paid_hours,
                    cdd_expulsion_hours=cdd_hours,
                    damage_docs=dmg_docs,
                    damage_moral=dmg_moral
                )
                res_deadlines = core_engine.calculate_legal_deadlines(notif_date, 2)
                res = {
                    "success": True,
                    "indemnities": res_indemnities,
                    "deadlines": res_deadlines
                }
            except Exception as e:
                res = {"success": False, "error": str(e)}

            body = json.dumps(res, ensure_ascii=False).encode("utf-8")
            self.send_data_response(body)
            return

        self.send_error(404, "Action POST inconnue.")

    def generate_docx_file(self):
        try:
            venv_py = os.path.join(BASE_DIR, "venv", "Scripts", "python.exe")
            py_bin = venv_py if os.path.isfile(venv_py) else sys.executable
            script_path = os.path.join(BASE_DIR, "generate_docx.py")
            subprocess.run([py_bin, script_path], cwd=BASE_DIR, capture_output=True, text=True, check=True)
            return True, "Fichier Mise_en_Demeure_Universite_Lorraine.docx généré avec succès !"
        except Exception as e:
            return False, f"Erreur génération DOCX : {str(e)}"

class DualStackServer(ThreadingHTTPServer):
    address_family = socket.AF_INET6
    def server_bind(self):
        try:
            # Autorise IPv4 et IPv6 sur le même port (Dual-Stack)
            self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0)
        except Exception:
            pass
        super().server_bind()

def is_server_already_running(port=8088):
    import urllib.request
    for host in ("127.0.0.1", "localhost"):
        try:
            url = f"http://{host}:{port}/api/dossier"
            with urllib.request.urlopen(url, timeout=0.8) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            pass
    return False

def create_server(port=8088):
    # Essaye en priorité le serveur Dual-Stack (IPv4 + IPv6 ::1)
    try:
        server = DualStackServer(('::', port), DossierHTTPRequestHandler)
        log_debug(f"DualStackServer créé sur le port {port} (IPv4 + IPv6)")
        return server
    except Exception as e:
        log_debug(f"DualStackServer échoué ({e}), bascule sur IPv4 0.0.0.0")
        try:
            return ThreadingHTTPServer(('0.0.0.0', port), DossierHTTPRequestHandler)
        except Exception:
            return ThreadingHTTPServer(('127.0.0.1', port), DossierHTTPRequestHandler)

def find_available_port(start_port=8088, max_attempts=20):
    for port in range(start_port, start_port + max_attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(('127.0.0.1', port)) != 0:
                return port
    return start_port

def run_server(port=None):
    if port is None:
        if is_server_already_running(8088):
            log_debug("Serveur déjà actif sur le port 8088. Ouverture navigateur direct.")
            webbrowser.open("http://127.0.0.1:8088")
            return
        port = find_available_port(8088)

    try:
        httpd = create_server(port)
    except Exception as e:
        log_debug(f"Erreur fatale création serveur port {port}: {e}")
        return

    url = f"http://127.0.0.1:{port}"
    log_debug(f"Démarrage serveur HTTP sur {url}")

    if sys.stdout is not None:
        print("=" * 60)
        print(f"  DOSSIER CONTENTIEUX : Jules REYMOND c/ Université de Lorraine")
        print(f"  Serveur Web actif sur : {url}")
        print("=" * 60)
        print("[*] Ouverture automatique du navigateur dans 1 seconde...")

    # Ouvre 127.0.0.1 pour contourner tout conflit de résolution DNS localhost IPv6
    Timer(0.8, lambda: webbrowser.open(url)).start()

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        log_debug("Arrêt du serveur par KeyboardInterrupt.")
        httpd.server_close()
    except Exception as e:
        log_debug(f"Arrêt du serveur sur exception : {e}")
        httpd.server_close()

if __name__ == '__main__':
    port_arg = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else None
    run_server(port_arg)
