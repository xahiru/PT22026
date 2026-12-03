# MovieMind — Technical Report Code Extraction

This document records source code that is actually present in the repository and is suitable for use in an academic technical report. It does not describe planned features as implemented features.

## 1. Project Architecture Overview

The repository contains a full-stack MovieMind application:

- **Machine learning:** `MovieMind/ML/notebooks/MovieMind.ipynb`, implemented with Python, NumPy, pandas, scikit-learn, and PyTorch.
- **Backend:** FastAPI application in `MovieMind/backend/app/`, with SQLAlchemy models and repositories, Alembic migrations, Pydantic schemas, JWT refresh/access authentication, and PyTorch model inference.
- **Database:** PostgreSQL is the configured database. SQLAlchemy/Alembic is the implemented persistence mechanism; no Prisma schema or Prisma package is present in the repository.
- **Frontend:** React 19 and TypeScript 5 in `MovieMind/frontend/src/`, using Vite, React Router, TanStack Query, Axios, and React Hook Form.
- **Tests:** Backend unit/integration/model tests and frontend Vitest/Playwright tests are included.

The implemented integration is: React frontend → Axios API client → FastAPI route → repository/service/ML strategy → SQLAlchemy/PostgreSQL and/or loaded NCF checkpoint → JSON response.

## 2. Machine Learning Implementation

### Listing 1 — Dataset Download and Loading
**Component:** Machine Learning

**Source file:** `MovieMind/ML/notebooks/MovieMind.ipynb`

**Source location:** Notebook cell 4

**Purpose:** Download and extract the MovieLens Latest Small dataset, then load ratings and movie metadata with pandas.

**Code:**

```python
DATASET_URL = 'https://files.grouplens.org/datasets/movielens/ml-latest-small.zip'
DATA_DIR = '/content/movielens_data'
ZIP_PATH = '/content/ml-latest-small.zip'

if not os.path.exists(os.path.join(DATA_DIR, 'ratings.csv')):
    urllib.request.urlretrieve(DATASET_URL, ZIP_PATH)
    os.makedirs(DATA_DIR, exist_ok=True)
    with zipfile.ZipFile(ZIP_PATH, 'r') as zip_ref:
        zip_ref.extractall('/content')
    extracted_dir = '/content/ml-latest-small'
    os.replace(extracted_dir, DATA_DIR)

ratings_path = os.path.join(DATA_DIR, 'ratings.csv')
movies_path = os.path.join(DATA_DIR, 'movies.csv')

ratings_df = pd.read_csv(ratings_path)
movies_df = pd.read_csv(movies_path)

print('Ratings shape:', ratings_df.shape)
print('Movies shape:', movies_df.shape)
print('Unique users:', ratings_df['userId'].nunique())
print('Unique movies rated:', ratings_df['movieId'].nunique())
print('Rating range:', ratings_df['rating'].min(), 'to', ratings_df['rating'].max())
```

**Technical explanation:** The cell obtains MovieLens data only when local extracted ratings are not already present. It identifies two tabular sources and reports dataset cardinality, identity coverage, and the observed rating scale. Google Colab and `/content` are used as the execution environment.

**Importance in the report:** Demonstrates data acquisition and reproducible loading for a recommendation dataset.

**Recommended report location:** Chapter 4 — Implementation, Section 4.1 — Dataset Acquisition and Preparation.

### Listing 2 — ID Mapping, Dataset Splitting, and PyTorch Dataset
**Component:** Machine Learning

**Source file:** `MovieMind/ML/notebooks/MovieMind.ipynb`

**Source location:** Notebook cells 6–7

**Purpose:** Convert original user/movie identifiers to contiguous embedding indices and create train, validation, and test data loaders.

**Code:**

```python
user_ids = sorted(ratings_df['userId'].unique().tolist())
movie_ids = sorted(ratings_df['movieId'].unique().tolist())

user_to_idx = {int(raw_id): idx for idx, raw_id in enumerate(user_ids)}
movie_to_idx = {int(raw_id): idx for idx, raw_id in enumerate(movie_ids)}

ratings_df['user_idx'] = ratings_df['userId'].map(user_to_idx).astype(np.int64)
ratings_df['movie_idx'] = ratings_df['movieId'].map(movie_to_idx).astype(np.int64)

train_df, temp_df = train_test_split(
    ratings_df, test_size=0.20, random_state=SEED
)
val_df, test_df = train_test_split(
    temp_df, test_size=0.50, random_state=SEED
)

class RatingsDataset(Dataset):
    def __init__(self, frame):
        self.users = torch.tensor(frame['user_idx'].to_numpy(), dtype=torch.long)
        self.movies = torch.tensor(frame['movie_idx'].to_numpy(), dtype=torch.long)
        self.ratings = torch.tensor(frame['rating'].to_numpy(), dtype=torch.float32)

    def __getitem__(self, index):
        return self.users[index], self.movies[index], self.ratings[index]

    def __len__(self):
        return len(self.ratings)
```

