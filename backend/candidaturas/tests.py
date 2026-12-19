import shutil
import tempfile
from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from rest_framework.authtoken.models import Token

from usuarios.models import Curriculum, Oferta

from .models import Candidatura

URL_LISTA = '/api/candidaturas/'

# Los CV de prueba no deben escribir en media/: se crean solo con el nombre de
# archivo (no se sube ningún fichero) y, por si acaso, MEDIA_ROOT es temporal.
TEMP_MEDIA_ROOT = tempfile.mkdtemp()


def url_detalle(pk):
    return f'/api/candidaturas/{pk}/'


@override_settings(MEDIA_ROOT=TEMP_MEDIA_ROOT)
class CandidaturaTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA_ROOT, ignore_errors=True)

    def setUp(self):
        self.user_a = User.objects.create_user(username='juan', password='clave12345')
        self.token_a = Token.objects.create(user=self.user_a)

        self.user_b = User.objects.create_user(username='maria', password='clave12345')
        self.token_b = Token.objects.create(user=self.user_b)

    # ---------- ayudas ----------

    def auth(self, token):
        return {'HTTP_AUTHORIZATION': f'Token {token.key}'}

    def post(self, datos, token=None):
        return self.client.post(
            URL_LISTA, datos, content_type='application/json',
            **self.auth(token or self.token_a),
        )

    def put(self, pk, datos, token=None):
        return self.client.put(
            url_detalle(pk), datos, content_type='application/json',
            **self.auth(token or self.token_a),
        )

    def patch(self, pk, datos, token=None):
        return self.client.patch(
            url_detalle(pk), datos, content_type='application/json',
            **self.auth(token or self.token_a),
        )

    def crear_candidatura(self, usuario=None, **extra):
        datos = {'empresa': 'Acme', 'puesto': 'Backend Junior'}
        datos.update(extra)
        return Candidatura.objects.create(usuario=usuario or self.user_a, **datos)

    def crear_oferta(self, usuario):
        return Oferta.objects.create(
            usuario=usuario, titulo_puesto='Dev', empresa='Acme', descripcion='Desc',
        )

    def crear_curriculum(self, usuario):
        return Curriculum.objects.create(usuario=usuario, archivo='cv/test/cv.pdf')

    # ---------- autenticación ----------

    def test_sin_token_devuelve_401_en_todos_los_metodos(self):
        c = self.crear_candidatura()
        detalle = url_detalle(c.pk)

        self.assertEqual(self.client.get(URL_LISTA).status_code, 401)
        self.assertEqual(
            self.client.post(URL_LISTA, {}, content_type='application/json').status_code, 401
        )
        self.assertEqual(self.client.get(detalle).status_code, 401)
        self.assertEqual(
            self.client.put(detalle, {}, content_type='application/json').status_code, 401
        )
        self.assertEqual(
            self.client.patch(detalle, {}, content_type='application/json').status_code, 401
        )
        self.assertEqual(self.client.delete(detalle).status_code, 401)

    # ---------- crear y listar ----------

    def test_crear_correctamente_con_estado_por_defecto(self):
        respuesta = self.post({'empresa': 'Acme', 'puesto': 'Backend Junior'})

        self.assertEqual(respuesta.status_code, 201)
        datos = respuesta.json()
        self.assertEqual(datos['estado'], 'pendiente')
        self.assertEqual(datos['empresa'], 'Acme')
        self.assertIsNone(datos['oferta'])
        self.assertIsNone(datos['curriculum'])
        self.assertNotIn('usuario', datos)

        candidatura = Candidatura.objects.get(pk=datos['id'])
        self.assertEqual(candidatura.usuario, self.user_a)

    def test_crear_sin_campos_obligatorios_da_400(self):
        respuesta = self.post({'empresa': 'Acme'})

        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('puesto', respuesta.json())

    def test_listar_solo_las_propias(self):
        propia = self.crear_candidatura(usuario=self.user_a, empresa='Mia')
        self.crear_candidatura(usuario=self.user_b, empresa='Ajena')

        respuesta = self.client.get(URL_LISTA, **self.auth(self.token_a))

        self.assertEqual(respuesta.status_code, 200)
        ids = [c['id'] for c in respuesta.json()]
        self.assertEqual(ids, [propia.pk])

    def test_filtrar_por_estado(self):
        enviada = self.crear_candidatura(estado='enviada')
        self.crear_candidatura(estado='rechazada')
        self.crear_candidatura(usuario=self.user_b, estado='enviada')

        respuesta = self.client.get(
            URL_LISTA, {'estado': 'enviada'}, **self.auth(self.token_a)
        )

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual([c['id'] for c in respuesta.json()], [enviada.pk])

    def test_filtrar_por_estado_invalido_da_400(self):
        for valor in ('inventado', ''):
            respuesta = self.client.get(
                URL_LISTA, {'estado': valor}, **self.auth(self.token_a)
            )
            self.assertEqual(respuesta.status_code, 400, f'estado={valor!r}')
            self.assertIn('estado', respuesta.json())

    def test_estado_invalido_al_crear_y_al_editar_da_400(self):
        self.assertEqual(
            self.post({'empresa': 'A', 'puesto': 'B', 'estado': 'inventado'}).status_code, 400
        )

        c = self.crear_candidatura()
        self.assertEqual(self.patch(c.pk, {'estado': 'inventado'}).status_code, 400)
        c.refresh_from_db()
        self.assertEqual(c.estado, 'pendiente')

    def test_se_puede_pasar_de_cualquier_estado_a_cualquiera(self):
        c = self.crear_candidatura(estado='rechazada')

        respuesta = self.patch(c.pk, {'estado': 'pendiente'})

        self.assertEqual(respuesta.status_code, 200)
        c.refresh_from_db()
        self.assertEqual(c.estado, 'pendiente')

    # ---------- detalle, PUT, PATCH, DELETE ----------

    def test_detalle_propio(self):
        c = self.crear_candidatura()

        respuesta = self.client.get(url_detalle(c.pk), **self.auth(self.token_a))

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()['id'], c.pk)

    def test_put_y_patch_propios(self):
        c = self.crear_candidatura()

        respuesta = self.put(c.pk, {'empresa': 'Nueva', 'puesto': 'Dev', 'estado': 'enviada'})
        self.assertEqual(respuesta.status_code, 200)
        c.refresh_from_db()
        self.assertEqual((c.empresa, c.puesto, c.estado), ('Nueva', 'Dev', 'enviada'))

        respuesta = self.patch(c.pk, {'notas': 'Llamar el lunes'})
        self.assertEqual(respuesta.status_code, 200)
        c.refresh_from_db()
        self.assertEqual(c.notas, 'Llamar el lunes')
        self.assertEqual(c.empresa, 'Nueva')

    def test_delete_propio(self):
        c = self.crear_candidatura()

        respuesta = self.client.delete(url_detalle(c.pk), **self.auth(self.token_a))

        self.assertEqual(respuesta.status_code, 204)
        self.assertFalse(Candidatura.objects.filter(pk=c.pk).exists())

    def test_candidatura_de_otro_usuario_da_404_y_no_se_altera(self):
        ajena = self.crear_candidatura(usuario=self.user_b, empresa='Ajena')
        detalle = url_detalle(ajena.pk)

        self.assertEqual(self.client.get(detalle, **self.auth(self.token_a)).status_code, 404)
        self.assertEqual(
            self.put(ajena.pk, {'empresa': 'Hack', 'puesto': 'Hack'}).status_code, 404
        )
        self.assertEqual(self.patch(ajena.pk, {'empresa': 'Hack'}).status_code, 404)
        self.assertEqual(self.client.delete(detalle, **self.auth(self.token_a)).status_code, 404)

        ajena.refresh_from_db()
        self.assertEqual(ajena.empresa, 'Ajena')
        self.assertEqual(ajena.usuario, self.user_b)
        self.assertEqual(Candidatura.objects.filter(pk=ajena.pk).count(), 1)

    def test_candidatura_inexistente_da_404(self):
        respuesta = self.client.get(url_detalle(99999), **self.auth(self.token_a))
        self.assertEqual(respuesta.status_code, 404)

    # ---------- oferta y curriculum ----------

    def test_enlazar_oferta_y_curriculum_propios(self):
        oferta = self.crear_oferta(self.user_a)
        cv = self.crear_curriculum(self.user_a)

        respuesta = self.post({
            'empresa': 'A', 'puesto': 'B', 'oferta': oferta.pk, 'curriculum': cv.pk,
        })

        self.assertEqual(respuesta.status_code, 201)
        datos = respuesta.json()
        self.assertEqual(datos['oferta'], oferta.pk)
        self.assertEqual(datos['curriculum'], cv.pk)

    def test_enlazar_oferta_ajena_da_400_al_crear_y_al_editar(self):
        oferta_ajena = self.crear_oferta(self.user_b)

        respuesta = self.post({'empresa': 'A', 'puesto': 'B', 'oferta': oferta_ajena.pk})
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('oferta', respuesta.json())
        self.assertFalse(Candidatura.objects.filter(usuario=self.user_a).exists())

        c = self.crear_candidatura()
        self.assertEqual(
            self.put(c.pk, {'empresa': 'A', 'puesto': 'B', 'oferta': oferta_ajena.pk}).status_code,
            400,
        )
        self.assertEqual(self.patch(c.pk, {'oferta': oferta_ajena.pk}).status_code, 400)
        c.refresh_from_db()
        self.assertIsNone(c.oferta)

    def test_enlazar_curriculum_ajeno_da_400_al_crear_y_al_editar(self):
        cv_ajeno = self.crear_curriculum(self.user_b)

        respuesta = self.post({'empresa': 'A', 'puesto': 'B', 'curriculum': cv_ajeno.pk})
        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('curriculum', respuesta.json())
        self.assertFalse(Candidatura.objects.filter(usuario=self.user_a).exists())

        c = self.crear_candidatura()
        self.assertEqual(
            self.put(
                c.pk, {'empresa': 'A', 'puesto': 'B', 'curriculum': cv_ajeno.pk}
            ).status_code,
            400,
        )
        self.assertEqual(self.patch(c.pk, {'curriculum': cv_ajeno.pk}).status_code, 400)
        c.refresh_from_db()
        self.assertIsNone(c.curriculum)

    def test_oferta_inexistente_da_400(self):
        respuesta = self.post({'empresa': 'A', 'puesto': 'B', 'oferta': 99999})
        self.assertEqual(respuesta.status_code, 400)

    def test_desvincular_con_null(self):
        oferta = self.crear_oferta(self.user_a)
        cv = self.crear_curriculum(self.user_a)
        c = self.crear_candidatura(oferta=oferta, curriculum=cv)

        respuesta = self.patch(c.pk, {'oferta': None, 'curriculum': None})

        self.assertEqual(respuesta.status_code, 200)
        c.refresh_from_db()
        self.assertIsNone(c.oferta)
        self.assertIsNone(c.curriculum)

    def test_borrar_oferta_o_curriculum_no_borra_la_candidatura(self):
        oferta = self.crear_oferta(self.user_a)
        cv = self.crear_curriculum(self.user_a)
        c = self.crear_candidatura(oferta=oferta, curriculum=cv)

        oferta.delete()
        cv.delete()

        c.refresh_from_db()
        self.assertIsNone(c.oferta)
        self.assertIsNone(c.curriculum)

    # ---------- solo lectura ----------

    def test_no_se_puede_cambiar_el_propietario(self):
        # Al crear: se ignora "usuario" y se guarda con el usuario autenticado
        respuesta = self.post({'empresa': 'A', 'puesto': 'B', 'usuario': self.user_b.pk})
        self.assertEqual(respuesta.status_code, 201)
        c = Candidatura.objects.get(pk=respuesta.json()['id'])
        self.assertEqual(c.usuario, self.user_a)

        # Al editar (PUT y PATCH): sigue siendo el mismo propietario
        self.put(c.pk, {'empresa': 'A', 'puesto': 'B', 'usuario': self.user_b.pk})
        self.patch(c.pk, {'usuario': self.user_b.pk})
        c.refresh_from_db()
        self.assertEqual(c.usuario, self.user_a)

    def test_id_y_fechas_automaticas_son_de_solo_lectura(self):
        c = self.crear_candidatura()
        creacion = c.fecha_creacion

        respuesta = self.patch(c.pk, {
            'id': 99999,
            'fecha_creacion': '2000-01-01T00:00:00Z',
            'fecha_actualizacion': '2000-01-01T00:00:00Z',
            'notas': 'x',
        })

        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()['id'], c.pk)
        c.refresh_from_db()
        self.assertEqual(c.fecha_creacion, creacion)
        self.assertGreater(c.fecha_actualizacion.year, 2000)

    # ---------- fechas ----------

    def test_fechas_incoherentes_al_crear_dan_400(self):
        respuesta = self.post({
            'empresa': 'A', 'puesto': 'B',
            'fecha_envio': '2026-03-10', 'fecha_seguimiento': '2026-03-09',
        })

        self.assertEqual(respuesta.status_code, 400)
        self.assertIn('fecha_seguimiento', respuesta.json())
        self.assertFalse(Candidatura.objects.filter(usuario=self.user_a).exists())

    def test_fechas_iguales_son_validas(self):
        respuesta = self.post({
            'empresa': 'A', 'puesto': 'B',
            'fecha_envio': '2026-03-10', 'fecha_seguimiento': '2026-03-10',
        })

        self.assertEqual(respuesta.status_code, 201)

    def test_fechas_incoherentes_en_put_dan_400(self):
        c = self.crear_candidatura()

        respuesta = self.put(c.pk, {
            'empresa': 'A', 'puesto': 'B',
            'fecha_envio': '2026-03-10', 'fecha_seguimiento': '2026-03-01',
        })

        self.assertEqual(respuesta.status_code, 400)

    def test_patch_de_una_sola_fecha_se_compara_con_la_guardada(self):
        c = self.crear_candidatura(
            fecha_envio=date(2026, 3, 10), fecha_seguimiento=date(2026, 3, 20),
        )

        # Cambiar solo el envío a una fecha posterior al seguimiento guardado
        respuesta = self.patch(c.pk, {'fecha_envio': '2026-03-25'})
        self.assertEqual(respuesta.status_code, 400)

        # Cambiar solo el seguimiento a una fecha anterior al envío guardado
        respuesta = self.patch(c.pk, {'fecha_seguimiento': '2026-03-05'})
        self.assertEqual(respuesta.status_code, 400)

        c.refresh_from_db()
        self.assertEqual(c.fecha_envio, date(2026, 3, 10))
        self.assertEqual(c.fecha_seguimiento, date(2026, 3, 20))

        # Cambios coherentes con el valor guardado sí se aceptan
        self.assertEqual(self.patch(c.pk, {'fecha_envio': '2026-03-20'}).status_code, 200)
        self.assertEqual(self.patch(c.pk, {'fecha_seguimiento': '2026-03-20'}).status_code, 200)

    def test_patch_de_fecha_sin_la_otra_guardada_es_valido(self):
        c = self.crear_candidatura()

        respuesta = self.patch(c.pk, {'fecha_seguimiento': '2026-03-05'})

        self.assertEqual(respuesta.status_code, 200)
