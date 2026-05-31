from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ValidationError
from .models import Product
from .serializers import ProductSerializer

def index_view(request):
    return render(request, 'index.html')

class ProductListCreateView(APIView):
    def get(self, request):
        queryset = Product.objects.filter(is_delete=False)
        
        name_param = request.query_params.get('name')
        if name_param:
            queryset = queryset.filter(name__icontains=name_param)
            
        location_param = request.query_params.get('location')
        if location_param:
            queryset = queryset.filter(location__icontains=location_param)
            
        serializer = ProductSerializer(queryset, many=True)
        return Response({"products": serializer.data}, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = ProductSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ProductDetailView(APIView):
    def get_object(self, pk):
        try:
            return Product.objects.get(pk=pk)
        except (Product.DoesNotExist, ValueError, ValidationError):
            return None

    def get(self, request, id):
        product = self.get_object(id)
        if not product:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = ProductSerializer(product)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def put(self, request, id):
        product = self.get_object(id)
        if not product:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = ProductSerializer(product, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, id):
        product = self.get_object(id)
        if not product:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)
        product.is_delete = True
        product.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
