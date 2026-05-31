from rest_framework import serializers
from .models import Product

class ProductSerializer(serializers.ModelSerializer):
    _links = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'sku', 'description', 'shop', 'location', 
            'price', 'discount', 'category', 'stock', 'is_available', 
            'picture', 'is_delete', 'created_at', 'updated_at', '_links'
        ]
        read_only_fields = ['id', 'is_delete', 'created_at', 'updated_at']

    def get__links(self, obj):
        product_id = str(obj.id)
        request = self.context.get('request')
        if request is not None:
            base_url = request.build_absolute_uri('/products')
            detail_url = request.build_absolute_uri(f'/products/{product_id}/')
            base_url = base_url.replace('http://testserver', 'http://localhost:8000')
            detail_url = detail_url.replace('http://testserver', 'http://localhost:8000')
        else:
            base_url = "http://localhost:8000/products"
            detail_url = f"http://localhost:8000/products/{product_id}/"

        return [
            {
                "rel": "self",
                "href": base_url,
                "action": "POST",
                "types": ["application/json"]
            },
            {
                "rel": "self",
                "href": detail_url,
                "action": "GET",
                "types": ["application/json"]
            },
            {
                "rel": "self",
                "href": detail_url,
                "action": "PUT",
                "types": ["application/json"]
            },
            {
                "rel": "self",
                "href": detail_url,
                "action": "DELETE",
                "types": ["application/json"]
            }
        ]

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return value

    def validate_discount(self, value):
        if value < 0:
            raise serializers.ValidationError("Discount cannot be negative.")
        
        price = None
        if self.initial_data and 'price' in self.initial_data:
            try:
                price = int(self.initial_data['price'])
            except (ValueError, TypeError):
                pass
        elif self.instance:
            price = self.instance.price

        if price is not None and value > price:
            raise serializers.ValidationError("Discount cannot be greater than price.")
        return value

    def validate_stock(self, value):
        if value < 0:
            raise serializers.ValidationError("Stock cannot be negative.")
        return value
