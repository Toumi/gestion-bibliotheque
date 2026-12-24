#Gestion d'une bibliothèque

Application python pour gérer une biblio

Prérequis : Python 3.9 ou supérieur.

#Auteurs

ingénierie logiciel

Toumi BouchentouF
## Exécution
 
    python -m bibliotheque.main
	
## Fonctionnalités
 
- Ajout et recherche de livres

- Recherche par titre, auteur et ISBN

## Contribuer
 
Consultez [CONTRIBUTING.md](CONTRIBUTING.md) avant d'ouvrir une pull request.

- Suppression d'un livre par ISBN
- Sauvegarde et chargement du 
- catalogue au format  JSON

« Tests » (pytest, pytest --cov=...) 
« Installation (développement) » (python -m venv .venv, activation, pip install -r requirements-dev.txt).

## Développement
 
Les commandes courantes passent par `make` (`make` seul affiche l'aide) :
 
    make install   # crée .venv et installe pytest, pytest-cov
    make test      # lance les tests
    make cov       # tests + couverture (rapport HTML dans htmlcov/)
    make check     # tests + seuil de couverture (80 % par défaut)
    make run       # lance le programme
    make clean     # supprime les fichiers générés
 
Tester sur plusieurs versions de Python : `tox` (ou `nox`).

## Installation
 
Depuis un paquet construit (`make build`) :
 
    pip install dist/gestion_bibliotheque-0.1.0-py3-none-any.whl
 
Pour développer (installation « éditable ») :
 
    pip install -e ".[dev]"
 
## Utilisation
 
    bibliotheque --version
    bibliotheque ajouter 978-2-07-036822-8 "La Peste" "Albert Camus"
    bibliotheque lister
 
## Versions
 
Le projet suit le versionnement sémantique. Le numéro est défini à un seul endroit,
`bibliotheque/__init__.py`. Chaque version est marquée par un tag annoté `vX.Y.Z`.

