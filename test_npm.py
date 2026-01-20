import sys
import time
from pathlib import Path
from app.repo_tools import run_npm_commands

def print_step(step):
    print("\n" + "="*50)
    print(f" ÉTAPE: {step}")
    print("="*50)

def main():
    # Chemin vers le projet Node.js
    project_path = Path("generated_output/generated_files").resolve()
    print(f"Démarrage des tests dans le répertoire: {project_path}")
    
    # 1. Installation des dépendances
    print_step("1. Installation des dépendances (npm install)")
    result = run_npm_commands("install", project_path)
    
    print("\nRésultat de l'installation:")
    print(f"- Statut: {result['status'].upper()}")
    
    if result["status"] == "success":
        print("✓ Les dépendances ont été installées avec succès")
    
    if result["error"]:
        print("\nMessages d'erreur:")
        print(result["error"])
    
    # 2. Démarrage du serveur de développement
    print_step("2. Démarrage du serveur de développement (npm run dev)")
    print("Le serveur va démarrer. Appuyez sur Ctrl+C pour l'arrêter.")
    
    try:
        # On utilise un timeout de 10 secondes pour la démonstration
        result = run_npm_commands("dev", project_path)
        
        print("\nSortie du serveur:")
        print(result["output"][-500:])  # Affiche les 500 derniers caractères
        
        if result["error"]:
            print("\nErreurs rencontrées:")
            print(result["error"])
            
    except KeyboardInterrupt:
        print("\nArrêt du serveur...")
    except Exception as e:
        print(f"\nUne erreur s'est produite: {str(e)}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nTest interrompu par l'utilisateur.")
    except Exception as e:
        print(f"\nErreur inattendue: {str(e)}")
        sys.exit(1)