**Technical explanation:** The mappings make sparse MovieLens IDs valid for PyTorch embedding tables. The interaction data is divided 80% train and 10% validation/10% test by a two-stage split. `RatingsDataset` supplies integer tensors and floating-point ratings to batched loaders.

**Importance in the report:** This is one of the central implementation mechanisms connecting raw data to learnable embedding representations.

**Recommended report location:** Chapter 4 — Implementation, Section 4.2 — Data Encoding and Data Splitting.

### Listing 3 — Neural Collaborative Filtering Architecture
**Component:** Machine Learning

**Source file:** `MovieMind/ML/notebooks/MovieMind.ipynb`

**Source location:** Notebook cell 9

**Purpose:** Define the NCF model with generalized-matrix-factorization and multilayer-perceptron branches.

**Code:**

```python
class MovieMindNCF(nn.Module):
    def __init__(
        self,
        num_users: int,
        num_movies: int,
        embedding_dim: int = 32,
        mlp_hidden_dims=(128, 64, 32),
        dropout: float = 0.10
    ):
        super().__init__()
        self.user_gmf = nn.Embedding(num_users, embedding_dim)
        self.movie_gmf = nn.Embedding(num_movies, embedding_dim)
        self.user_mlp = nn.Embedding(num_users, embedding_dim)
        self.movie_mlp = nn.Embedding(num_movies, embedding_dim)

        layers = []
        input_dim = embedding_dim * 2
        for hidden_dim in mlp_hidden_dims:
            layers.extend([
                nn.Linear(input_dim, hidden_dim),
                nn.ReLU(),
                nn.Dropout(dropout)
            ])
            input_dim = hidden_dim
        self.mlp = nn.Sequential(*layers)
        self.output = nn.Linear(embedding_dim + input_dim, 1)

    def forward(self, user_indices, movie_indices):
        gmf_vector = self.user_gmf(user_indices) * self.movie_gmf(movie_indices)
        mlp_vector = self.mlp(torch.cat([
            self.user_mlp(user_indices),
            self.movie_mlp(movie_indices)
        ], dim=1))
        combined = torch.cat([gmf_vector, mlp_vector], dim=1)
        return self.output(combined).squeeze(1)
```

**Technical explanation:** The model maintains separate GMF and MLP embeddings for users and movies. GMF performs element-wise interaction, while the MLP concatenates embeddings and learns nonlinear feature combinations. The final linear layer joins both representations and produces one scalar rating.

**Importance in the report:** This is the principal machine-learning architecture and demonstrates user/movie embedding, hybrid latent interaction, nonlinear learning, and forward propagation.

**Recommended report location:** Chapter 4 — Implementation, Section 4.3 — Neural Collaborative Filtering Architecture.

### Listing 4 — Training Loop, Loss, Early Stopping, and Optimizer
**Component:** Machine Learning

**Source file:** `MovieMind/ML/notebooks/MovieMind.ipynb`

**Source location:** Notebook cell 10

**Purpose:** Configure MSE/Adam training and retain the best validation-RMSE model state.

**Code:**

```python
EPOCHS = 20
LEARNING_RATE = 1e-3
WEIGHT_DECAY = 1e-6
PATIENCE = 4

criterion = nn.MSELoss()
optimizer = torch.optim.Adam(
    model.parameters(), lr=LEARNING_RATE, weight_decay=WEIGHT_DECAY
)

for epoch in range(1, EPOCHS + 1):
    model.train()
    running_loss = 0.0
    total_examples = 0

    for users, movies, ratings in train_loader:
        users = users.to(DEVICE)
        movies = movies.to(DEVICE)
        ratings = ratings.to(DEVICE)

        optimizer.zero_grad()
        predictions = model(users, movies)
        loss = criterion(predictions, ratings)
        loss.backward()
        optimizer.step()

        running_loss += loss.item() * len(ratings)
        total_examples += len(ratings)

    val_rmse, val_mae = evaluate(model, val_loader)
    if val_rmse < best_val_rmse:
        best_val_rmse = val_rmse
        best_state = copy.deepcopy(model.state_dict())
        epochs_without_improvement = 0
    else:
        epochs_without_improvement += 1
        if epochs_without_improvement >= PATIENCE:
            print('Early stopping triggered.')
            break

model.load_state_dict(best_state)
```

