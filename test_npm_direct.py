import subprocess
import sys
from pathlib import Path

def run_npm_command(command, cwd):
    """Exécute une commande npm et retourne le résultat."""
    try:
        process = subprocess.Popen(
            command,
            cwd=cwd,
            shell=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        stdout, stderr = process.communicate()
        return {
            "status": "success" if process.returncode == 0 else "error",
            "output": stdout,
            "error": stderr,
            "returncode": process.returncode
        }
    except Exception as e:
        return {
            "status": "error",
            "output": "",
            "error": str(e),
            "returncode": 1
        }

def main():
    # Chemin vers le projet Next.js
    project_path = Path("generated_output/generated_files").resolve()
    print(f"Démarrage des tests dans le répertoire: {project_path}")
    
    # 1. Installation des dépendances
    print("\n" + "="*50)
    print("1. Installation des dépendances (npm install)")
    print("="*50)
    
    result = run_npm_command("npm install", project_path)
    
    print("\nRésultat de l'installation:")
    print(f"- Statut: {result['status'].upper()}")
    print(f"- Code de sortie: {result['returncode']}")
    
    if result["status"] == "success":
        print("✓ Les dépendances ont été installées avec succès")
    
    if result["error"]:
        print("\nMessages d'erreur:")
        print(result["error"])
    
    # 2. Démarrage du serveur de développement
    print("\n" + "="*50)
    print("2. Démarrage du serveur de développement (npm run dev)")
    print("="*50)
    print("Le serveur va démarrer. Appuyez sur Ctrl+C pour l'arrêter.")
    
    try:
        process = subprocess.Popen(
            "npm run dev",
            cwd=project_path,
            shell=True
        )
        process.wait()
    except KeyboardInterrupt:
        print("\nArrêt du serveur...")
        process.terminate()
    except Exception as e:
        print(f"\nUne erreur s'est produite: {str(e)}")
        if process:
            process.terminate()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nTest interrompu par l'utilisateur.")
    except Exception as e:
        print(f"\nErreur inattendue: {str(e)}")
        sys.exit(1)
