from django.db import models
import uuid

class Bank(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    branch = models.CharField(max_length=200)
    status = models.BooleanField(default=True)
    is_delete = models.BooleanField(default=False)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True) 
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


class Vendor(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    bank_id = models.ForeignKey(Bank, on_delete=models.CASCADE, related_name="vendors")

    company_name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    category = models.CharField(max_length=100)
    status = models.BooleanField(default=True)
    is_delete = models.BooleanField(default=False)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True) 
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.company_name

class Question(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    bank_id = models.ForeignKey(Bank, on_delete=models.CASCADE, related_name="questions")
    category = models.CharField(max_length=200)          
    question_text = models.TextField()                   
    question_type = models.CharField(max_length=50)    

    validation_rules = models.JSONField(default=dict)  
    
    risk_weight = models.FloatField(default=1.0)       
    version = models.IntegerField(default=1)  
    status = models.BooleanField(default=True)
    is_delete = models.BooleanField(default=False)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True) 
    updated_at = models.DateTimeField(auto_now=True)


class Submission(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    vendor_id = models.ForeignKey(Vendor, on_delete=models.CASCADE)
    bank_id = models.ForeignKey(Bank, on_delete=models.CASCADE)
    
    status = models.CharField(max_length=50, default="pending")
    submitted_at = models.DateTimeField(auto_now_add=True)

    inherent_risk_score = models.FloatField(default=0)   
    final_risk_score = models.FloatField(default=0)  
    is_delete = models.BooleanField(default=False)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True) 
    updated_at = models.DateTimeField(auto_now=True)



class Answer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)

    submission_id = models.ForeignKey(
        Submission,
        on_delete=models.CASCADE,
        related_name="answers"
    )

    question_id = models.ForeignKey(
        Question,
        on_delete=models.CASCADE,
        related_name="answers"
    )

    answer_value = models.TextField()       
    question_version = models.IntegerField() 
    status = models.BooleanField(default=True)
    is_delete = models.BooleanField(default=False)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True) 
    updated_at = models.DateTimeField(auto_now=True)
