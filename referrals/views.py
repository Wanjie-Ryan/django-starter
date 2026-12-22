# the SERIALIZER can validate and convert data, but nothing receives a request yet.
# in Echo terms: 1. the serializer is your bind-and-validate code, 2. the view is the handler function, the thing that receives the requests and sends the responses.
from rest_framework import viewsets
# in Echo you write one handler per route: Createfacility, ListFacilities, GetFacility. in DRF, a viewset is one class that groups all of those handlers for one resource.
# Each method is called an action, and it handles one kind of request.

from .models import Facility, Referral
from .serializers import FacilitySerializer, ReferralSerializer
# ModelViewset is the parent that already contains list, create, retrieve, update, partial_update, destroy (CRUD). You just need to tell it which rows it can touch and which serializer to use.
class FacilityViewSet(viewsets.ModelViewSet):
    # which rows this view may touch; .all() means every row.
    queryset = Facility.objects.all()
    serializer_class = FacilitySerializer # which serializer to hand to get_serializer
    
class ReferralViewSet(viewsets.ModelViewSet):
    # which rows this view may touch; .all() means every row.
    queryset = Referral.objects.all()
    serializer_class = ReferralSerializer
    
    