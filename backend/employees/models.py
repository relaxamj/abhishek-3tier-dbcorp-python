from django.db import models

DEPARTMENT_CHOICES = [
    ('Engineering', 'Engineering'),
    ('Marketing', 'Marketing'),
    ('HR', 'HR'),
    ('Finance', 'Finance'),
    ('Sales', 'Sales'),
    ('Operations', 'Operations'),
]

class Employee(models.Model):
    name       = models.CharField(max_length=100)
    email      = models.EmailField(unique=True)
    department = models.CharField(max_length=50, choices=DEPARTMENT_CHOICES)
    salary     = models.DecimalField(max_digits=10, decimal_places=2)
    joining_date = models.DateField(auto_now_add=True)
    is_active  = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.department})"

    class Meta:
        ordering = ['-id']