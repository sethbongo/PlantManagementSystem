from django.db import models

# Create your models here.

class EnvironmentalConditions(models.Model):
    soil_composition = models.CharField(max_length=100)
    temperature = models.CharField(max_length=20)
    humidity = models.CharField(max_length=20)
    altitude = models.CharField(max_length=20)
    topography = models.CharField(max_length=20)
    
    class Meta:
        db_table = "EnvironmentalConditions"
    
    
    
class Location(models.Model):
    barangay = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    province = models.CharField(max_length=100)
    region = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
        
    class Meta:
        db_table = "Location"

class SamplingLocation(models.Model):
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    location_description = models.CharField(max_length=255)
    environmental_conditions_id = models.ForeignKey(EnvironmentalConditions, on_delete=models.CASCADE, related_name='sampling_location')
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='sampling_location')    
            
    class Meta:
        db_table = "SamplingLocation"



class PlantDetail(models.Model):
    sampling_date = models.DateField(auto_now_add=True)
    plant_species = models.CharField(max_length=100)
    plant_common_name = models.CharField(max_length=100)
    growth_stage = models.CharField(max_length=100)
    image_path = models.FileField(upload_to='plant_images/')
    description = models.CharField(max_length=255)
    sampling_location = models.ForeignKey(SamplingLocation, on_delete=models.PROTECT, related_name='plants')
    
    class Meta:
        db_table = 'PlantDetail'

    
class Researcher(models.Model):
    name = models.CharField(max_length=100)
    contact_information = models.CharField(max_length=100)
    affiliation = models.CharField(max_length=100)
     
    class Meta:
        db_table = 'Researcher'


class ResearcherToPlant(models.Model):
    sample_id = models.ForeignKey(PlantDetail, on_delete=models.CASCADE, related_name='researcher')
    researcher_id = models.ForeignKey(Researcher, on_delete=models.CASCADE, related_name='plants')
     
    class Meta:
        db_table = 'ResearcherToPlant'
        unique_together = ("sample_id", "researcher_id")


    

    