**Technical explanation:** The loop performs standard stochastic gradient optimization over batches. MSE supplies the differentiable training objective; Adam updates parameters with a small L2 weight-decay term. Validation RMSE is monitored, the best state is cloned, and training stops after four validation checks without improvement.

**Importance in the report:** Demonstrates training procedure, optimizer selection, overfitting control, and model checkpoint selection.

**Recommended report location:** Chapter 4 — Implementation, Section 4.4 — Training Procedure.

### Listing 5 — Evaluation with RMSE and MAE
**Component:** Machine Learning

**Source file:** `MovieMind/ML/notebooks/MovieMind.ipynb`

**Source location:** Notebook cell 10 for `evaluate()` and cell 13 for test evaluation

**Purpose:** Clamp predicted ratings to the valid rating scale and calculate RMSE and MAE.

**Code:**

```python
def evaluate(model, loader):
    model.eval()
    actuals, predictions = [], []

    with torch.no_grad():
        for users, movies, ratings in loader:
            users = users.to(DEVICE)
            movies = movies.to(DEVICE)
            preds = model(users, movies)
            preds = torch.clamp(preds, min=0.5, max=5.0)

            predictions.extend(preds.cpu().numpy().tolist())
            actuals.extend(ratings.numpy().tolist())

    rmse = mean_squared_error(actuals, predictions) ** 0.5
    mae = mean_absolute_error(actuals, predictions)
    return float(rmse), float(mae)

test_rmse, test_mae = evaluate(model, test_loader)
print(f'Test RMSE: {test_rmse:.4f}')
print(f'Test MAE:  {test_mae:.4f}')
```

**Technical explanation:** Evaluation uses held-out data, disables gradient calculation, constrains predictions to MovieLens's 0.5–5.0 scale, and compares predicted and observed ratings using RMSE and MAE.

**Importance in the report:** Provides a verifiable quantitative evaluation method for the recommender.

**Recommended report location:** Chapter 5 — Results and Evaluation, Section 5.1 — Model Metrics.

### Listing 6 — Recommendation Generation
**Component:** Machine Learning

**Source file:** `MovieMind/ML/notebooks/MovieMind.ipynb`

**Source location:** Notebook cell 14

**Purpose:** Score unseen movies for a known MovieLens user and rank the highest predictions.

**Code:**

```python
def recommend_for_movielens_user(raw_user_id, top_k=10):
    raw_user_id = int(raw_user_id)
    if raw_user_id not in user_to_idx:
        raise ValueError(f'Unknown MovieLens user ID {raw_user_id}.')

    user_idx = user_to_idx[raw_user_id]
    already_rated = rated_movie_ids_by_user.get(raw_user_id, set())

    candidate_movie_ids = [
        raw_id for raw_id in movie_ids if raw_id not in already_rated
    ]
    candidate_indices = [movie_to_idx[mid] for mid in candidate_movie_ids]

    model.eval()
    with torch.no_grad():
        users_tensor = torch.full(
            (len(candidate_indices),), user_idx,
            dtype=torch.long, device=DEVICE
        )
        movies_tensor = torch.tensor(candidate_indices, dtype=torch.long)
        scores = torch.clamp(model(users_tensor, movies_tensor), 0.5, 5.0)

    result = pd.DataFrame({
        'movieId': candidate_movie_ids,
        'predicted_rating': scores.cpu().numpy()
    }).merge(movies_df, on='movieId', how='left')

    return result.sort_values('predicted_rating', ascending=False).head(top_k)
```

**Technical explanation:** The notebook excludes movies already rated by the target user, constructs one tensor batch containing all candidate user/movie pairs, predicts ratings, clamps the values, merges titles, and ranks candidates.

**Importance in the report:** Connects the trained model to an actual recommendation workflow rather than only rating prediction.

