from django.shortcuts import render
from .serializers import PlantSerializer, ResearcherSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import PlantDetail, Researcher, ResearcherToPlant
from rest_framework.parsers import MultiPartParser, FormParser
import json

# Create your views here.
def home(request):
    plants = PlantDetail.objects.select_related(
        'sampling_location',
        'sampling_location__location',
        'sampling_location__environmental_conditions_id'
    ).all()
    return render(request, 'home.html', {'plants': plants})


class ResearcherView(APIView):
    def get(self, request):
        researchers = Researcher.objects.all()
        serializer = ResearcherSerializer(researchers, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def post(self, request):
        serializer = ResearcherSerializer(data=request.data)
        if serializer.is_valid():
            researcher = serializer.save()
            return Response(ResearcherSerializer(researcher).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



class PlantCreateView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def get(self, request):
        plants = PlantDetail.objects.select_related(
            'sampling_location',
            'sampling_location__location',
            'sampling_location__environmental_conditions_id'
        ).all()
        serializer = PlantSerializer(plants, many=True)
        
        data = serializer.data
        for i, plant in enumerate(plants):
            researcher_ids = list(ResearcherToPlant.objects.filter(
                sample_id=plant.id
            ).values_list('researcher_id', flat=True))
            data[i]['researcher_ids'] = researcher_ids
        
        return Response(data, status=status.HTTP_200_OK)

    def post(self, request):
        
        data = {
            'plant_species': request.data.get('plant_species'),
            'plant_common_name': request.data.get('common_name'), 
            'growth_stage': request.data.get('growth_stage'),
            'description': request.data.get('description'),
            'image_path': request.FILES.get('photo'),
            'sampling_location': {
                'latitude': request.data.get('latitude'),
                'longitude': request.data.get('longitude'),
                'location_description': request.data.get('description'),
                'location': {
                    'barangay': request.data.get('barangay'),
                    'city': request.data.get('city'),
                    'province': request.data.get('province'),
                    'region': request.data.get('region'),
                    'country': request.data.get('country')
                },
                'environmental_conditions_id': {
                    'soil_composition': request.data.get('soil_composition'),
                    'temperature': str(request.data.get('temperature')),
                    'humidity': str(request.data.get('humidity')),
                    'altitude': str(request.data.get('altitude')),
                    'topography': request.data.get('topography')
                }
            }
        }
        serializer = PlantSerializer(data=data)

        if serializer.is_valid():
            plant = serializer.save()
            
            # Handle researcher associations
            researchers = request.data.get('researchers', '')
            if researchers:
                researcher_ids = [int(r_id) for r_id in researchers.split(',') if r_id.strip()]
                for researcher_id in researcher_ids:
                    try:
                        researcher = Researcher.objects.get(id=researcher_id)
                        ResearcherToPlant.objects.create(
                            sample_id=plant,
                            researcher_id=researcher
                        )
                    except Researcher.DoesNotExist:
                        pass
            
            return Response(PlantSerializer(plant).data, status=status.HTTP_201_CREATED)

        print("Serializer errors:", serializer.errors)  # Debug line
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PlantUpdateView(APIView):
    parser_classes = (MultiPartParser, FormParser)

    def get(self, request, pk):
        try:
            plant = PlantDetail.objects.select_related(
                'sampling_location',
                'sampling_location__location',
                'sampling_location__environmental_conditions_id'
            ).get(pk=pk)
            serializer = PlantSerializer(plant)
            
            researcher_ids = list(ResearcherToPlant.objects.filter(
                sample_id=plant.id
            ).values_list('researcher_id', flat=True))
            
            data = serializer.data
            data['researcher_ids'] = researcher_ids
            
            return Response(data, status=status.HTTP_200_OK)
        except PlantDetail.DoesNotExist:
            return Response({'error': 'Plant not found'}, status=status.HTTP_404_NOT_FOUND)

    def put(self, request, pk):
        try:
            plant = PlantDetail.objects.select_related(
                'sampling_location',
                'sampling_location__location',
                'sampling_location__environmental_conditions_id'
            ).get(pk=pk)
        except PlantDetail.DoesNotExist:
            return Response({'error': 'Plant not found'}, status=status.HTTP_404_NOT_FOUND)
        
        plant.plant_species = request.data.get('plant_species', plant.plant_species)
        plant.plant_common_name = request.data.get('common_name', plant.plant_common_name)
        plant.growth_stage = request.data.get('growth_stage', plant.growth_stage)
        plant.description = request.data.get('description', plant.description)
        
        if request.FILES.get('photo'):
            plant.image_path = request.FILES.get('photo')
        
        sampling_location = plant.sampling_location
        sampling_location.latitude = request.data.get('latitude', sampling_location.latitude)
        sampling_location.longitude = request.data.get('longitude', sampling_location.longitude)
        sampling_location.location_description = request.data.get('description', sampling_location.location_description)
        
        location = sampling_location.location
        location.barangay = request.data.get('barangay', location.barangay)
        location.city = request.data.get('city', location.city)
        location.province = request.data.get('province', location.province)
        location.region = request.data.get('region', location.region)
        location.country = request.data.get('country', location.country)
        location.save()
        
        env = sampling_location.environmental_conditions_id
        env.soil_composition = request.data.get('soil_composition', env.soil_composition)
        env.temperature = str(request.data.get('temperature', env.temperature))
        env.humidity = str(request.data.get('humidity', env.humidity))
        env.altitude = str(request.data.get('altitude', env.altitude))
        env.topography = request.data.get('topography', env.topography)
        env.save()
        
        sampling_location.save()
        plant.save()
        
        researchers = request.data.get('researchers', '')
        if researchers:
            ResearcherToPlant.objects.filter(sample_id=plant).delete()
            
            researcher_ids = [int(r_id) for r_id in researchers.split(',') if r_id.strip()]
            for researcher_id in researcher_ids:
                try:
                    researcher = Researcher.objects.get(id=researcher_id)
                    ResearcherToPlant.objects.create(
                        sample_id=plant,
                        researcher_id=researcher
                    )
                except Researcher.DoesNotExist:
                    pass
        
        return Response(PlantSerializer(plant).data, status=status.HTTP_200_OK)
    
    def delete(self, request, pk):
        try:
            plant = PlantDetail.objects.get(pk=pk)
            plant.delete()
            return Response({'message': 'Plant deleted successfully'}, status=status.HTTP_200_OK)
        except PlantDetail.DoesNotExist:
            return Response({'error': 'Plant not found'}, status=status.HTTP_404_NOT_FOUND)