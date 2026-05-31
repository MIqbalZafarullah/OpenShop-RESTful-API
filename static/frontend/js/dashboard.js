// DOM Elements
const productsGrid = document.getElementById('products-grid');
const searchInput = document.getElementById('search-input');
const filterLocation = document.getElementById('filter-location');
const resultsCount = document.getElementById('results-count');
const btnAddProduct = document.getElementById('btn-add-product');
const productModal = document.getElementById('product-modal');
const deleteModal = document.getElementById('delete-modal');
const productForm = document.getElementById('product-form');
const modalTitle = document.getElementById('modal-title');

// Modal Buttons
const btnCloseModal = document.getElementById('btn-close-modal');
const btnCancelModal = document.getElementById('btn-cancel-modal');
const btnCancelDelete = document.getElementById('btn-cancel-delete');
const btnConfirmDelete = document.getElementById('btn-confirm-delete');
const formAvailable = document.getElementById('form-available');
const labelAvailability = document.getElementById('label-availability');

// State variables
let products = [];
let locations = new Set();
let searchTimeout;

// Init Feather Icons
feather.replace();

// Toggle Switch Display Text
formAvailable.addEventListener('change', () => {
    labelAvailability.textContent = formAvailable.checked ? 'Ya, Aktif' : 'Tidak, Nonaktif';
});

// Toast Helper
function showToast(message, type = 'success') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    let icon = 'info';
    if (type === 'success') icon = 'check-circle';
    if (type === 'error') icon = 'x-circle';
    if (type === 'warning') icon = 'alert-circle';

    toast.innerHTML = `
        <div class="toast-icon"><i data-feather="${icon}"></i></div>
        <div class="toast-msg">${message}</div>
    `;
    container.appendChild(toast);
    feather.replace();
    
    // animate in
    setTimeout(() => toast.classList.add('show'), 10);
    
    // remove
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 3500);
}

// Fetch products
async function loadProducts() {
    renderSkeletons();
    const queryName = searchInput.value.trim();
    const queryLoc = filterLocation.value;
    
    let url = '/products/?';
    if (queryName) url += `name=${encodeURIComponent(queryName)}&`;
    if (queryLoc) url += `location=${encodeURIComponent(queryLoc)}&`;

    try {
        const response = await fetch(url);
        if (!response.ok) throw new Error('Gagal memuat produk dari server.');
        const data = await response.json();
        products = data.products || [];
        
        // Populate unique locations dynamically for filtering list if empty
        if (locations.size === 0) {
            products.forEach(p => {
                if (p.location) locations.add(p.location);
            });
            populateLocationOptions();
        }

        updateStats();
        renderProducts();
    } catch (err) {
        showToast(err.message, 'error');
        productsGrid.innerHTML = `
            <div class="empty-state">
                <i data-feather="wifi-off"></i>
                <h3>Gagal Terhubung</h3>
                <p>${err.message}</p>
                <button class="btn btn-secondary" onclick="loadProducts()"><i data-feather="refresh-cw"></i> Hubungkan Ulang</button>
            </div>
        `;
        feather.replace();
    }
}

// Render loading skeletons
function renderSkeletons() {
    productsGrid.innerHTML = Array(6).fill().map(() => `
        <div class="product-card">
            <div class="product-media-container skeleton"></div>
            <div class="card-content">
                <div style="height: 12px; width: 60px; margin-bottom: 8px; border-radius: 4px;" class="skeleton"></div>
                <div style="height: 20px; width: 80%; margin-bottom: 8px; border-radius: 4px;" class="skeleton"></div>
                <div style="height: 14px; width: 100%; margin-bottom: 4px; border-radius: 4px;" class="skeleton"></div>
                <div style="height: 14px; width: 90%; margin-bottom: 20px; border-radius: 4px;" class="skeleton"></div>
                <div style="height: 25px; width: 120px; margin-top: auto; border-radius: 4px;" class="skeleton"></div>
            </div>
        </div>
    `).join('');
}

// Populate dynamic locations in filter dropdown
function populateLocationOptions() {
    const sortedLocs = Array.from(locations).sort();
    filterLocation.innerHTML = '<option value="">Semua Lokasi</option>' + 
        sortedLocs.map(loc => `<option value="${loc}">${loc}</option>`).join('');
}