**Recommended report location:** Chapter 4 — Implementation, Section 4.5 — Recommendation Generation.

### Listing 7 — Artifact Export
**Component:** Machine Learning

**Source file:** `MovieMind/ML/notebooks/MovieMind.ipynb`

**Source location:** Notebook cells 16–19

**Purpose:** Export the trained state, model configuration, ID mappings, movie metadata, metrics, architecture, and a ZIP archive.

**Code:**

```python
checkpoint_path = os.path.join(ARTIFACT_DIR, 'moviemind_ncf.pt')
torch.save(
    {key: value.detach().cpu() for key, value in model.state_dict().items()},
    checkpoint_path
)

model_config = {
    'model_name': 'MovieMindNCF',
    'model_version': '1.0.0',
    'framework': 'PyTorch',
    'num_users': NUM_USERS,
    'num_movies': NUM_MOVIES,
    'embedding_dim': EMBEDDING_DIM,
    'mlp_hidden_dims': MLP_HIDDEN_DIMS,
    'dropout': DROPOUT,
    'rating_min': 0.5,
    'rating_max': 5.0,
    'dataset': 'MovieLens Latest Small',
    'seed': SEED
}

with open(os.path.join(ARTIFACT_DIR, 'model_config.json'), 'w') as f:
    json.dump(model_config, f, indent=2)

with open(os.path.join(ARTIFACT_DIR, 'user_mapping.json'), 'w') as f:
    json.dump({str(k): int(v) for k, v in user_to_idx.items()}, f)

with open(os.path.join(ARTIFACT_DIR, 'movie_mapping.json'), 'w') as f:
    json.dump({str(k): int(v) for k, v in movie_to_idx.items()}, f)
```

**Technical explanation:** Export separates model tensors from the metadata required to recreate and apply the model. The mappings preserve the relationship between raw MovieLens IDs and embedding indices.

**Importance in the report:** Demonstrates offline training and portable deployment artifact creation.

**Recommended report location:** Chapter 4 — Implementation, Section 4.6 — Model Export and Deployment Preparation.

### Listing 8 — Checkpoint Reload Verification
**Component:** Machine Learning

**Source file:** `MovieMind/ML/notebooks/MovieMind.ipynb`

**Source location:** Notebook cell 18

**Purpose:** Rebuild the model from exported metadata and verify that reloaded checkpoint predictions match the trained model.

**Code:**

```python
reloaded_model = MovieMindNCF(
    num_users=saved_config['num_users'],
    num_movies=saved_config['num_movies'],
    embedding_dim=saved_config['embedding_dim'],
    mlp_hidden_dims=tuple(saved_config['mlp_hidden_dims']),
    dropout=saved_config['dropout']
).to(DEVICE)

reloaded_state = torch.load(
    os.path.join(ARTIFACT_DIR, 'moviemind_ncf.pt'),
    map_location=DEVICE,
    weights_only=True
)
reloaded_model.load_state_dict(reloaded_state)
reloaded_model.eval()

with torch.no_grad():
    original_prediction = model(u, m).item()
    reloaded_prediction = reloaded_model(u, m).item()

assert abs(original_prediction - reloaded_prediction) < 1e-5
print('Checkpoint reload verification passed.')
```

**Technical explanation:** This is a serialization sanity check: the architecture and configuration are reconstructed, the checkpoint is loaded, and a sample pair is scored through both versions.

**Importance in the report:** Demonstrates that the exported artifact is internally consistent and usable for deployment.

**Recommended report location:** Chapter 4 — Implementation, Section 4.7 — Artifact Validation.

## 3. Backend Implementation

### Listing 9 — FastAPI Application Initialization
**Component:** Backend

**Source file:** `MovieMind/backend/app/main.py`

**Source location:** `lifespan` line 34 and `create_app` line 42

**Purpose:** Configure middleware, load the ML model once at startup, register exception handlers, and mount versioned API routes.

**Code:**

```python
@asynccontextmanager
async def lifespan(_: FastAPI):
    logger.info("startup app=%s env=%s", settings.APP_NAME, settings.APP_ENV)
    model_service.load_model_once()
    yield
    logger.info("shutdown")

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        openapi_url="/openapi.json" if not settings.is_production else None,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "Accept", "Origin",
                       "X-Requested-With", "X-CSRF-Token"],
        max_age=600,
    )
    register_exception_handlers(app)
    app.include_router(api_router, prefix=settings.API_V1_PREFIX)
    return app
```

