# launch.py
import subprocess
import sys
import os
import time
import webbrowser
import threading
import signal
import atexit
import venv
import platform

# Configuration
API_HOST = "127.0.0.1"
API_PORT = 8000
HTTP_HOST = "127.0.0.1"
HTTP_PORT = 8080

processes = []

def get_venv_python():
    """Retourne le chemin vers l'exécutable Python de l'environnement virtuel"""
    venv_dir = "venv"
    
    if platform.system() == "Windows":
        python_path = os.path.join(venv_dir, "Scripts", "python.exe")
        pip_path = os.path.join(venv_dir, "Scripts", "pip.exe")
    else:
        python_path = os.path.join(venv_dir, "bin", "python")
        pip_path = os.path.join(venv_dir, "bin", "pip")
    
    return python_path, pip_path

def setup_virtual_env():
    """Crée ou utilise un environnement virtuel existant"""
    print("=" * 50)
    print(" GESTION DE L'ENVIRONNEMENT VIRTUAL")
    print("=" * 50)
    
    venv_dir = "venv"
    python_path, pip_path = get_venv_python()
    
    # Vérifier si l'environnement virtuel existe déjà
    if os.path.exists(venv_dir) and os.path.exists(python_path):
        print(f" Environnement virtuel existant trouve dans '{venv_dir}'")
        return python_path, pip_path
    
    # Créer un nouvel environnement virtuel
    print(f" Creation d'un nouvel environnement virtuel dans '{venv_dir}'...")
    try:
        venv.create(venv_dir, with_pip=True)
        print(" Environnement virtuel cree avec succes !")
        return python_path, pip_path
    except Exception as e:
        print(f" ERREUR lors de la creation de l'environnement virtuel: {e}")
        return None, None

def install_requirements(python_path, pip_path):
    """Installe les dépendances dans l'environnement virtuel"""
    print("=" * 50)
    print(" INSTALLATION DES DEPENDANCES")
    print("=" * 50)
    
    # Vérifier si requirements.txt existe
    if not os.path.exists("requirements.txt"):
        print(" ERREUR: requirements.txt non trouve!")
        return False
    
    # Mettre à jour pip d'abord
    print(" Mise a jour de pip...")
    try:
        subprocess.check_call([python_path, "-m", "pip", "install", "--upgrade", "pip"])
    except:
        pass  # Ignorer les erreurs de mise à jour
    
    print(" Installation des packages depuis requirements.txt...")
    try:
        subprocess.check_call([pip_path, "install", "-r", "requirements.txt"])
        print(" Toutes les dependances sont installees !")
        return True
    except subprocess.CalledProcessError as e:
        print(f" ERREUR lors de l'installation: {e}")
        return False

def cleanup():
    """Nettoie les processus au démarrage"""
    print("\n Arret des serveurs...")
    for p in processes:
        if p.poll() is None:  # Si le processus tourne encore
            p.terminate()
            try:
                p.wait(timeout=3)
            except subprocess.TimeoutExpired:
                p.kill()
    print(" Serveurs arretes")

def launch_api_server(python_path):
    """Lance le serveur API avec l'environnement virtuel"""
    print(" Lancement du serveur API...")
    cmd = [
        python_path, "-m", "uvicorn",
        "api.app.server_mod:app",
        "--host", API_HOST,
        "--port", str(API_PORT),
        "--reload"
    ]
    
    # Pour Windows, utilise CREATE_NO_WINDOW pour eviter une fenetre separate
    if sys.platform == "win32":
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = subprocess.SW_HIDE
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, 
                                startupinfo=startupinfo, text=True)
    else:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    
    return proc

def launch_http_server(python_path):
    """Lance le serveur HTTP pour le HTML"""
    print(" Lancement du serveur HTTP...")
    cmd = [python_path, "-m", "http.server", str(HTTP_PORT)]
    
    if sys.platform == "win32":
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        startupinfo.wShowWindow = subprocess.SW_HIDE
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                startupinfo=startupinfo, text=True)
    else:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    
    return proc

def check_server(url, max_attempts=10):
    """Verifie si le serveur repond"""
    import urllib.request
    import urllib.error
    
    for i in range(max_attempts):
        try:
            response = urllib.request.urlopen(url, timeout=2)
            if response.getcode() == 200:
                return True
        except (urllib.error.URLError, Exception):
            pass
        print(f"   Attente du serveur... ({i+1}/{max_attempts})")
        time.sleep(1)
    return False

def main():
    print("=" * 50)
    print(" S-WITCH LAUNCHER")
    print("=" * 50)
    
    # 1. Configurer l'environnement virtuel
    python_path, pip_path = setup_virtual_env()
    if not python_path:
        print(" Erreur: impossible de configurer l'environnement virtuel")
        sys.exit(1)
    
    # 2. Installer les dépendances
    if not install_requirements(python_path, pip_path):
        print(" Erreur: impossible d'installer les dependances")
        sys.exit(1)
    
    # 3. Enregistre le nettoyage a la fermeture
    atexit.register(cleanup)
    
    # 4. Capture Ctrl+C
    def signal_handler(sig, frame):
        print("\n\n Arret demande...")
        cleanup()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    # 5. Lance le serveur API
    api_proc = launch_api_server(python_path)
    processes.append(api_proc)
    
    # 6. Attend que le serveur API soit pret
    print(f" Attente du serveur API sur http://{API_HOST}:{API_PORT}...")
    if not check_server(f"http://{API_HOST}:{API_PORT}"):
        print(" Le serveur API ne repond pas")
        cleanup()
        sys.exit(1)
    print(" Serveur API pret")
    
    # 7. Lance le serveur HTTP
    http_proc = launch_http_server(python_path)
    processes.append(http_proc)
    
    # 8. Attend que le serveur HTTP soit pret
    print(f" Attente du serveur HTTP sur http://{HTTP_HOST}:{HTTP_PORT}...")
    time.sleep(2)
    print(" Serveur HTTP pret")
    
    # 9. Ouvre le navigateur
    html_url = f"http://{HTTP_HOST}:{HTTP_PORT}/s_witch_interface.html"
    print(f"\n Ouverture du navigateur: {html_url}")
    webbrowser.open(html_url)
    
    print("\n" + "=" * 50)
    print(" TOUT EST PRET ")
    print("=" * 50)
    print(f" API: http://{API_HOST}:{API_PORT}/chat")
    print(f" HTML: {html_url}")
    print("\n Pour arreter: CTRL+C")
    print("=" * 50)
    
    # 10. Affiche les logs en temps reel
    try:
        while True:
            if api_proc.stdout:
                line = api_proc.stdout.readline()
                if line:
                    print(f"[API] {line.strip()}")
            
            if http_proc.stdout:
                line = http_proc.stdout.readline()
                if line:
                    print(f"[HTTP] {line.strip()}")
            
            time.sleep(0.1)
    except KeyboardInterrupt:
        pass
    finally:
        cleanup()

if __name__ == "__main__":
    main()