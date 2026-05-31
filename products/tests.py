import uuid
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Product

class ProductAPITests(APITestCase):
    def setUp(self):
        # Create a few products for listing/searching tests
        self.product1 = Product.objects.create(
            name="Python Programming Guide",
            sku="BOOK-PY-001",
            description="Learn python programming easily.",
            shop="Tech Bookstore",
            location="Jakarta",
            price=150000,
            discount=10,
            category="Books",
            stock=100,
            is_available=True,
            picture="http://example.com/python-book.jpg"
        )
        self.product2 = Product.objects.create(
            name="Django Web Development",
            sku="BOOK-DJ-002",
            description="Build robust APIs with Django.",
            shop="Code Shop",
            location="Bandung",
            price=250000,
            discount=5,
            category="Books",
            stock=50,
            is_available=True,
            picture="http://example.com/django-book.jpg"
        )
        self.product3 = Product.objects.create(
            name="Coffee Mug",
            sku="MUG-003",
            description="Ceramic mug for developers.",
            shop="Mug Factory",
            location="Jakarta",
            price=50000,
            discount=0,
            category="Merchandise",
            stock=200,
            is_available=True,
            picture="http://example.com/mug.jpg",
            is_delete=True  # Soft deleted
        )

    # --- Kriteria 1: Menambahkan Produk ---
    def test_create_product_success(self):
        url = reverse('product-list-create')
        data = {
            "name": "Mechanical Keyboard",
            "sku": "KB-MECH-004",
            "description": "RGB Mechanical Keyboard",
            "shop": "Gear Central",
            "location": "Surabaya",
            "price": 850000,
            "discount": 0,
            "category": "Electronics",
            "stock": 30,
            "is_available": True,
            "picture": "http://example.com/keyboard.jpg"
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['name'], data['name'])
        self.assertEqual(response.data['sku'], data['sku'])
        self.assertIn('_links', response.data)
        
        # Verify HATEOAS links format
        links = response.data['_links']
        self.assertEqual(len(links), 4)
        self.assertEqual(links[0]['action'], 'POST')
        self.assertEqual(links[1]['action'], 'GET')
        self.assertEqual(links[2]['action'], 'PUT')
        self.assertEqual(links[3]['action'], 'DELETE')
        self.assertTrue(links[1]['href'].endswith('/'))

    def test_create_product_invalid_data(self):
        url = reverse('product-list-create')
        # Missing required fields like name, sku, etc., and negative price
        data = {
            "price": -100,
            "discount": 150
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('name', response.data)
        self.assertIn('price', response.data)
        self.assertIn('discount', response.data)

    def test_create_product_duplicate_sku(self):
        url = reverse('product-list-create')
        # Attempt to create product with existing sku of product1
        data = {
            "name": "Another Python Book",
            "sku": "BOOK-PY-001",
            "description": "Duplicate SKU test.",
            "shop": "Tech Bookstore",
            "location": "Jakarta",
            "price": 120000,
            "discount": 0,
            "category": "Books",
            "stock": 10,
            "is_available": True,
            "picture": "http://example.com/dup.jpg"
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('sku', response.data)

    # --- Kriteria 2: Menampilkan Data Produk ---
    def test_get_all_products(self):
        url = reverse('product-list-create')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('products', response.data)
        
        # Product3 is soft-deleted, so only product1 and product2 should be listed
        self.assertEqual(len(response.data['products']), 2)
        
        # Verify HATEOAS exists on each listed item
        for prod in response.data['products']:
            self.assertIn('_links', prod)
            self.assertEqual(len(prod['_links']), 4)

    def test_get_all_products_empty(self):
        # Delete all products to test empty list representation
        Product.objects.all().delete()
        url = reverse('product-list-create')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"products": []})

    def test_get_product_detail_success(self):
        url = reverse('product-detail', kwargs={'id': self.product1.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], self.product1.name)
        self.assertIn('_links', response.data)

    def test_get_product_detail_not_found(self):
        random_uuid = uuid.uuid4()
        url = reverse('product-detail', kwargs={'id': random_uuid})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data, {"detail": "Not found."})

    def test_get_product_detail_soft_deleted_still_accessible(self):
        # Kriteria 4: "Produk yang telah dihapus tetap dapat diakses melalui: GET /products/{id}"
        url = reverse('product-detail', kwargs={'id': self.product3.id})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], self.product3.name)
        self.assertTrue(response.data['is_delete'])

    # --- Kriteria 3: Mengubah Data Produk ---
    def test_update_product_success(self):
        url = reverse('product-detail', kwargs={'id': self.product1.id})
        data = {
            "name": "Python Programming Guide (2nd Edition)",
            "sku": "BOOK-PY-001",
            "description": "Updated description.",
            "shop": "Tech Bookstore",
            "location": "Jakarta",
            "price": 180000,
            "discount": 15,
            "category": "Books",
            "stock": 80,
            "is_available": True,
            "picture": "http://example.com/python-book-2.jpg"
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], data['name'])
        self.assertEqual(response.data['price'], 180000)
        self.assertEqual(response.data['discount'], 15)
        self.assertIn('_links', response.data)

    def test_update_product_invalid_data(self):
        url = reverse('product-detail', kwargs={'id': self.product1.id})
        data = {
            "name": "",  # Invalid: cannot be blank
            "sku": "BOOK-PY-001",
            "price": -50,  # Invalid: negative
            "discount": 120  # Invalid: > 100
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('name', response.data)
        self.assertIn('price', response.data)
        self.assertIn('discount', response.data)

    def test_update_product_not_found(self):
        random_uuid = uuid.uuid4()
        url = reverse('product-detail', kwargs={'id': random_uuid})
        data = {
            "name": "Nonexistent",
            "sku": "NON-EXISTENT",
            "description": "Not found test.",
            "shop": "None",
            "location": "None",
            "price": 100000,
            "discount": 0,
            "category": "None",
            "stock": 0,
            "is_available": False,
            "picture": "http://example.com/none.jpg"
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data, {"detail": "Not found."})

    # --- Kriteria 4: Menghapus Data Produk ---
    def test_delete_product_soft_delete(self):
        url = reverse('product-detail', kwargs={'id': self.product1.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        
        # Verify in DB that is_delete is set to True
        self.product1.refresh_from_db()
        self.assertTrue(self.product1.is_delete)
        
        # Verify it is no longer listed in GET /products
        list_url = reverse('product-list-create')
        list_response = self.client.get(list_url)
        self.assertEqual(len(list_response.data['products']), 1)
        self.assertEqual(list_response.data['products'][0]['id'], str(self.product2.id))

    def test_delete_product_not_found(self):
        random_uuid = uuid.uuid4()
        url = reverse('product-detail', kwargs={'id': random_uuid})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data, {"detail": "Not found."})

    # --- Kriteria 5: Pencarian Produk ---
    def test_search_by_name(self):
        url = f"{reverse('product-list-create')}?name=python"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('products', response.data)
        self.assertEqual(len(response.data['products']), 1)
        self.assertEqual(response.data['products'][0]['name'], self.product1.name)

    def test_search_by_name_not_found(self):
        url = f"{reverse('product-list-create')}?name=nonexistentbookname"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"products": []})

    def test_search_by_location(self):
        url = f"{reverse('product-list-create')}?location=Bandung"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('products', response.data)
        self.assertEqual(len(response.data['products']), 1)
        self.assertEqual(response.data['products'][0]['name'], self.product2.name)

    def test_search_by_location_not_found(self):
        url = f"{reverse('product-list-create')}?location=Surabaya"
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"products": []})
