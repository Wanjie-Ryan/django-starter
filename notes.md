- How a request travels in Django
- request -> router -> viewset -> serializer -> model -> DB, and then back out as JSON

# Django learning notes

Run every command from the folder that holds `manage.py` (`~/Projects/django-sandbox/django-practice`).

## 1. Command cheat sheet

| What it does | Command |
|---|---|
| Go to the project | `cd ~/Projects/django-sandbox/django-practice` |
| Start the dev server (http://127.0.0.1:8000, stop with Ctrl+C) | `uv run python manage.py runserver` |
| Open the Django shell (Python with the project loaded, models auto-imported) | `uv run python manage.py shell` |
| Leave the Django shell | `exit()` |
| Write a migration after changing models.py | `uv run python manage.py makemigrations referrals` |
| Show the SQL a migration will run (changes nothing) | `uv run python manage.py sqlmigrate referrals 0001` |
| Apply migrations (create/alter tables) | `uv run python manage.py migrate` |
| List migrations and whether applied | `uv run python manage.py showmigrations` |
| Check the project for mistakes | `uv run python manage.py check` |
| Create a new app | `uv run python manage.py startapp <name>` |
| Open the database shell (needs sqlite3 installed) | `uv run python manage.py dbshell` |
| Add a package (updates pyproject.toml and uv.lock) | `uv add <package>` |
| Rebuild .venv from pyproject.toml and uv.lock (after a git clone) | `uv sync` |

## 2. Database shell (SQLite) commands

- Dot commands (no semicolon): `.tables` list tables, `.schema referrals_referral` show CREATE TABLE, `.headers on`, `.mode column`, `.quit`
- Real SQL needs a `;` at the end: `select * from referrals_facility;`
- If the prompt shows `...>` the statement is unfinished. Type `;` and Enter.
- `show tables` is MySQL, not SQLite. Postgres equivalents: `\dt`, `\d table`, `\q`.

## 3. Steps to build a feature in Django (the order we follow)

1. Create the app: `uv run python manage.py startapp referrals`
2. Add the app to `INSTALLED_APPS` in `config/settings.py` (also `rest_framework`). Without this Django does not see the app's models or migrations.
3. Write the models in `referrals/models.py` (the table design).
4. `uv run python manage.py makemigrations referrals` then `uv run python manage.py migrate`
5. Write `referrals/serializers.py` (validate input, convert model <-> JSON).
6. Write `referrals/views.py` (ViewSets: the actions list/create/retrieve/update/delete).
7. Write `referrals/urls.py` (router registers the ViewSets as URLs).
8. Mount it in `config/urls.py`, for example `path("v1/referrals/", include("referrals.urls"))`.
9. Run the server and test in the browser or with curl.

Rule of thumb: models describe data, serializers guard the door, views hold the logic, urls give addresses.

## 4. Project vs app

- Project = the whole service (`config/`: settings.py, urls.py). App = one business area (`referrals/`).
- `manage.py` is the remote control for the project.
- `INSTALLED_APPS` is NOT the dependency list. Dependencies live in `pyproject.toml` (like go.mod) and `uv.lock` (like go.sum).
- `ROOT_URLCONF` is a dotted path to the file where URL lookup starts (`config.urls`).
- `.venv/` is the project's private box of packages (like node_modules). Never commit it.

## 5. Models and migrations

- A model class = a table, an attribute = a column, an object = a row.
- `null=True` means the database may store NULL. `blank=True` means validation allows empty.
- `choices` is checked by serializers, forms and admin. NOT by the database. `.create()` skips validation. `full_clean()` runs it.
- `ForeignKey(Facility, on_delete=models.PROTECT, related_name="outbound_referrals")`
  - Stored as the column `referral_to_id`; in Python `referral.referral_to` gives the whole Facility.
  - `PROTECT` refuses to delete a facility that referrals still point at (ProtectedError).
  - `related_name` is the reverse door: `facility.outbound_referrals.all()`.
- `__str__` only controls how the whole object prints. Without it Django prints `Facility object (1)`.
- `id` is added automatically (self-incrementing BigAutoField).
- Abstract base model (`class Meta: abstract = True`) gives shared columns (`created`, `updated`) to many models without its own table.
- `makemigrations` writes the instructions. `migrate` runs them. Never hand-edit or delete migrations.
- Tables are named `<app>_<model>` in lowercase, for example `referrals_facility`.
- Postgres and SQLite run a migration in a transaction, so a failure rolls back. No "dirty schema" flag like Go migrate.

## 6. Serializers (serializers.py)

- Job: JSON -> dict -> validate -> model object (save), and model object -> dict -> JSON.
- `class FacilitySerializer(serializers.ModelSerializer)` inherits ready-made behaviour from DRF.
- `class Meta:` is an inner settings class that DRF reads. `model = Facility` picks the model. `fields = "__all__"` includes every field (an explicit list is safer).
- Validation rules are copied from the model fields: max_length, required, unique, choices, default, foreign key must exist, auto_now fields are read-only.
- `serializers.ReadOnlyField(source="referral_to.name")` adds an output-only extra field.
- Imports: `from .models import Facility, Referral` (dot = same folder, no .py, you must name each class). Only the Django shell auto-imports models.

Try it in the Django shell (`uv run python manage.py shell`):

```python
from referrals.serializers import FacilitySerializer
```
```python
s = FacilitySerializer(data={"name": "Second Hospital", "code": "FC002"})
s.is_valid()      # True, runs all the rules
s.validated_data  # the cleaned input
s.save()          # creates the row
```
```python
s = FacilitySerializer(data={"name": "", "code": "FC001"})
s.is_valid()      # False
s.errors          # blank name and duplicate code
```
```python
from referrals.models import Facility
s = FacilitySerializer(Facility.objects.get(code="FC001"))
s.data            # output direction: object -> dict
```

## 7. Views (views.py)

- `is_valid()` is NOT written by us. It is a method of DRF's serializer base class and we inherit it. It runs every rule, returns True/False, fills `.errors` or `.validated_data`. Needs `data=` to have been passed.
- A ViewSet is a class where each method (action) handles one kind of request. It is the "handler" layer (like an Echo handler, but grouped).
- `ModelViewSet` = the 5 mixins + GenericViewSet, giving 6 actions: `list` (GET all), `create` (POST), `retrieve` (GET one), `update` (PUT), `partial_update` (PATCH), `destroy` (DELETE).
- What `create` does inside DRF: `serializer = self.get_serializer(data=request.data)` -> `serializer.is_valid(raise_exception=True)` (400 if bad) -> `serializer.save()` -> `Response(serializer.data, status=201)`.
- The 6 actions are NOT written in our views.py. They are inherited from `ModelViewSet` (the code lives in `.venv/.../rest_framework/mixins.py`). We only supply `queryset` and `serializer_class`. We write our own action only to change or add behaviour (override `create`, or add an `@action`).
- See them in the Django shell: `from referrals.views import FacilityViewSet`, then `FacilityViewSet.create`, `FacilityViewSet.__mro__` (the inheritance chain), `FacilityViewSet.__dict__.keys()` (what is defined in OUR class only).
- Two attributes configure it: `queryset = Facility.objects.all()` (which rows this view may touch) and `serializer_class = FacilitySerializer` (which serializer to use).
- Code to write in `referrals/views.py`:

```python
from rest_framework import viewsets

from .models import Facility, Referral
from .serializers import FacilitySerializer, ReferralSerializer


class FacilityViewSet(viewsets.ModelViewSet):
    queryset = Facility.objects.all()
    serializer_class = FacilitySerializer


class ReferralViewSet(viewsets.ModelViewSet):
    queryset = Referral.objects.all()
    serializer_class = ReferralSerializer
```

- edi-backend equivalent: `ReferralViewSet(CacheableBaseView, SilBaseViewSet)` with `queryset`, `serializer_class` and `filterset_class`. `SilBaseViewSet` is `ModelViewSet` plus company mixins (tracing, tenant partitioning, export, etc.).
- Not wired to a URL yet. That is `urls.py`, the next file.

## 8. URLs (referrals/urls.py and config/urls.py)

- Two URL files: the app's own table (`referrals/urls.py`, we create it, startapp does not) and the root table (`config/urls.py`, found through `ROOT_URLCONF`) that mounts it. Django only reads the variable named `urlpatterns`.
- A router builds the URLs for a ViewSet so we do not write them one by one. `router.register(r"facilities", FacilityViewSet)` creates 2 URL patterns:
  - `facilities/` : GET -> `list`, POST -> `create`
  - `facilities/<pk>/` : GET -> `retrieve`, PUT -> `update`, PATCH -> `partial_update`, DELETE -> `destroy`
- The router is what connects an HTTP method on a URL to an action. This is the missing link between views and addresses.
- `urlpatterns = router.urls` hands the generated list to Django.
- Code for `referrals/urls.py`:

```python
from rest_framework import routers

from .views import FacilityViewSet, ReferralViewSet

router = routers.SimpleRouter()
router.register(r"facilities", FacilityViewSet)
router.register(r"referrals", ReferralViewSet)

urlpatterns = router.urls
```

- Code for `config/urls.py` (add `include` to the import and one line to the list):

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("v1/referrals/", include("referrals.urls")),
]
```

- `path("v1/referrals/", include("referrals.urls"))`: if the address starts with `v1/referrals/`, strip that part and let `referrals/urls.py` match the rest.
- Final addresses: `/v1/referrals/facilities/`, `/v1/referrals/facilities/1/`, `/v1/referrals/referrals/`, `/v1/referrals/referrals/1/`.
- Trailing slash matters: DRF URLs end with `/`.
- The `r"..."` prefix is a raw string, so backslashes in regexes are not treated as escapes.
- SIL's `referrals/urls.py` is the same pattern: `routers.SimpleRouter()`, `router.register(r"referrals", ReferralViewSet)`, `urlpatterns = router.urls`. Then `urlpatterns += [re_path(...)]` appends a hand-written URL for a custom view (transition endpoint).
- Test: run the server and open http://127.0.0.1:8000/v1/referrals/facilities/ (curl: `curl -s http://127.0.0.1:8000/v1/referrals/facilities/`).

