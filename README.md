# Identity Service

API d'authentification (inscription, connexion, déconnexion) avec **FastAPI**, **PostgreSQL**, **Redis** et **JWT**.

**Prérequis :** [Docker Desktop](https://www.docker.com/products/docker-desktop/) et Git. Rien d'autre à installer.

## Déployer

**1. Cloner le projet**

```bash
git clone https://github.com/TahaBourkkadiIdrissi/identity-service.git
cd identity-service
```

**2. Générer un secret JWT**

```bash
docker run --rm python:3.14-slim python -c "import secrets; print(secrets.token_hex(32))"
```

**3. Créer un fichier `.env` à la racine**

```env
JWT_SECRET=coller_ici_le_secret_genere
JWT_ALGORITHM=HS256
JWT_EXPIRATION=3600

POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=identity
POSTGRES_USER=identity
POSTGRES_PASSWORD=choisir_un_mot_de_passe

REDIS_HOST=redis
REDIS_PORT=6379
```

**4. Lancer**

```bash
docker compose up --build -d
docker compose ps
```

Les 3 conteneurs (`api`, `postgres`, `redis`) doivent être `healthy`.

## Tester

### Dans le navigateur

Ouvrir **http://localhost:8080/docs**, puis :

1. `POST /auth/signup` : créer un compte
2. `POST /auth/login` : copier l'`access_token`
3. Bouton **Authorize** : coller le token
4. `GET /auth/current` : afficher l'utilisateur connecté
5. `POST /auth/logout` : révoquer le token

### Dans PowerShell

```powershell
$api  = "http://localhost:8080"
$body = '{"email":"demo@example.com","password":"S3cure-Passw0rd"}'

Invoke-RestMethod "$api/health"
Invoke-RestMethod "$api/auth/signup" -Method Post -ContentType "application/json" -Body $body

$token = (Invoke-RestMethod "$api/auth/login" -Method Post -ContentType "application/json" -Body $body).access_token
$auth  = @{ Authorization = "Bearer $token" }

Invoke-RestMethod "$api/auth/current" -Headers $auth
Invoke-RestMethod "$api/auth/logout" -Method Post -Headers $auth
```

### Dans Bash (Linux, macOS, Git Bash)

```bash
API=http://localhost:8080
BODY='{"email":"demo@example.com","password":"S3cure-Passw0rd"}'

curl $API/health
curl -X POST $API/auth/signup -H "Content-Type: application/json" -d "$BODY"
curl -X POST $API/auth/login -H "Content-Type: application/json" -d "$BODY"

TOKEN=coller_ici_l_access_token

curl $API/auth/current -H "Authorization: Bearer $TOKEN"
curl -i -X POST $API/auth/logout -H "Authorization: Bearer $TOKEN"
```

### Dans VS Code

Tous les cas, erreurs comprises, sont dans [`identity/tests/auth.http`](identity/tests/auth.http) (extension **REST Client**).

## Endpoints

| Méthode | Route | Rôle | Succès | Erreurs |
|---|---|---|---|---|
| GET | `/health` | État de l'API, PostgreSQL et Redis | 200 | 503 |
| POST | `/auth/signup` | Créer un compte | 201 | 403, 409, 422 |
| POST | `/auth/login` | Obtenir un token | 200 | 401, 403, 422, 429 |
| GET | `/auth/current` | Utilisateur connecté | 200 | 401, 403 |
| POST | `/auth/logout` | Révoquer le token | 204 | 401 |

## Commandes utiles

| Action | Commande |
|---|---|
| Voir les logs | `docker compose logs -f api` |
| Ouvrir la base | `docker compose exec postgres sh -c 'psql -U $POSTGRES_USER -d $POSTGRES_DB'` |
| Arrêter (données conservées) | `docker compose down` |
| Tout supprimer, **données comprises** | `docker compose down -v` |

> Après un changement de `POSTGRES_DB`, `POSTGRES_USER` ou `POSTGRES_PASSWORD`, recréer la base avec `docker compose down -v`.
