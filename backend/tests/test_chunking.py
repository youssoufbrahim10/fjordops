import pytest

from app.services.chunking import chunk_pages, split_text
from app.services.extraction import Page, UnsupportedFileError, extract_pages
from app.services.rag import RetrievedChunk, build_context


def test_texte_court_un_seul_morceau():
    assert split_text("Bonjour Saguenay.", 900, 150) == ["Bonjour Saguenay."]


def test_texte_vide():
    assert split_text("   ", 900, 150) == []


def test_morceaux_respectent_la_taille():
    texte = " ".join(f"Phrase numéro {i} sur la sécurité de l'usine." for i in range(300))
    morceaux = split_text(texte, 500, 100)
    assert len(morceaux) > 1
    assert all(len(m) <= 500 for m in morceaux)


def test_chevauchement_conserve_le_contexte():
    texte = " ".join(f"mot{i}" for i in range(400))
    morceaux = split_text(texte, 300, 80)
    # La fin d'un morceau doit se retrouver au début du suivant
    dernier_mot = morceaux[0].split()[-1]
    assert dernier_mot in morceaux[1]


def test_tout_le_texte_est_couvert():
    mots = [f"m{i}" for i in range(500)]
    morceaux = split_text(" ".join(mots), 250, 50)
    retrouves = set(" ".join(morceaux).split())
    assert set(mots) <= retrouves


def test_overlap_invalide():
    with pytest.raises(ValueError):
        split_text("abc", 100, 100)


def test_numero_de_page_conserve():
    pages = [Page(1, "Page un. " * 50), Page(2, "Page deux. " * 50)]
    chunks = chunk_pages(pages, 200, 40)
    assert {c.page for c in chunks} == {1, 2}
    assert [c.index for c in chunks] == list(range(len(chunks)))


def test_extraction_txt():
    pages = extract_pages("procedure.txt", "Étape 1 : porter les gants.".encode())
    assert pages[0].text == "Étape 1 : porter les gants."


def test_format_non_supporte():
    with pytest.raises(UnsupportedFileError):
        extract_pages("image.png", b"...")


def test_contexte_contient_les_numeros_de_source():
    ctx = build_context([RetrievedChunk(1, 7, "guide.pdf", 3, "Contenu", 0.9)])
    assert 'numero="1"' in ctx and 'source="guide.pdf"' in ctx and 'page="3"' in ctx
