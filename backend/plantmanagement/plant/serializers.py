from rest_framework import serializers
from .models import EnvironmentalConditions, Location, SamplingLocation, PlantDetail, Researcher, ResearcherToPlant




class EnvironmentalConditionsSerializer(serializers.ModelSerializer):
    
    class Meta  :
        model = EnvironmentalConditions
        fields = '__all__'


class LocationSerializer(serializers.ModelSerializer):    
    class Meta:
        model = Location
        fields = '__all__'

class SamplingLocationSerializer(serializers.ModelSerializer):
    location = LocationSerializer()
    environmental_conditions_id = EnvironmentalConditionsSerializer()
    
    class Meta:
        model = SamplingLocation
        fields = '__all__'
    
    def create(self, validated_data):
        location_data = validated_data.pop('location')
        env_data = validated_data.pop('environmental_conditions_id')
        
        location = Location.objects.create(**location_data)
        env_conditions = EnvironmentalConditions.objects.create(**env_data)
        
        sampling = SamplingLocation.objects.create(
            location = location,
            environmental_conditions_id = env_conditions,
            **validated_data
        )
        return sampling

class ResearcherSerializer(serializers.ModelSerializer):
    class Meta:
        model = Researcher
        fields = '__all__'

class ResearcherToPlantSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResearcherToPlant
        fields = '__all__'

class PlantSerializer(serializers.ModelSerializer):
    sampling_location = SamplingLocationSerializer()
    
    class Meta:
        model = PlantDetail
        fields = '__all__'
    
    def create(self, validated_data):
        sampling_location_data = validated_data.pop('sampling_location')
        sampling_location_serializer = SamplingLocationSerializer(data=sampling_location_data)
        sampling_location_serializer.is_valid(raise_exception=True)
        sampling_location = sampling_location_serializer.save()

        plant = PlantDetail.objects.create(sampling_location=sampling_location, **validated_data)
        
        return plant