// Render product grid
function renderProducts() {
    if (products.length === 0) {
        productsGrid.innerHTML = `
            <div class="empty-state">
                <i data-feather="inbox"></i>
                <h3>Belum Ada Produk</h3>
                <p>Silakan klik tombol "Tambah Produk" di atas untuk memasukkan data produk baru.</p>
            </div>
        `;
        resultsCount.textContent = 'Menampilkan 0 produk';
        feather.replace();
        return;
    }

    resultsCount.textContent = `Menampilkan ${products.length} produk`;

    productsGrid.innerHTML = products.map(product => {
        const finalPrice = product.price - product.discount;
        const hasDiscount = product.discount > 0;

        // Check stock levels for formatting
        let stockClass = '';
        let stockText = `${product.stock} Unit`;
        if (product.stock === 0) {
            stockClass = 'out';
            stockText = 'Habis';
        } else if (product.stock < 10) {
            stockClass = 'low';
            stockText = `${product.stock} (Kritis)`;
        }

        // Check product picture
        let imageHtml = `<div class="image-fallback"><i data-feather="package"></i><span>No Image</span></div>`;
        if (product.picture && (product.picture.startsWith('http://') || product.picture.startsWith('https://'))) {
            imageHtml = `<img src="${product.picture}" alt="${product.name}" class="product-image" onerror="this.outerHTML='<div class=&quot;image-fallback&quot;><i data-feather=&quot;image&quot;></i><span>Gagal Memuat</span></div>'; feather.replace();">`;
        }

        return `
            <div class="product-card" id="card-${product.id}">
                <div class="product-media-container">
                    ${imageHtml}
                    <span class="category-badge">${product.category}</span>
                    <span class="location-badge"><i data-feather="map-pin"></i> ${product.location}</span>
                </div>
                <div class="card-content">
                    <div class="sku-section">
                        <span class="sku-tag" title="Klik untuk Salin SKU" onclick="copyText('${product.sku}')">
                            <i data-feather="copy" style="width: 10px; height: 10px; display: inline; vertical-align: middle;"></i> ${product.sku}
                        </span>
                        <span class="shop-tag"><i data-feather="home" style="width: 12px; height: 12px;"></i> ${product.shop}</span>
                    </div>
                    <h3 class="product-name">${product.name}</h3>
                    <p class="product-desc">${product.description || 'Tidak ada deskripsi.'}</p>
                    
                    <div class="pricing-stock-row">
                        <div class="price-col">
                            ${hasDiscount ? `
                                <span class="original-price">
                                    Rp ${product.price.toLocaleString('id-ID')}
                                    <span class="discount-tag">Pot. Rp ${product.discount.toLocaleString('id-ID')}</span>
                                </span>
                            ` : ''}
                            <span class="final-price">Rp ${finalPrice.toLocaleString('id-ID')}</span>
                        </div>
                        <div class="stock-col">
                            <div class="stock-label">Stok</div>
                            <div class="stock-val ${stockClass}">${stockText}</div>
                        </div>
                    </div>

                    <div class="card-actions">
                        <button class="btn btn-secondary" onclick="openEditModal('${product.id}')">
                            <i data-feather="edit-3"></i> Edit
                        </button>
                        <button class="btn btn-secondary" style="color: var(--danger); border-color: rgba(239, 68, 68, 0.2);" onclick="openDeleteDialog('${product.id}')">
                            <i data-feather="trash-2"></i> Hapus
                        </button>
                    </div>
                </div>
            </div>
        `;
    }).join('');
    
    feather.replace();
}

// Calculate and update stats
function updateStats() {
    document.getElementById('stat-total-products').textContent = products.length;
    
    if (products.length === 0) {
        document.getElementById('stat-avg-price').textContent = 'Rp 0';
        document.getElementById('stat-low-stock').textContent = '0';
        document.getElementById('stat-active-locations').textContent = '0';
        return;
    }

    const totalOriginalPrice = products.reduce((sum, p) => sum + p.price, 0);
    const avg = Math.round(totalOriginalPrice / products.length);
    document.getElementById('stat-avg-price').textContent = `Rp ${avg.toLocaleString('id-ID')}`;

    const lowStockCount = products.filter(p => p.stock < 10).length;
    document.getElementById('stat-low-stock').textContent = lowStockCount;

    const uniqueLocs = new Set(products.map(p => p.location));
    document.getElementById('stat-active-locations').textContent = uniqueLocs.size;
}

// Copy SKU to clipboard
function copyText(text) {
    navigator.clipboard.writeText(text);
    showToast(`SKU "${text}" disalin ke papan klip!`, 'success');
}

// Live search with debounce
searchInput.addEventListener('input', () => {
    clearTimeout(searchTimeout);
    searchTimeout = setTimeout(() => {
        loadProducts();
    }, 300);
});

// Filter location change
filterLocation.addEventListener('change', () => {
    loadProducts();
});

// Modal triggers
btnAddProduct.addEventListener('click', () => {
    modalTitle.innerHTML = '<i data-feather="plus"></i> Tambah Produk';
    productForm.reset();
    document.getElementById('product-id').value = '';
    document.getElementById('form-sku').disabled = false;
    formAvailable.checked = true;
    labelAvailability.textContent = 'Ya, Aktif';
    clearErrors();
    productModal.classList.add('active');
    feather.replace();
});

function closeModal() {
    productModal.classList.remove('active');
    clearErrors();
}

btnCloseModal.addEventListener('click', closeModal);
btnCancelModal.addEventListener('click', closeModal);

