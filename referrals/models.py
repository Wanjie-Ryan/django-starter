from django.db import models

# Create your models here.
# tuple of pairs: the value stored in the DB is "HIGH", and the label people see is "High urgency"
URGENCY_CHOICES = (
    ('LOW', "Low urgency"),
    ('MEDIUM', 'Medium urgency'),
    ('HIGH', 'High urgency')
)

# Base model is a template, not a table. Django creates no table for it. It only copies created and updated into every model that inherits from it.
class BaseModel(models.Model):
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True
        
class Facility(BaseModel):
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=10, unique=True)
    
    # __str__ method is a special method that returns a string representation of the object. This is useful for debugging and logging, as it allows you to see a human-readable representation of the object instead of just its memory address.
    # printing a facility shows Test Hospital instead of Facility object (1)
    def __str__(self):
        return self.name
    

class Referral(BaseModel):
    patient_name = models.CharField(max_length=255)
    referral_to = models.ForeignKey( # each referral points to one facility, its a link btn 2 tables, stored as an ID.
        Facility, on_delete=models.PROTECT, related_name="outbound_referrals"
        # on_Delete = protect means you can't delete a facility while referrals still point to it. 
    )
    reason = models.TextField(null=True, blank=True)
    urgency = models.CharField(max_length=32, choices=URGENCY_CHOICES)
    workflow_state = models.CharField(max_length=32, default="DRAFT")