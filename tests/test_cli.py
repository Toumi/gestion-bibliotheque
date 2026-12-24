import json
 
import pytest
 
from bibliotheque import __version__
from bibliotheque.cli import main
 
 
@pytest.fixture
def fichier(tmp_path):
    """Chemin d'un catalogue JSON temporaire (n'existe pas encore)."""
    return str(tmp_path / "catalogue.json")
 
 
def lancer(fichier, *args):
    return main(["-f", fichier, *args])
 
 
def test_version(capsys):
    with pytest.raises(SystemExit) as e:
        main(["--version"])
    assert e.value.code == 0
    assert __version__ in capsys.readouterr().out
 
 
def test_commande_obligatoire(capsys):
    with pytest.raises(SystemExit) as e:
        main([])
    assert e.value.code == 2
    assert "required" in capsys.readouterr().err
 
 
def test_lister_catalogue_vide(fichier, capsys):
    assert lancer(fichier, "lister") == 0
    assert "Catalogue vide." in capsys.readouterr().out
 
 
def test_ajouter_puis_lister(fichier, capsys):
    assert lancer(fichier, "ajouter", "1", "La Peste", "Albert Camus") == 0
    assert lancer(fichier, "lister") == 0
    sortie = capsys.readouterr().out
    assert "Livre ajouté : La Peste" in sortie
    assert "[+] La Peste par Albert Camus (ISBN 1)" in sortie
 
 
def test_ajouter_ecrit_le_json(fichier):
    lancer(fichier, "ajouter", "1", "La Peste", "Albert Camus")
    with open(fichier, encoding="utf-8") as f:
        assert json.load(f)[0]["titre"] == "La Peste"
 
 
def test_ajouter_isbn_en_double(fichier, capsys):
    lancer(fichier, "ajouter", "1", "La Peste", "Albert Camus")
    assert lancer(fichier, "ajouter", "1", "Autre", "Quelqu'un") == 1
    assert "ISBN déjà présent" in capsys.readouterr().err
 
 
@pytest.mark.parametrize(
    "option, valeur, attendu",
    [("--titre", "peste", 1), ("--titre", "zzz", 0), ("--auteur", "albert camus", 1)],
)
def test_rechercher(fichier, capsys, option, valeur, attendu):
    lancer(fichier, "ajouter", "1", "La Peste", "Albert Camus")
    capsys.readouterr()
    assert lancer(fichier, "rechercher", option, valeur) == 0
    assert f"{attendu} résultat(s)" in capsys.readouterr().out
 
 
def test_rechercher_exige_une_option(fichier):
    with pytest.raises(SystemExit) as e:
        lancer(fichier, "rechercher")
    assert e.value.code == 2
 
 
def test_emprunter_puis_rendre(fichier, capsys):
    lancer(fichier, "ajouter", "1", "La Peste", "Albert Camus")
    capsys.readouterr()
    assert lancer(fichier, "emprunter", "1") == 0
    assert "[-] La Peste" in capsys.readouterr().out
    assert lancer(fichier, "rendre", "1") == 0
    assert "[+] La Peste" in capsys.readouterr().out
 
 
def test_emprunter_deux_fois(fichier, capsys):
    lancer(fichier, "ajouter", "1", "La Peste", "Albert Camus")
    lancer(fichier, "emprunter", "1")
    capsys.readouterr()
    assert lancer(fichier, "emprunter", "1") == 1
    assert "déjà emprunté" in capsys.readouterr().err
 
 
@pytest.mark.parametrize("commande", ["emprunter", "rendre", "supprimer"])
def test_isbn_inconnu(fichier, capsys, commande):
    assert lancer(fichier, commande, "000") == 1
    assert "ISBN inconnu" in capsys.readouterr().err
 
 
def test_supprimer(fichier, capsys):
    lancer(fichier, "ajouter", "1", "La Peste", "Albert Camus")
    assert lancer(fichier, "supprimer", "1") == 0
    capsys.readouterr()
    lancer(fichier, "lister")
    assert "Catalogue vide." in capsys.readouterr().out
 
 
def test_exporter(fichier, tmp_path, capsys):
    lancer(fichier, "ajouter", "1", "La Peste", "Albert Camus")
    sortie = tmp_path / "export.csv"
    assert lancer(fichier, "exporter", str(sortie)) == 0
    assert sortie.read_text(encoding="utf-8").splitlines()[0] == "isbn,titre,auteur,disponible"
    assert "1 livre(s) exporté(s)" in capsys.readouterr().out
