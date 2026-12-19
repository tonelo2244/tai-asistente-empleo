import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ('usuarios', '0007_simulacionentrevista_preguntarespuesta'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='Candidatura',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('empresa', models.CharField(max_length=150)),
                ('puesto', models.CharField(max_length=150)),
                ('url_oferta', models.URLField(blank=True, max_length=500)),
                ('ubicacion', models.CharField(blank=True, max_length=100)),
                ('notas', models.TextField(blank=True)),
                ('estado', models.CharField(
                    choices=[
                        ('pendiente', 'Pendiente'),
                        ('enviada', 'Enviada'),
                        ('en_proceso', 'En proceso'),
                        ('entrevista', 'Entrevista'),
                        ('oferta_recibida', 'Oferta recibida'),
                        ('rechazada', 'Rechazada'),
                        ('sin_respuesta', 'Sin respuesta'),
                    ],
                    default='pendiente',
                    max_length=20,
                )),
                ('fecha_envio', models.DateField(blank=True, null=True)),
                ('fecha_seguimiento', models.DateField(blank=True, null=True)),
                ('fecha_creacion', models.DateTimeField(auto_now_add=True)),
                ('fecha_actualizacion', models.DateTimeField(auto_now=True)),
                ('curriculum', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='usuarios.curriculum')),
                ('oferta', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='usuarios.oferta')),
                ('usuario', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'ordering': ['-fecha_creacion'],
            },
        ),
    ]