## 9. Full request trace

Routing uses BOTH the URL and the HTTP method. Same address `/v1/referrals/facilities/`: GET -> `list`, POST -> `create`. The router built both patterns, each mapping a method to an action.

POST /v1/referrals/facilities/  (body: {"name": "X", "code": "FC9"})
1. Server (`runserver`, uses `config/wsgi.py`) receives the request, DRF wraps it in a `Request`.
2. `config/settings.py`: `ROOT_URLCONF = "config.urls"` says where to start.
3. `config/urls.py`: `path("v1/referrals/", include("referrals.urls"))` matches, strips `v1/referrals/`.
4. `referrals/urls.py`: router pattern `facilities/` + method POST -> `FacilityViewSet.create`.
5. `referrals/views.py`: `FacilityViewSet` (inherited `create` from DRF `mixins.py`) runs `get_serializer(data=request.data)`.
6. `referrals/serializers.py`: `FacilitySerializer.is_valid()` checks rules built from `referrals/models.py`. Bad -> 400 JSON error, stop here, DB untouched.
7. `serializer.save()` -> `referrals/models.py` `Facility.objects.create(...)` -> SQL INSERT into `referrals_facility` in `db.sqlite3`.
8. `FacilitySerializer(...).data` turns the saved object into a dict, DRF renderer makes JSON, response 201.

