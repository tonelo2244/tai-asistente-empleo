from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Candidatura
from .serializers import CandidaturaSerializer


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def candidaturas_lista(request):
    if request.method == 'GET':
        candidaturas = Candidatura.objects.filter(usuario=request.user)

        # Filtro opcional ?estado=<valor>; un valor no válido (también vacío) es un 400
        if 'estado' in request.query_params:
            estado = request.query_params['estado']
            if estado not in Candidatura.Estado.values:
                return Response(
                    {'estado': f"Estado no válido. Valores posibles: {', '.join(Candidatura.Estado.values)}."},
                    status=400,
                )
            candidaturas = candidaturas.filter(estado=estado)

        serializer = CandidaturaSerializer(
            candidaturas, many=True, context={'request': request}
        )
        return Response(serializer.data)

    serializer = CandidaturaSerializer(
        data=request.data, context={'request': request}
    )
    if not serializer.is_valid():
        return Response(serializer.errors, status=400)

    serializer.save(usuario=request.user)
    return Response(serializer.data, status=201)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def candidatura_detalle(request, pk):
    # Filtrar también por usuario: la candidatura de otro usuario da 404
    candidatura = get_object_or_404(Candidatura, pk=pk, usuario=request.user)

    if request.method == 'GET':
        serializer = CandidaturaSerializer(candidatura, context={'request': request})
        return Response(serializer.data)

    if request.method == 'DELETE':
        candidatura.delete()
        return Response(status=204)

    # PUT (completo) o PATCH (parcial)
    serializer = CandidaturaSerializer(
        candidatura,
        data=request.data,
        partial=(request.method == 'PATCH'),
        context={'request': request},
    )
    if not serializer.is_valid():
        return Response(serializer.errors, status=400)

    serializer.save()
    return Response(serializer.data)
