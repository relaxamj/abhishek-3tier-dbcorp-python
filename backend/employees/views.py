from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Employee
from .serializers import EmployeeSerializer

class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer

    # GET /api/employees/?department=Engineering
    def get_queryset(self):
        queryset = Employee.objects.all()
        department = self.request.query_params.get('department')
        is_active  = self.request.query_params.get('is_active')
        if department:
            queryset = queryset.filter(department=department)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        return queryset

    # PATCH /api/employees/{id}/toggle_active/
    @action(detail=True, methods=['patch'])
    def toggle_active(self, request, pk=None):
        employee = self.get_object()
        employee.is_active = not employee.is_active
        employee.save()
        return Response(EmployeeSerializer(employee).data)