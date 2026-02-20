document.addEventListener('change', function(e) {
    if (e.target && e.target.name.includes('product')) {
        let productId = e.target.value;
        let row = e.target.closest('tr'); // מוצא את השורה בהזמנה
        let priceField = row.querySelector('.field-price_at_sale input');

        if (productId) {
            fetch(`/inventory/api/product-price/${productId}/`)
                .then(response => response.json())
                .then(data => {
                    if (data.price) {
                        priceField.value = data.price; // מעדכן את השדה בלייב!
                    }
                });
        }
    }
});