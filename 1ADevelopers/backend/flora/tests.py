##from django.test import TestCase

from django.contrib.auth.hashers import make_password
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from flora.models import CategoriaEspecie, Especie
from usuarios.models import Rol, Usuario
# Create your tests here.

class BackendFlorAppSecurityTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        
        # Creacion de roles de dominio
        self.rol_admin = Rol.objects.create(id=1, nombre_rol="Administrador")
        self.rol_docente = Rol.objects.create(id=2, nombre_rol="Docente")
        
        #Creacion de usuarios de prueba
        self.docente_1 = Usuario.objects.create(
            id=10,
            nombre="Carlos",
            apellido="Docente",
            email="carlos@florapp.com",
            contrasena=make_password("Docente#2026"),
            rol=self.rol_docente,
        )
        
        self.docente_2 = Usuario.objects.create(
            id=11,
            nombre="Marta",
            apellido="Docente",
            email="marta@florapp.com",
            contrasena=make_password("Docente#2026"),
            rol=self.rol_docente,
        )
        
        # Creacion de categoria base
        self.categoria = CategoriaEspecie.objects.create(
            id=1,
            categoria="arbol",
            descripcion="Arboles Nativos"
        )
        
        # Ficha propiedad de docente 1
        self.especie_docente_1 = Especie.objects.create(
            id=100,
            nombre_comun="Sauce Criollo Test",
            nombre_cientifico="Salix humboldtiana Test",
            descripcion="Descripcion de prueba",
            categoria=self.categoria,
            usuario=self.docente_1
        )
        
        # Generacion de tokens JWT validos
        refresh_1 = RefreshToken()
        refresh_1['user_id'] = self.docente_1.id
        refresh_1['rol'] = self.docente_1.rol.id
        self.token_docente_1 = str(refresh_1.access_token)
        
        refresh_2 = RefreshToken()
        refresh_2['user_id'] = self.docente_2.id
        refresh_2['rol'] = self.docente_2.rol.id
        self.token_docente_2 = str(refresh_2.access_token)
        
    def test_01_login_jwt_emision_exitosa(self):
        """Verifica emisión de tokens JWT ante credenciales válidas en /api/token/."""
        url = reverse('token_obtain_pair')
        
        # Se envían 'password' y 'contrasena' para satisfacer la validación del serializador
        payload = {
            "email":"carlos@florapp.com",
            "password": "Docente#2026",
            "contrasena": "Docente#2026",
        }        
        response = self.client.post(url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)
        self.assertEqual(response.data['user']['email'],"carlos@florapp.com")
        
    def test_02_login_jwt_credenciales_invalidas(self):
        """Verifica rechazo con HTTP 400 ante contraseña incorrecta."""
        url = reverse('token_obtain_pair')
        payload = {
            "email": "carlos@florapp.com",
            "password":"PasswordErronea#123",
            "contrasena":"PasswordErronea#123",
        }
        response = self.client.post(url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
    def test_03_mis_especies_rechaza_peticion_anonima_401(self):
        """Verifica que el endpoint blindado rechace llamadas sin token."""
        url = reverse('mis-especies')
        response = self.client.get(url)
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])
        
    def test_04_mis_especies_ignora_parametro_url_sin_token(self):
        """Verifica clausura de la puerta trasera ?usuario_id=X sin cabecera Authorization."""
        url = f"{reverse('mis-especies')}?usuario_id={self.docente_1.id}"
        response = self.client.get(url)
        self.assertIn(response.status_code, [status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN])
        
    def test_05_mis_especies_autenticado_retorna_solo_fichas_propias(self):
        """Verifica acceso exitoso (HTTP 200) y aislamiento de datos del docente logueado."""
        url = reverse('mis-especies')
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token_docente_1}')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertEqual(len(response.data),1)
        # Acceso por índice de lista ya que la respuesta es un array JSON
        self.assertEqual(response.data[0]['id'], self.especie_docente_1.id)
        
    def test_06_modificacion_ficha_por_tercero_deniega_403(self):
        """Verifica que un docente no pueda modificar (PUT) fichas de otro docente."""
        url = reverse('especie-detalle', kwargs={'pk': self.especie_docente_1.pk})
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token_docente_2}')
        payload = {
            "nombre_comun": "Nombre Hackeado",
        }
        response = self.client.put(url, payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
    
    def test_07_eliminacion_ficha_por_tercero_deniega_403(self):
        """Verifica que un docente no pueda borrar (DELETE) fichas de otro docente."""
        url = reverse('especie-detalle', kwargs={'pk': self.especie_docente_1.pk})
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token_docente_2}')
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
