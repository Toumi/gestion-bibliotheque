"""Interface en ligne de commande : commande `bibliotheque`."""
import argparse
import sys
from pathlib import Path

from bibliotheque import __version__
from bibliotheque.catalogue import Bibliotheque
from bibliotheque.export import exporter_csv
from bibliotheque.livre import Livre
from bibliotheque.persistance import charger_json, sauvegarder_json

FICHIER_PAR_DEFAUT = "catalogue.json"


def creer_parser():
    """Construit l'analyseur d'arguments et ses sous-commandes."""
    parser = argparse.ArgumentParser(
        prog="bibliotheque", description="Gestion d'un catalogue de livres."
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument(
        "-f", "--fichier", default=FICHIER_PAR_DEFAUT,
        help=f"fichier JSON du catalogue (défaut : {FICHIER_PAR_DEFAUT})",
    )
    sous = parser.add_subparsers(dest="commande", required=True)

    p = sous.add_parser("ajouter", help="ajoute un livre")
    p.add_argument("isbn")
    p.add_argument("titre")
    p.add_argument("auteur")

    sous.add_parser("lister", help="liste tous les livres")

    p = sous.add_parser("rechercher", help="recherche par titre ou par auteur")
    groupe = p.add_mutually_exclusive_group(required=True)
    groupe.add_argument("--titre", help="mot contenu dans le titre")
    groupe.add_argument("--auteur", help="nom exact de l'auteur")

    for nom, aide in (("emprunter", "emprunte un livre"),
                      ("rendre", "rend un livre"),
                      ("supprimer", "supprime un livre")):
        p = sous.add_parser(nom, help=aide)
        p.add_argument("isbn")

    p = sous.add_parser("exporter", help="exporte le catalogue au format CSV")
    p.add_argument("sortie", help="fichier CSV à écrire")
    return parser


def _charger(chemin):
    """Charge le catalogue, ou en crée un vide si le fichier n'existe pas."""
    if Path(chemin).exists():
        return charger_json(chemin)
    return Bibliotheque()


def _erreur(message):
    print(f"Erreur : {message}", file=sys.stderr)
    return 1


def main(argv=None):
    """Point d'entrée. Retourne le code de sortie (0 : succès)."""
    args = creer_parser().parse_args(argv)
    biblio = _charger(args.fichier)

    if args.commande == "ajouter":
        if biblio.rechercher_par_isbn(args.isbn) is not None:
            return _erreur(f"ISBN déjà présent : {args.isbn}")
        biblio.ajouter(Livre(args.isbn, args.titre, args.auteur))
        sauvegarder_json(biblio, args.fichier)
        print(f"Livre ajouté : {args.titre}")

    elif args.commande == "lister":
        if len(biblio) == 0:
            print("Catalogue vide.")
        for livre in biblio.livres:
            print(livre)

    elif args.commande == "rechercher":
        if args.titre is not None:
            trouves = biblio.rechercher_par_titre(args.titre)
        else:
            trouves = biblio.rechercher_par_auteur(args.auteur)
        for livre in trouves:
            print(livre)
        print(f"{len(trouves)} résultat(s)")

    elif args.commande in ("emprunter", "rendre"):
        livre = biblio.rechercher_par_isbn(args.isbn)
        if livre is None:
            return _erreur(f"ISBN inconnu : {args.isbn}")
        try:
            livre.emprunter() if args.commande == "emprunter" else livre.rendre()
        except ValueError as e:
            return _erreur(str(e))
        sauvegarder_json(biblio, args.fichier)
        print(livre)

    elif args.commande == "supprimer":
        if not biblio.supprimer(args.isbn):
            return _erreur(f"ISBN inconnu : {args.isbn}")
        sauvegarder_json(biblio, args.fichier)
        print(f"Livre supprimé : {args.isbn}")

    elif args.commande == "exporter":
        exporter_csv(biblio, args.sortie)
        print(f"{len(biblio)} livre(s) exporté(s) vers {args.sortie}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
