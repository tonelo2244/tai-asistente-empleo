from django.contrib.auth.models import User
from django.db import models

from usuarios.models import Curriculum, Oferta


class Candidatura(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = 'pendiente', 'Pendiente'
        ENVIADA = 'enviada', 'Enviada'
        EN_PROCESO = 'en_proceso', 'En proceso'
        ENTREVISTA = 'entrevista', 'Entrevista'
        OFERTA_RECIBIDA = 'oferta_recibida', 'Oferta recibida'
        RECHAZADA = 'rechazada', 'Rechazada'
        SIN_RESPUESTA = 'sin_respuesta', 'Sin respuesta'

    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    empresa = models.CharField(max_length=150)
    puesto = models.CharField(max_length=150)
    url_oferta = models.URLField(max_length=500, blank=True)
    ubicacion = models.CharField(max_length=100, blank=True)
    notas = models.TextField(blank=True)
    estado = models.CharField(
        max_length=20,
        choices=Estado.choices,
        default=Estado.PENDIENTE,
    )
    fecha_envio = models.DateField(null=True, blank=True)
    fecha_seguimiento = models.DateField(null=True, blank=True)
    oferta = models.ForeignKey(
        Oferta, null=True, blank=True, on_delete=models.SET_NULL,
    )
    curriculum = models.ForeignKey(
        Curriculum, null=True, blank=True, on_delete=models.SET_NULL,
    )
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-fecha_creacion']