**Technical explanation:** Startup attempts to load the model, but does not make its failure a silent fallback. The app disables documentation in production, uses explicit CORS origins, adds request hardening middleware, and exposes `/api/v1` routes.

**Importance in the report:** Provides the backend composition root and startup/integration behavior.

**Recommended report location:** Chapter 4 — Implementation, Section 4.8 — FastAPI Application Structure.

### Listing 10 — Validated Artifact Loading
**Component:** Backend

**Source file:** `MovieMind/backend/app/ml/model_loader.py`

**Source location:** `_load_checkpoint` line 115 and `load_model` line 129

**Purpose:** Safely reconstruct and validate the NCF checkpoint and mapping metadata.

**Code:**

```python
state = torch.load(path, map_location="cpu", weights_only=True)

model = MovieMindNCF(
    num_users=num_users,
    num_movies=num_movies,
    embedding_dim=config["embedding_dim"],
    mlp_hidden_dims=tuple(config["mlp_hidden_dims"]),
    dropout=float(config["dropout"]),
)

expected = set(model.state_dict().keys())
actual = set(state.keys())
if actual != expected:
    raise ModelArtifactError("Checkpoint does not match model architecture")

model.load_state_dict(state)
model.to(device)
model.eval()
```

**Technical explanation:** The backend loads the checkpoint onto CPU or configured device using PyTorch's restricted `weights_only=True` option, recreates the architecture from JSON metadata, and verifies exact state-key compatibility before inference.

**Importance in the report:** Demonstrates secure and reliable model deployment rather than trusting an opaque serialized object.

**Recommended report location:** Chapter 4 — Implementation, Section 4.9 — Backend Model Loading and Validation.

### Listing 11 — Batched NCF Inference
**Component:** Backend

**Source file:** `MovieMind/backend/app/ml/recommenders/ncf_recommender.py`

**Source location:** `predict_batch` line 81 and `score_candidates` line 102

**Purpose:** Translate raw MovieLens IDs to embedding indices and score one or more user/movie pairs.

**Code:**

```python
def predict_batch(self, pairs: Sequence[tuple[object, object]]) -> list[float]:
    if not pairs:
        return []
    user_indices = [self._resolve_user(u) for u, _ in pairs]
    movie_indices = [self._resolve_movie(m) for _, m in pairs]

    user_t = torch.tensor(user_indices, dtype=torch.long, device=self._device)
    movie_t = torch.tensor(movie_indices, dtype=torch.long, device=self._device)

    with torch.inference_mode():
        scores = self._model(user_t, movie_t)

    raw = [float(v) for v in scores.detach().cpu().tolist()]
    return [min(max(value, self._rating_min), self._rating_max) for value in raw]

def score_candidates(self, user_id: object, movie_ids: Iterable[object]):
    movie_list = list(movie_ids)
    scores = self.predict_batch([(user_id, m) for m in movie_list])
    return list(zip(movie_list, scores, strict=True))
```

**Technical explanation:** Mapping validation occurs before tensor construction. Batched inference reduces model calls, uses `inference_mode`, and clamps every prediction to the exported 0.5–5.0 rating range.

**Importance in the report:** Shows deployment-side prediction logic and separation between internal account IDs and MovieLens IDs.

**Recommended report location:** Chapter 4 — Implementation, Section 4.10 — ML Inference Integration.

### Listing 12 — Recommendation Endpoint and Strategy Selection
**Component:** Backend

**Source file:** `MovieMind/backend/app/api/v1/endpoints/recommendations.py`

**Source location:** `my_recommendations` line 62

**Purpose:** Provide authenticated recommendations, with a popularity fallback until a user has enough ratings.

**Code:**

```python
@router.get("/recommendations/me", response_model=RecommendationsOut)
def my_recommendations(
    user: CurrentUser,
    db: DbSession,
    limit: int = Query(20, ge=1, le=50),
) -> RecommendationsOut:
    rated_ids = rating_repo.list_movie_ids(db, user_id=user.id)
    watchlisted_ids = watchlist_repo.list_movie_ids(db, user_id=user.id)

    if len(rated_ids) < settings.MIN_RATINGS_FOR_PERSONALIZATION:
        strategy = PopularityRecommender(db)
        is_fallback = True
    else:
        collaborative = CollaborativeRecommender(
            db, user.id, watchlisted_movie_ids=watchlisted_ids
        )
        if collaborative.recommend(limit=1):
            strategy = HybridRecommender(db, user.id)
        else:
            strategy = ContentBasedRecommender(db, user.id)
        is_fallback = False

    items = RecommendationService().recommend(
        strategy,
        limit=limit,
        rated_movie_ids=rated_ids,
        watchlisted_movie_ids=watchlisted_ids,
    )
```

