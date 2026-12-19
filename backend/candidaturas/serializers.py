from rest_framework import serializers

from usuarios.models import Curriculum, Oferta

from .models import Candidatura


class CandidaturaSerializer(serializers.ModelSerializer):
    # Se declaran aquí para poder limitar su queryset al usuario autenticado
    # (ver __init__). Con null=True se permite desvincular.
    oferta = serializers.PrimaryKeyRelatedField(
        queryset=Oferta.objects.none(), allow_null=True, required=False
    )
    curriculum = serializers.PrimaryKeyRelatedField(
        queryset=Curriculum.objects.none(), allow_null=True, required=False
    )

    class Meta:
        model = Candidatura
        # "usuario" no se expone: el propietario lo pone la vista con save(usuario=...)
        fields = [
            'id',
            'empresa',
            'puesto',
            'url_oferta',
            'ubicacion',
            'notas',
            'estado',
            'fecha_envio',
            'fecha_seguimiento',
            'oferta',
            'curriculum',
            'fecha_creacion',
            'fecha_actualizacion',
        ]
        read_only_fields = ['id', 'fecha_creacion', 'fecha_actualizacion']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        if request is not None and request.user.is_authenticated:
            # Una oferta o un CV ajeno no está en el queryset → 400 "no existe"
            self.fields['oferta'].queryset = Oferta.objects.filter(usuario=request.user)
            self.fields['curriculum'].queryset = Curriculum.objects.filter(usuario=request.user)

    def validate(self, datos):
        # En un PATCH puede venir solo una de las dos fechas: la otra se toma
        # del valor ya guardado.
        fecha_envio = datos.get(
            'fecha_envio', self.instance.fecha_envio if self.instance else None
        )
        fecha_seguimiento = datos.get(
            'fecha_seguimiento', self.instance.fecha_seguimiento if self.instance else None
        )

        # Fechas iguales son válidas; solo falla si el seguimiento es anterior.
        if fecha_envio and fecha_seguimiento and fecha_seguimiento < fecha_envio:
            raise serializers.ValidationError({
                'fecha_seguimiento': 'No puede ser anterior a la fecha de envío.'
            })
        return datos