GET /v1/referrals/facilities/
1-4. Same as above, but method GET -> `FacilityViewSet.list`.
5. `views.py`: `list` calls `self.get_queryset()` (the `queryset = Facility.objects.all()` line).
6. `models.py` / ORM: SQL SELECT on `referrals_facility`. (Lazy: the query runs when the rows are read.)
7. `serializers.py`: `FacilitySerializer(queryset, many=True).data` converts each row to a dict.
8. Renderer makes a JSON list, response 200.

Difference: POST goes serializer first (validate), then DB. GET goes DB first, then serializer (format). Reading does not need validation.

## 10. Hot reload

- Yes. `runserver` auto-restarts when you save a .py file. No manual restart for code changes.
- You DO need to restart (Ctrl+C then run again) if it crashes on a syntax error, after changing environment variables, or after adding a new package.
- Migrations are separate: changing models.py does not change the database until `makemigrations` + `migrate`.
- The Django shell does NOT reload. `exit()` and reopen it after code changes.

## 11. Git

- Commit: `pyproject.toml`, `uv.lock`, all code, migrations.
- Ignore (in `.gitignore`): `.venv/`, `__pycache__/`, `db.sqlite3`, `.env`.
- Commands: `git init`, `git status`, `git add .`, `git commit -m "message"`
- After cloning: `uv sync`