**Technical explanation:** The route is authenticated and chooses a recommendation strategy using database interaction history. It rejects previously rated and watchlisted candidates through the shared service.

**Importance in the report:** Demonstrates cold-start handling and hybrid architecture orchestration.

**Recommended report location:** Chapter 4 — Implementation, Section 4.11 — Personalized Recommendation API.

### Listing 13 — JWT Authentication Dependency
**Component:** Backend

**Source file:** `MovieMind/backend/app/api/dependencies.py`

**Source location:** `get_current_user` line 23

**Purpose:** Resolve the authenticated application user exclusively from a validated bearer JWT.

**Code:**

```python
def get_current_user(db: DbSession, credentials: Credentials) -> User:
    if credentials is None:
        raise UnauthorizedApiError("Not authenticated")

    payload = decode_access_token(credentials.credentials)
    if payload.get("type") != "access":
        raise UnauthorizedApiError("Invalid token type")

    raw_sub = payload.get("sub")
    if not raw_sub:
        raise UnauthorizedApiError("Invalid token")
    user_id = uuid.UUID(raw_sub)

    user = user_repo.get_by_id(db, user_id)
    if user is None or not user.is_active:
        raise UnauthorizedApiError("User not found or inactive")
    return user

CurrentUser = Annotated[User, Depends(get_current_user)]
```

**Technical explanation:** The dependency decodes the access token, validates the subject claim as a UUID, and loads an active database user. Endpoints receive a `User` object rather than trusting a client-supplied user ID.

**Importance in the report:** Demonstrates authentication and authorization in the API layer.

**Recommended report location:** Chapter 4 — Implementation, Section 4.12 — Authentication and Authorization.

## 4. Database Implementation

### Listing 14 — SQLAlchemy Entities and Relationships
**Component:** Database

**Source files:**
- `MovieMind/backend/app/db/models/user.py`
- `MovieMind/backend/app/db/models/movie.py`
- `MovieMind/backend/app/db/models/rating.py`

**Source location:** `User` line 21, `Movie` line 13, `Rating` line 14

**Purpose:** Represent users, movies, genres, and user/movie ratings.

**Code:**

```python
class User(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "users"
    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    username: Mapped[str | None] = mapped_column(String(50), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False)

class Movie(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "movies"
    movielens_id: Mapped[int | None] = mapped_column(
        Integer, unique=True, index=True, nullable=True
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False, index=True)
    overview: Mapped[str | None] = mapped_column(Text)
    poster_url: Mapped[str | None] = mapped_column(String(2048))

class Rating(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "ratings"
    __table_args__ = (
        UniqueConstraint("user_id", "movie_id", name="uq_user_movie_rating"),
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    movie_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("movies.id", ondelete="CASCADE"), nullable=False
    )
    score: Mapped[float] = mapped_column(Numeric(2, 1), nullable=False)
```

**Technical explanation:** The database uses UUID application identities and preserves optional MovieLens IDs to connect application data to trained model IDs. A unique `(user_id, movie_id)` constraint makes a user's rating per movie singular. Genre relationships are implemented through `movie_genres`.

**Importance in the report:** Documents the relational schema supporting authentication, catalog browsing, and rating-based recommendation.

**Recommended report location:** Chapter 4 — Implementation, Section 4.13 — Database Schema and Entity Relationships.

### Listing 15 — PostgreSQL Rating Upsert
**Component:** Database

**Source file:** `MovieMind/backend/app/repositories/ratings.py`

**Source location:** `upsert` line 36

**Purpose:** Insert or update one rating atomically using PostgreSQL conflict handling.

**Code:**

```python
stmt = pg_insert(Rating).values(
    id=uuid.uuid4(),
    user_id=user_id,
    movie_id=movie_id,
    score=score,
    created_at=now,
    updated_at=now,
)
stmt = stmt.on_conflict_do_update(
    index_elements=[Rating.user_id, Rating.movie_id],
    set_={"score": stmt.excluded.score, "updated_at": now},
)
db.execute(stmt)
db.commit()
```