function clearErrors() {
    document.querySelectorAll('.form-error').forEach(el => {
        el.textContent = '';
        el.style.display = 'none';
    });
}

// Handle errors from api
function handleValidationErrors(errors) {
    clearErrors();
    for (const field in errors) {
        const errorEl = document.getElementById(`error-${field}`);
        if (errorEl) {
            errorEl.textContent = errors[field].join(', ');
            errorEl.style.display = 'block';
        } else {
            showToast(`${field}: ${errors[field].join(', ')}`, 'error');
        }
    }
}

// Submit form (Save / Update)
productForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const btnSave = document.getElementById('btn-save-product');
    const originalBtnContent = btnSave.innerHTML;
    btnSave.disabled = true;
    btnSave.innerHTML = `<span class="loading-ring"></span> Menyimpan...`;

    const id = document.getElementById('product-id').value;
    const payload = {
        name: document.getElementById('form-name').value.trim(),
        sku: document.getElementById('form-sku').value.trim(),
        category: document.getElementById('form-category').value.trim(),
        description: document.getElementById('form-desc').value.trim(),
        shop: document.getElementById('form-shop').value.trim(),
        location: document.getElementById('form-location').value.trim(),
        price: parseInt(document.getElementById('form-price').value),
        discount: parseInt(document.getElementById('form-discount').value || 0),
        stock: parseInt(document.getElementById('form-stock').value),
        is_available: formAvailable.checked,
        picture: document.getElementById('form-picture').value.trim()
    };

    const isEdit = !!id;
    const url = isEdit ? `/products/${id}/` : '/products/';
    const method = isEdit ? 'PUT' : 'POST';

    try {
        // Get CSRF Token
        const csrfToken = getCookie('csrftoken');

        const response = await fetch(url, {
            method: method,
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': csrfToken
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (!response.ok) {
            if (response.status === 400) {
                handleValidationErrors(data);
                showToast('Gagal memvalidasi data formulir.', 'warning');
            } else {
                throw new Error(data.detail || 'Terjadi kesalahan sistem.');
            }
        } else {
            showToast(isEdit ? 'Produk berhasil diperbarui!' : 'Produk baru berhasil ditambahkan!', 'success');
            closeModal();
            
            // Reset locations to recalculate unique list on load
            locations.clear();
            
            loadProducts();
        }
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        btnSave.disabled = false;
        btnSave.innerHTML = originalBtnContent;
        feather.replace();
    }
});

// Open edit modal
async function openEditModal(id) {
    modalTitle.innerHTML = '<i data-feather="edit-3"></i> Edit Produk';
    clearErrors();
    
    try {
        const response = await fetch(`/products/${id}/`);
        if (!response.ok) throw new Error('Gagal mengambil detail produk.');
        const product = await response.json();

        document.getElementById('product-id').value = product.id;
        document.getElementById('form-name').value = product.name;
        document.getElementById('form-sku').value = product.sku;
        document.getElementById('form-sku').disabled = true; // SKU usually read-only on update
        document.getElementById('form-category').value = product.category;
        document.getElementById('form-desc').value = product.description;
        document.getElementById('form-shop').value = product.shop;
        document.getElementById('form-location').value = product.location;
        document.getElementById('form-price').value = product.price;
        document.getElementById('form-discount').value = product.discount;
        document.getElementById('form-stock').value = product.stock;
        formAvailable.checked = product.is_available;
        labelAvailability.textContent = product.is_available ? 'Ya, Aktif' : 'Tidak, Nonaktif';
        document.getElementById('form-picture').value = product.picture;

        productModal.classList.add('active');
        feather.replace();
    } catch (err) {
        showToast(err.message, 'error');
    }
}

// Open delete dialog
function openDeleteDialog(id) {
    document.getElementById('delete-product-id').value = id;
    deleteModal.classList.add('active');
}

function closeDeleteModal() {
    deleteModal.classList.remove('active');
}

btnCancelDelete.addEventListener('click', closeDeleteModal);

// Confirm Delete
btnConfirmDelete.addEventListener('click', async () => {
    const id = document.getElementById('delete-product-id').value;
    btnConfirmDelete.disabled = true;
    btnConfirmDelete.innerHTML = `<span class="loading-ring"></span> Menghapus...`;

    try {
        const csrfToken = getCookie('csrftoken');
        const response = await fetch(`/products/${id}/`, {
            method: 'DELETE',
            headers: {
                'X-CSRFToken': csrfToken
            }
        });

        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.detail || 'Gagal menghapus produk.');
        }

        showToast('Produk berhasil dihapus (soft-delete).', 'success');
        closeDeleteModal();
        loadProducts();
    } catch (err) {
        showToast(err.message, 'error');
    } finally {
        btnConfirmDelete.disabled = false;
        btnConfirmDelete.innerHTML = 'Ya, Hapus';
        feather.replace();
    }
});

// Helper to retrieve cookie (for CSRF Token)
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Load initially
loadProducts();
