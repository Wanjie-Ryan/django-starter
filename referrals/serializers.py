# the work of a serializer is to convert JSON into model objects and validate
# Bi-directional: JSON -> model object, model object -> JSON

from rest_framework import serializers
from .models import Facility, Referral

# the serializer in this case does the equivalent of binding, validating the data
# There is no validation written here because the rules already exist in the model, and the serializer reads them from there.
# this is inheritance in action btw (serializer inherits from ModelSerializer, which inherits from Serializer)
class FacilitySerializer(serializers.ModelSerializer):
    # the serializer inspects every field of Facility and builds matching rules
    # example: the facility model says name is charField of max_length 255, so the serializer here enforces that, name must be text and at most 255 characters, required, and can't be empty.
    # describe your rules once, in the model, and the serializer reuses them.
    class Meta:
        model = Facility
        fields = "__all__"
        
class ReferralSerializer(serializers.ModelSerializer):
    referral_to_name = serializers.ReadOnlyField(source="referral_to.name")
    class Meta:
        model = Referral
        fields = "__all__"
        
# Incoming:  JSON text → [DRF parser] → Python dict → [SERIALIZER] → model object → save → database
# Outgoing:  database → model object → [SERIALIZER] → Python dict → [DRF renderer] → JSON text