**Technical explanation:** SQLAlchemy constructs a PostgreSQL `INSERT … ON CONFLICT` statement. Re-rating changes the score and timestamp instead of creating duplicate data.

**Importance in the report:** Demonstrates transactional persistence and database constraint support for recommendation interactions.

**Recommended report location:** Chapter 4 — Implementation, Section 4.14 — Rating Persistence and Atomic Updates.

## 5. Frontend Implementation

### Listing 16 — Shared Axios API Client
**Component:** Frontend

**Source file:** `MovieMind/frontend/src/lib/api/client.ts`

**Source location:** `apiClient` line 14

**Purpose:** Centralize API base URL, bearer authentication, CSRF headers, access-token refresh, and common HTTP behavior.

**Code:**

```typescript
export const apiClient = axios.create({
  baseURL: apiBaseUrl,
  headers: { Accept: "application/json", "Content-Type": "application/json" },
  timeout: 12_000,
  withCredentials: true,
});

apiClient.interceptors.request.use((config) => {
  if (!isAuthRequest(config.url)) {
    const token = authSession.getToken();
    if (token) config.headers.Authorization = `Bearer ${token}`;
  }
  if (/\/auth\/(refresh|logout)(?:[?#]|$)/.test(config.url ?? "")) {
    const csrfToken = authSession.getCsrfToken();
    if (csrfToken) config.headers["X-CSRF-Token"] = csrfToken;
  }
  return config;
});
```

**Technical explanation:** Feature modules share one Axios instance with an `/api/v1` base URL and credential support. Requests receive the current bearer token while refresh/logout operations add the CSRF token.

**Importance in the report:** Shows how the React application communicates securely with FastAPI.

**Recommended report location:** Chapter 4 — Implementation, Section 4.15 — Frontend API Communication.

### Listing 17 — Recommendation Data Fetching
**Component:** Frontend

**Source file:** `MovieMind/frontend/src/features/recommendations/hooks.ts`

**Source location:** `useMyRecommendations` line 6

**Purpose:** Fetch authenticated personalized recommendations with TanStack Query caching.

**Code:**

```typescript
export function useMyRecommendations(limit = 20, enabled = true) {
  return useQuery({
    queryKey: queryKeys.recommendations.mine(limit),
    queryFn: ({ signal }) => fetchMyRecommendations(limit, signal),
    enabled,
    staleTime: 60_000,
  });
}
```

**Technical explanation:** This hook exposes loading, error, and data states to UI components. The query key, abort signal, enabled flag, and one-minute stale period control data lifecycle.

**Importance in the report:** Demonstrates frontend state management and data fetching around backend recommendations.

**Recommended report location:** Chapter 4 — Implementation, Section 4.16 — Frontend Recommendation State.

### Listing 18 — Protected Recommendation Route
**Component:** Frontend

**Source file:** `MovieMind/frontend/src/app/router.tsx`

**Source location:** `router` line 30

**Purpose:** Protect personalized recommendation and account routes with the frontend authentication guard.

**Code:**

```typescript
export const router = createBrowserRouter([
  {
    element: <AppShell />,
    children: [
      { index: true, element: page(<HomePage />) },
      { path: "search", element: page(<SearchPage />) },
      {
        path: "recommendations",
        element: page(<RequireAuth><RecommendationsPage /></RequireAuth>),
      },
      {
        path: "ratings",
        element: page(<RequireAuth><RatingsPage /></RequireAuth>),
      },
    ],
  },
]);
```

**Technical explanation:** React Router separates public discovery/search from authenticated pages. `RequireAuth` guards personalized recommendations and rating interactions.

**Importance in the report:** Demonstrates frontend route structure and integration with authentication state.

**Recommended report location:** Chapter 4 — Implementation, Section 4.17 — Frontend Routing and Protected Views.

## 6. Integration Between Components

The implemented integration path is as follows:

1. The notebook downloads, maps, trains, evaluates, and exports the NCF model.
2. `model_config.json`, `moviemind_ncf.pt`, and both mapping JSON files provide the backend artifact bundle.
3. FastAPI loads and validates the artifact once during application lifespan startup.
4. SQLAlchemy resolves internal MovieMind users/movies and their ratings in PostgreSQL.
5. Recommendation routes select popularity, content-based, collaborative, or hybrid strategies based on account state.
6. Demo NCF routes use raw MovieLens IDs and the `NCFRecommender` to perform batched PyTorch scoring.
7. Pydantic serializes recommendation and movie objects as JSON.
8. React uses Axios and TanStack Query to call `/api/v1`, carries bearer/CSRF credentials, and renders route-specific views.

