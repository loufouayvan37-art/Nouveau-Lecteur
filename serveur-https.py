#!/usr/bin/env python3
"""Serveur HTTPS local pour tester le scanner QR avec la caméra (ordinateur et téléphone)."""
import http.server, os, socket, ssl, subprocess, sys

PORT = 8443
os.chdir(os.path.dirname(os.path.abspath(__file__)))
CERT, CLE = "cert.pem", "cle.pem"

def ip_locale():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()

ip = ip_locale()
if not (os.path.exists(CERT) and os.path.exists(CLE)):
    try:
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "365",
                        "-keyout", CLE, "-out", CERT, "-subj", "/CN=localhost",
                        "-addext", f"subjectAltName=DNS:localhost,IP:127.0.0.1,IP:{ip}"],
                       check=True, capture_output=True)
    except (FileNotFoundError, subprocess.CalledProcessError):
        sys.exit("OpenSSL est requis pour créer le certificat (sous Windows : installez Git for Windows, qui l'inclut).")

contexte = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
contexte.load_cert_chain(CERT, CLE)
serveur = http.server.ThreadingHTTPServer(("0.0.0.0", PORT), http.server.SimpleHTTPRequestHandler)
serveur.socket = contexte.wrap_socket(serveur.socket, server_side=True)

print(f"Ordinateur : https://localhost:{PORT}/scanner-qr.html")
print(f"Téléphone  : https://{ip}:{PORT}/scanner-qr.html (même Wi-Fi)")
print("Le navigateur affichera un avertissement : choisissez « Avancé » puis « Continuer ». Ctrl+C pour arrêter.")
serveur.serve_forever()
