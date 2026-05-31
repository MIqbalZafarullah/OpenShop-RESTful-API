from django.urls import path
from .views import ProductListCreateView, ProductDetailView, index_view

urlpatterns = [
    # Root path for dashboard frontend
    path('', index_view, name='index'),

    # Support both /products and /products/
    path('products', ProductListCreateView.as_view(), name='product-list-create'),
    path('products/', ProductListCreateView.as_view(), name='product-list-create-slash'),
    
    # Support both /products/{id} and /products/{id}/
    path('products/<uuid:id>', ProductDetailView.as_view(), name='product-detail'),
    path('products/<uuid:id>/', ProductDetailView.as_view(), name='product-detail-slash'),
]