## 7. Recommended Code Snippets for the Technical Report

| Priority | Code Snippet | Component | Reason for Inclusion | Recommended Chapter |
|---|---|---|---|---|
| 1 | Listing 3 — NCF Architecture | Machine Learning | Core neural architecture: dual embeddings, GMF, MLP, final rating head | Chapter 4 — System Implementation |
| 2 | Listing 4 — Training Loop | Machine Learning | Optimizer, MSE loss, early stopping, and best-state checkpointing | Chapter 4 — ML Training |
| 3 | Listing 2 — ID Mapping and Splitting | Machine Learning | Demonstrates conversion of raw interactions into embedding tensors and evaluation partitions | Chapter 4 — Data Preparation |
| 4 | Listing 6 — Recommendation Generation | Machine Learning | Shows candidate exclusion and ranking of unseen movies | Chapter 4 — Recommendation Engine |
| 5 | Listing 7 — Artifact Export | Machine Learning | Explains offline training to online inference deployment | Chapter 4 — Model Deployment |
| 6 | Listing 11 — Batched NCF Inference | Backend | Verified deployment-side tensor inference and rating clamping | Chapter 4 — ML Integration |
| 7 | Listing 12 — Recommendation Endpoint | Backend | Strategy selection and cold-start/hybrid recommendation orchestration | Chapter 4 — API and Recommendation Logic |
| 8 | Listing 14 — Database Entities | Database | Core relational design, external MovieLens key, ratings, and genres | Chapter 4 — Database Design |
| 9 | Listing 15 — Rating Upsert | Database | Atomic interaction persistence and unique user/movie constraint | Chapter 4 — Database Operations |
| 10 | Listing 9 — FastAPI Initialization | Backend | Composition root, startup model loading, middleware, and routing | Chapter 4 — Backend Architecture |
| 11 | Listing 13 — JWT Dependency | Backend | Security: authenticated identity resolution | Chapter 4 — Security |
| 12 | Listing 16 — Axios Client | Frontend | Shared HTTP/authentication integration | Chapter 4 — Frontend Integration |
| 13 | Listing 18 — Protected Router | Frontend | Route guards and application structure | Chapter 4 — Frontend Architecture |
| 14 | Listing 5 — RMSE and MAE | Machine Learning | Quantitative model evaluation | Chapter 5 — Evaluation |
| 15 | Listing 10 — Artifact Validation | Backend | Architecture reconstruction and checkpoint compatibility validation | Chapter 4 — Model Reliability |

## 8. Missing Evidence or Implementation Details

- **Prisma:** No `schema.prisma`, Prisma directory, Prisma package, or Prisma imports were identified. The implemented database stack is SQLAlchemy and Alembic on PostgreSQL.
- **Notebook filename:** The repository contains `MovieMind/ML/notebooks/MovieMind.ipynb`, not the README's `MovieMind_NCF_Training.ipynb` name.
- **Notebook size:** The actual notebook has 19 code/markdown cells, not the README's stated 32.
- **Artifact metrics:** The backend artifact directory currently contains the checkpoint, config, mappings, movie metadata, and poster cache. It does not contain a separate `training_metrics.json` or `model_architecture.py` in the repository copy inspected.
- **Training metrics:** The README reports RMSE `0.8738` and MAE `0.6735`, but a `training_metrics.json` file was not found to independently verify those values. The notebook is capable of calculating and exporting metrics.
- **Docker:** No Dockerfile or Compose configuration was found in the discovered project structure.
- **Backend service:** The actual personalized route is popularity-based for fewer than five ratings, then content-based or hybrid/collaborative; the NCF model is exposed through explicit demo endpoints for known MovieLens IDs rather than as a direct mapping from all MovieMind account IDs.
- **Frontend search:** Movie search is implemented and calls `GET /api/v1/movies?q=...`.
- **Frontend authentication:** Login, registration, refresh, logout, bearer JWT, and CSRF support are implemented.
- **Tests:** Unit, integration, frontend, and model-smoke test coverage exists. Whether every test currently passes can only be stated after executing it; this document is source analysis only.
