# imports DRF routers module
from rest_framework import routers
from .views import FacilityViewSet, ReferralViewSet

#creates an empty router
router = routers.SimpleRouter()
router.register(r"facilities", FacilityViewSet)
router.register(r"referrals", ReferralViewSet)

urlpatterns = router.urls