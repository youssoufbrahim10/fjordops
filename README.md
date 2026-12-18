# ◆ FjordAI — Assistant documentaire intelligent

> Posez des questions en français à vos documents d'entreprise (procédures, manuels, politiques) et obtenez des réponses fiables **avec les sources citées**.

FjordAI est une application de **RAG** (*Retrieval-Augmented Generation*). Au lieu de laisser une IA « inventer » une réponse, le système retrouve d'abord les passages pertinents dans les documents de l'entreprise. L'IA répond ensuite **uniquement** à partir de ces passages et indique d'où vient chaque information.

**Cas d'usage :** un technicien d'usine demande « Quelle est la procédure de cadenassage de la salle des cuves ? » et obtient les étapes exactes, avec un lien vers la page du manuel.

---

## ✨ Fonctionnalités

- 📄 Téléversement de documents **PDF, Word, TXT et Markdown** (glisser-déposer)
- 🔎 **Recherche sémantique** avec PostgreSQL + pgvector (index HNSW) : on trouve le sens, pas seulement les mots-clés
- 🤖 Réponses générées par IA, **en français**, avec **citations cliquables** [1] [2] vers le passage et la page source
- 🎯 Filtrage de la recherche par document
- 🛡️ L'IA refuse de répondre si l'information n'est pas dans les documents (pas d'hallucination)
- 🔒 Les embeddings sont calculés **localement**, et l'option Ollama permet un fonctionnement **100 % hors ligne**
- 📊 Journal des questions (audit) et statistiques : nombre de passages, questions, temps de réponse moyen
- 🐳 Déploiement en une commande avec Docker, et **CI/CD** avec GitHub Actions

## 🏗️ Architecture

```
┌──────────────┐     /api      ┌────────────────────┐        ┌──────────────────────┐
│  React (Vite)│ ────────────▶ │  FastAPI (Python)  │ ─────▶ │ PostgreSQL + pgvector│
│  + Nginx     │ ◀──────────── │                    │ ◀───── │ documents / chunks / │
└──────────────┘               │  1. Extraction     │        │ query_logs           │
                               │  2. Découpage      │        └──────────────────────┘
                               │  3. Embeddings ────┼──▶ Modèle multilingue local (fastembed)
                               │  4. Recherche      │
                               │  5. Génération ────┼──▶ Claude API  ou  Ollama (local)
                               └────────────────────┘
```

**Ingestion d'un document :** extraction du texte page par page → découpage en passages d'environ 900 caractères qui se chevauchent → transformation en vecteurs de 384 dimensions → enregistrement dans PostgreSQL.

**Réponse à une question :** vectorisation de la question → recherche des 5 passages les plus proches (similarité cosinus) → construction d'un contexte numéroté → génération de la réponse avec citations → enregistrement dans le journal.

### Modèle de données

| Table        | Rôle                                   | Colonnes clés |
|--------------|----------------------------------------|---------------|
| `documents`  | Fichiers téléversés                    | `filename`, `n_pages`, `n_chunks`, `uploaded_at` |
| `chunks`     | Passages de texte et leur vecteur      | `document_id` (FK, cascade), `page`, `content`, `embedding vector(384)` |
| `query_logs` | Audit des questions et réponses        | `question`, `answer`, `sources` (JSON), `latency_ms` |

## 🧰 Technologies

| Couche        | Choix | Pourquoi |
|---------------|-------|----------|
| Backend       | Python 3.12, FastAPI, SQLAlchemy 2 | API rapide, typée, documentation Swagger automatique |
| Base de données | PostgreSQL 16 + pgvector | Données relationnelles **et** vectorielles dans une seule base fiable |
| Embeddings    | fastembed (`paraphrase-multilingual-MiniLM-L12-v2`) | Gratuit, local, bon en français |
| IA générative | Claude API ou Ollama | Interchangeable par configuration |
| Frontend      | React 18, Vite | Interface moderne et légère |
| DevOps        | Docker Compose, Nginx, GitHub Actions | Déploiement reproductible, tests automatiques |

## 🚀 Démarrage rapide

**Prérequis :** Docker Desktop.

```bash
git clone https://github.com/<ton-utilisateur>/fjordai.git
cd fjordai
cp .env.example .env        # puis ajoute ta clé API (ou configure Ollama)
docker compose up --build
```

- Application : http://localhost:8080
- Documentation de l'API (Swagger) : http://localhost:8000/docs

Des documents d'exemple sont fournis dans le dossier `exemples/`.

### Option 100 % gratuite et locale (Ollama)

1. Installer [Ollama](https://ollama.com), puis exécuter `ollama pull llama3.1`
2. Dans `.env`, décommenter le bloc « Option B »

### Développement sans Docker

```bash
# Base de données seulement
docker compose up db -d

# Backend
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
pip install -r requirements.txt
cp ../.env.example .env
uvicorn app.main:app --reload

# Frontend (autre terminal)
cd frontend
npm install
npm run dev        # http://localhost:5173
```

## 🔌 API

| Méthode | Route | Description |
|---------|-------|-------------|
| `GET`    | `/api/health` | État du service |
| `GET`    | `/api/documents` | Liste des documents |
| `POST`   | `/api/documents` | Téléverser et indexer un fichier (multipart) |
| `DELETE` | `/api/documents/{id}` | Supprimer un document et ses passages |
| `POST`   | `/api/ask` | `{ "question": "...", "document_ids": [1,2] }` → réponse et sources |
| `GET`    | `/api/stats` | Statistiques d'utilisation |

## ✅ Tests

```bash
cd backend && python -m pytest -v
```

Les tests couvrent le découpage (taille, chevauchement, couverture complète du texte, numéros de page), l'extraction et la construction du contexte. La CI GitHub Actions exécute les tests, compile l'interface et construit les images Docker à chaque *push*.

## 🗺️ Améliorations prévues

- [ ] Authentification et rôles (Azure AD / Entra ID)
- [ ] OCR pour les PDF numérisés
- [ ] Recherche hybride (vectorielle + plein texte PostgreSQL) et reclassement
- [ ] Réponses en continu (*streaming*)
- [ ] Évaluation automatique de la qualité des réponses
- [ ] Déploiement sur Azure Container Apps

## 👤 Auteur

**Brahim** — Diplômé en informatique, Saguenay (Québec)
LinkedIn : *ton lien ici*
