```
# FlorApp Backend — API REST (Django REST Framework)

API RESTful desarrollada con **Django 4.2** y **Django REST Framework** para la gestión del catálogo de flora autóctona de Córdoba, autenticación JWT, control de acceso por roles (RBAC) y consultas de contacto del ecosistema **FlorApp**.

---

## 1. Arquitectura y Stack Tecnológico
* **Framework:** Django 4.2.30 + Django REST Framework 3.17.1
* **Autenticación:** JSON Web Tokens (`djangorestframework-simplejwt` 5.5.1) con `CustomTokenObtainPairSerializer` y `CustomJWTAuthentication`.
* **Base de Datos:** MySQL (gestionado vía ORM de Django y `mysqlclient`).
* **Gestión de Secretos:** Variables de entorno mediante `python-dotenv` (`.env`).
* **Auditoría:** Registro de accesos denegados (`401`/`403`) en `security.log`.

---

## 2. Requisitos Previos
* Python 3.10 o superior
* MySQL Server (XAMPP, Laragon o servicio nativo)
* `pip` y entorno virtual (`venv`)

---

## 3. Instalación, Migraciones y Datos Iniciales (Fixtures)

1. **Clonar el repositorio e ingresar al directorio del backend:**
   ```bash
   git clone https://github.com/practica-ISPC-aplicaciones-para-moviles/aplicaciones-para-moviles-django-backend.git

```

1. **Crear y activar el entorno virtual:**

```
python -m venv venv
# En Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# En Linux / Mac:
source venv/bin/activate

```

1. **Instalar dependencias:**

```
pip install -r requirements.txt

```

1. **Configurar variables de entorno (** **.env** **):** Crear un archivo `.env` en la raíz del backend junto a `manage.py`:

```
SECRET_KEY=tu_clave_secreta_segura
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost,TU_IP_LOCAL
DB_NAME=florapp_db
DB_USER=root
DB_PASSWORD=
DB_HOST=localhost
DB_PORT=3306

```

1. **Aplicar migraciones y cargar los fixtures iniciales:**

```
python manage.py migrate
python manage.py loaddata categorias.json
python manage.py loaddata usuarios.json
python manage.py loaddata especies.json

```

**Cuentas precargadas por los fixtures:**

* **Administrador:** `admin@gmail.com` / `123456`
* **Docente:** `profe@gmail.com` / `123456`

---

## 4\. Despliegue para Conexión con Teléfono Físico Android

1. Obtén la **Dirección IPv4** de tu adaptador Wi-Fi ejecutando `ipconfig` (Windows) o `ip a` (Linux) — por ejemplo `192.168.1.107`.
2. Agrega esa IP en la variable `ALLOWED_HOSTS` de tu archivo `.env`.
3. Inicia el servidor escuchando en todas las interfaces de red:

```
python manage.py runserver 0.0.0.0:8000

```

*(Asegúrate de que el Firewall de Windows permita conexiones entrantes en el puerto* *8000* *dentro de tu red privada).*

---

## 5\. Tabla Actualizada de Endpoints de la API

| Recurso / Módulo        | Método                          | Endpoint                            | Permiso                                            | Descripción                                                                             |
| ----------------------- | ------------------------------- | ----------------------------------- | -------------------------------------------------- | --------------------------------------------------------------------------------------- |
| **Autenticación**       | `POST`                          | `/api/token/`                       | `AllowAny`                                         | Valida email/password y devuelve `access`, `refresh` y datos del usuario.               |
| **Refresh Token**       | `POST`                          | `/api/token/refresh/`               | `AllowAny`                                         | Renueva el token de acceso JWT.                                                         |
| **Registro / Usuarios** | `POST`                          | `/api/usuarios/`                    | `AllowAny`                                         | Registra un nuevo usuario docente (el rol admin solo lo asigna un Admin autenticado).   |
| **Listado Usuarios**    | `GET`                           | `/api/usuarios/`                    | `IsAuthenticated`                                  | Lista todos los usuarios registrados.                                                   |
| **Detalle Usuario**     | `GET`, `PUT`, `DELETE`          | `/api/usuarios/{id}/`               | `IsAuthenticated`                                  | Consulta/edita perfil propio o administración global (anti-escalada de roles).          |
| **Roles**               | `GET`, `POST`                   | `/api/roles/`                       | `IsAuthenticated`                                  | Lista o crea roles (`Administrador`, `Docente`).                                        |
| **Catálogo Especies**   | `GET`                           | `/api/flora/especies/`              | `AllowAny`                                         | Lista pública de todas las especies con categoría e imágenes.                           |
| **Alta Especie**        | `POST`                          | `/api/flora/especies/`              | `IsAuthenticated`                                  | Crea una nueva ficha botánica.                                                          |
| **Mis Especies**        | `GET`                           | `/api/flora/especies/mis-especies/` | `IsAuthenticated`                                  | Lista exclusivamente las especies creadas por el usuario autenticado (`request.user`).  |
| **Detalle Especie**     | `GET` / `PUT`, `DELETE`         | `/api/flora/especies/{id}/`         | `AllowAny` (público) / `IsAuthenticated` (edición) | Consulta o modifica/elimina una ficha validando autoría (`_obtener_especie_permitida`). |
| **Categorías**          | `GET` / `POST`, `PUT`, `DELETE` | `/api/flora/categorias/`            | `AllowAny` (GET) / `IsAuthenticated`               | Catálogo de categorías botánicas.                                                       |
| **Contacto**            | `POST` / `GET`                  | `/api/interacciones/`               | `AllowAny` (POST) / `IsAuthenticated` (GET)        | Envío público de consultas desde la app y lectura protegida.                            |

---

## 6\. Ejecución de Pruebas Automatizadas (Django)

Para ejecutar la suite de pruebas unitarias y de permisos de la API (`APITestCase`):

```
python manage.py test
```
> Proyecto académico — Instituto Superior Politécnico Córdoba (ISPC) — Cohorte 2026
